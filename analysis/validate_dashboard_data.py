#!/usr/bin/env python3
"""Validate the exact compressed CSV assets consumed by dashboard.html."""
from __future__ import annotations
import base64
import csv
import gzip
from io import StringIO
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
FILES = {
    "youth_all_cancers_by_age_band.csv.gz.b64": {"발생연도", "성별", "연령군", "발생자수", "조발생률"},
    "youth_all_cancers_by_year_sex.csv.gz.b64": {"발생연도", "성별", "발생자수", "조발생률"},
    "youth_cancer_type_2023.csv.gz.b64": {"발생연도", "성별", "국제질병분류", "암종", "발생자수", "조발생률"},
    "youth_cancer_type_by_year.csv.gz.b64": {"발생연도", "성별", "국제질병분류", "암종", "연령군", "발생자수", "조발생률"},
}
def main() -> None:
    loaded = {}
    for filename, required in FILES.items():
        path = DATA / filename
        if not path.is_file() or not path.stat().st_size:
            raise SystemExit(f"필수 대시보드 데이터가 없거나 비어 있습니다: {path}")
        try:
            raw = gzip.decompress(base64.b64decode(path.read_text(encoding="ascii").strip()))
            rows = list(csv.DictReader(StringIO(raw.decode("utf-8-sig"))))
        except Exception as exc:
            raise SystemExit(f"{filename}: base64/gzip/CSV 읽기 실패: {exc}") from exc
        if not rows:
            raise SystemExit(f"{filename}: 데이터 행이 없습니다.")
        missing = required - set(rows[0])
        if missing:
            raise SystemExit(f"{filename}: 필수 컬럼 누락: {sorted(missing)}")
        years = {int(float(row["발생연도"])) for row in rows if row.get("발생연도")}
        if not years or min(years) < 1999 or max(years) > 2023:
            raise SystemExit(f"{filename}: 발생연도 범위 오류: {min(years) if years else None}~{max(years) if years else None}")
        for row in rows:
            if row.get("성별") not in {"남자", "여자", "남녀전체"}:
                raise SystemExit(f"{filename}: 예상하지 못한 성별 값: {row.get('성별')!r}")
            try:
                float(row["발생자수"])
                float(row["조발생률"])
            except (TypeError, ValueError):
                raise SystemExit(f"{filename}: 숫자형 지표 오류: {row}")
        loaded[filename] = rows
        print(f"OK {filename}: {len(rows):,} rows, {min(years)}-{max(years)}")
    age_labels = {row["연령군"] for row in loaded["youth_all_cancers_by_age_band.csv.gz.b64"]}
    expected = {"15-19세", "20-24세", "25-29세", "30-34세", "35-39세"}
    if not expected.issubset(age_labels):
        raise SystemExit(f"연령군 라벨 누락: {sorted(expected-age_labels)}")
    cancer_latest_years = {int(float(row["발생연도"])) for row in loaded["youth_cancer_type_2023.csv.gz.b64"]}
    if cancer_latest_years != {2023}:
        raise SystemExit(f"암종 최신 데이터가 2023년이 아닙니다: {sorted(cancer_latest_years)}")
    print("Dashboard data validation passed.")
if __name__ == "__main__":
    main()
