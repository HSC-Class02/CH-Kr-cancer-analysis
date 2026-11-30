#!/usr/bin/env python3
"""Build 15–39-year-old cancer incidence tables from NCC/KCCR CSV data."""
from __future__ import annotations
import argparse
from pathlib import Path
import pandas as pd

AGE_BANDS = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]
EXPECTED_YEARS = list(range(1999, 2024))

def normalize_age(value: object) -> str:
    s = str(value).strip().replace(" ", "")
    # Accept common variants such as 15-19, 15-19세, 15~19세.
    s = s.replace("~", "-")
    if s.endswith("세"):
        return s
    if s in {"15-19", "20-24", "25-29", "30-34", "35-39"}:
        return s + "세"
    return s

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/cancer_incidence_1999_2023.csv")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()

    source = Path(args.input)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)
    if not source.exists():
        raise SystemExit(
            f"원자료가 없습니다: {source}\n"
            "공공데이터포털에서 국립암센터_암발생 통계 정보 CSV를 내려받아 "
            "data/raw/cancer_incidence_1999_2023.csv로 저장하세요."
        )

    df = pd.read_csv(source, encoding="utf-8-sig")
    required = ["발생연도", "성별", "국제질병분류", "암종", "연령군", "발생자수", "조발생률"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise SystemExit(f"필수 컬럼이 없습니다: {missing}; 실제 컬럼: {list(df.columns)}")

    df["발생연도"] = pd.to_numeric(df["발생연도"], errors="coerce")
    df["발생자수"] = pd.to_numeric(df["발생자수"], errors="coerce")
    df["조발생률"] = pd.to_numeric(df["조발생률"], errors="coerce")
    df["연령군_정규화"] = df["연령군"].map(normalize_age)

    youth = df[
        df["발생연도"].between(1999, 2023)
        & df["연령군_정규화"].isin(AGE_BANDS)
    ].copy()
    youth["발생연도"] = youth["발생연도"].astype(int)

    if youth.empty:
        raise SystemExit("15~39세 자료가 없습니다. 원자료의 연령군 표기를 확인하세요.")

    all_cancer = youth[youth["암종"].astype(str).str.strip().isin(["모든암", "모든 암", "All cancers"])].copy()
    if all_cancer.empty:
        all_cancer = youth[youth["국제질병분류"].astype(str).str.contains("All cancers", case=False, na=False)].copy()
    if all_cancer.empty:
        raise SystemExit("'모든암' 합계 행을 찾지 못했습니다. 원자료의 암종 값을 확인하세요.")

    by_year_sex = (
        all_cancer.groupby(["발생연도", "성별"], as_index=False)["발생자수"]
        .sum().sort_values(["발생연도", "성별"])
    )
    by_year_sex.to_csv(out / "youth_all_cancers_by_year_sex.csv", index=False, encoding="utf-8-sig")

    by_age = (
        all_cancer.groupby(["발생연도", "성별", "연령군_정규화"], as_index=False)["발생자수"]
        .sum().rename(columns={"연령군_정규화": "연령군"})
        .sort_values(["발생연도", "성별", "연령군"])
    )
    by_age.to_csv(out / "youth_all_cancers_by_age_band.csv", index=False, encoding="utf-8-sig")

    totals = (
        all_cancer.groupby("발생연도", as_index=False)["발생자수"]
        .sum().sort_values("발생연도")
    )
    totals.to_csv(out / "youth_annual_totals.csv", index=False, encoding="utf-8-sig")

    # Keep original age-band crude rates. Do not sum rates across age bands.
    cancer_rows = youth[~youth.index.isin(all_cancer.index)].copy()
    cancer_by_year = (
        cancer_rows.groupby(
            ["발생연도", "성별", "국제질병분류", "암종", "연령군_정규화"],
            as_index=False
        ).agg(발생자수=("발생자수", "sum"), 조발생률=("조발생률", "first"))
        .rename(columns={"연령군_정규화": "연령군"})
        .sort_values(["발생연도", "성별", "암종", "연령군"])
    )
    cancer_by_year.to_csv(out / "youth_cancer_type_by_year.csv", index=False, encoding="utf-8-sig")

    summary = (
        cancer_by_year.groupby(["성별", "국제질병분류", "암종"], as_index=False)["발생자수"]
        .sum().sort_values("발생자수", ascending=False)
    )
    summary.to_csv(out / "youth_cancer_type_summary_1999_2023.csv", index=False, encoding="utf-8-sig")

    years = sorted(totals["발생연도"].unique().tolist())
    print(f"완료: {len(youth):,}개 청년층 원자료 행 처리")
    print(f"연도 범위: {years[0]}~{years[-1]} ({len(years)}개 연도)")
    print(f"결과 폴더: {out}")

if __name__ == "__main__":
    main()
