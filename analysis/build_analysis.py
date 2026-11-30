#!/usr/bin/env python3
"""Build 15–39-year-old cancer incidence tables from the NCC source CSV."""
from __future__ import annotations
import argparse
import base64
import gzip
from pathlib import Path
import pandas as pd

AGE_BANDS = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]
REQUIRED = ["발생연도", "성별", "국제질병분류", "암종", "연령군", "발생자수", "조발생률"]

def pooled_rate(count: float, age_rows: pd.DataFrame) -> float | None:
    # Rates are rounded to one decimal in the source; this is an approximation.
    valid = age_rows[age_rows["조발생률"].gt(0)]
    population = (valid["발생자수"] / valid["조발생률"] * 100000).sum()
    return count / population * 100000 if population else None

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/raw/cancer_incidence_1999_2023.csv")
    parser.add_argument("--output-dir", default="data/processed")
    args = parser.parse_args()
    source, out = Path(args.input), Path(args.output_dir)
    if not source.exists():
        raise SystemExit(f"원자료가 없습니다: {source}")
    out.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(source, encoding="utf-8-sig")
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise SystemExit(f"필수 컬럼 누락: {missing}")
    df["발생연도"] = pd.to_numeric(df["발생연도"], errors="coerce")
    df["발생자수"] = pd.to_numeric(df["발생자수"], errors="coerce")
    df["조발생률"] = pd.to_numeric(df["조발생률"], errors="coerce")
    df["연령군"] = df["연령군"].astype(str).str.strip().str.replace("~", "-", regex=False)
    youth = df[df["발생연도"].between(1999, 2023) & df["연령군"].isin(AGE_BANDS)].copy()
    youth["발생연도"] = youth["발생연도"].astype(int)
    if youth.empty:
        raise SystemExit("15~39세 자료가 없습니다.")
    allc = youth[youth["암종"].astype(str).str.strip().isin(["모든암", "모든 암", "All cancers"])].copy()
    if allc.empty:
        raise SystemExit("'모든암' 합계 행을 찾지 못했습니다.")

    annual = []
    for (year, sex), group in allc.groupby(["발생연도", "성별"]):
        count = int(group["발생자수"].sum())
        annual.append({"발생연도": year, "성별": sex, "발생자수": count,
                       "조발생률": pooled_rate(count, group)})
    pd.DataFrame(annual).sort_values(["발생연도", "성별"]).to_csv(
        out / "youth_all_cancers_by_year_sex.csv", index=False, encoding="utf-8-sig")
    allc[["발생연도", "성별", "연령군", "발생자수", "조발생률"]].sort_values(
        ["발생연도", "성별", "연령군"]).to_csv(
        out / "youth_all_cancers_by_age_band.csv", index=False, encoding="utf-8-sig")

    cancers = youth[~youth.index.isin(allc.index)].copy()
    cancers = cancers.groupby(["발생연도", "성별", "국제질병분류", "암종", "연령군"],
                              as_index=False).agg(발생자수=("발생자수", "sum"),
                                                  조발생률=("조발생률", "first"))
    annual_cancer_rows = []
    for (year, sex, icd, cancer), group in cancers.groupby(
            ["발생연도", "성별", "국제질병분류", "암종"]):
        count = int(group["발생자수"].sum())
        denominator = allc[(allc["발생연도"].eq(year)) & allc["성별"].eq(sex)]
        annual_cancer_rows.append({
            "발생연도": year, "성별": sex, "국제질병분류": icd,
            "암종": cancer, "발생자수": count,
            "조발생률": pooled_rate(count, denominator)
        })
    pd.DataFrame(annual_cancer_rows).sort_values(
        ["발생연도", "성별", "발생자수"], ascending=[True, True, False]).to_csv(
        out / "youth_cancer_type_by_year.csv", index=False, encoding="utf-8-sig")

    summary = cancers.groupby(["성별", "국제질병분류", "암종"], as_index=False).agg(
        누적발생자수=("발생자수", "sum"))
    summary.sort_values(["성별", "누적발생자수"], ascending=[True, False]).to_csv(
        out / "youth_cancer_type_summary_1999_2023.csv", index=False, encoding="utf-8-sig")

    latest = cancers[cancers["발생연도"].eq(2023)]
    latest_rows = []
    for (sex, icd, cancer), group in latest.groupby(["성별", "국제질병분류", "암종"]):
        count = int(group["발생자수"].sum())
        denominator = allc[(allc["발생연도"].eq(2023)) & allc["성별"].eq(sex)]
        latest_rows.append({"발생연도": 2023, "성별": sex, "국제질병분류": icd,
                            "암종": cancer, "발생자수": count,
                            "조발생률": pooled_rate(count, denominator)})
    pd.DataFrame(latest_rows).sort_values(
        ["성별", "발생자수"], ascending=[True, False]).to_csv(
        out / "youth_cancer_type_2023.csv", index=False, encoding="utf-8-sig")

    # Generate the exact compressed assets consumed by the Streamlit dashboard.
    for csv_path in out.glob("youth_*.csv"):
        compressed = gzip.compress(csv_path.read_bytes(), compresslevel=9)
        encoded = base64.b64encode(compressed).decode("ascii")
        (out / (csv_path.name + ".gz.b64")).write_text(encoded, encoding="ascii")
    print(f"완료: {len(youth):,}개 청년층 원자료 행 / {youth['발생연도'].nunique()}개 연도")
if __name__ == "__main__":
    main()
