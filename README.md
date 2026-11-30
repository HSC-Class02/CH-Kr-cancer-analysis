# 한국 청년층 암 발생 분석 (15–39세, 1999–2023)

대한민국의 청년층(15~39세) 암 발생 현황을 국가암등록통계 원자료로 분석하는 프로젝트입니다.

## 분석 범위
- 대상: 15~39세
- 기간: 1999~2023년(25개 연도)
- 연령 구간: 15~19, 20~24, 25~29, 30~34, 35~39세
- 분류: 전체 암, 성별, 연령 구간별, 암종별
- 지표: 신규 발생자수, 조발생률(인구 10만 명당)

## 데이터 출처
1. 국립암센터, **국립암센터_암발생 통계 정보_20260120** (1999~2023, CSV, 37,050행)
   - [공공데이터포털 원자료 페이지](https://www.data.go.kr/data/3039563/fileData.do)
   - 제공 항목: 발생연도, 성별, 국제질병분류, 암종, 연령군, 발생자수, 조발생률
   - 데이터 수정일: 2026-01-20
2. [국가암정보센터 암 발생률](https://www.cancer.go.kr/lay1/S1T639C640/contents.do)
3. [KOSIS 암발생자수](https://kosis.kr/visual/nsportalStats/detailContents.do?listId=D&statJipyoId=3678&vStatJipyoId=4865)

## 원자료 준비
공공데이터포털의 원자료 페이지에서 CSV 파일을 내려받아 다음 경로에 저장합니다.

`data/raw/cancer_incidence_1999_2023.csv`

원자료의 전체 37,050행을 임의로 재구성하거나 추정해 넣지 않습니다. 원본 CSV가 준비되면 아래 분석 스크립트로 청년층 자료를 생성합니다.

## 대시보드 실행

Streamlit 기반 인터랙티브 대시보드는 `app.py`입니다.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

또는 [Streamlit Community Cloud](https://share.streamlit.io/)에서 이 저장소를 연결하고 Main file path에 `app.py`를 지정하면 웹 대시보드로 배포할 수 있습니다. 배포 전에 원자료 CSV를 `data/raw/cancer_incidence_1999_2023.csv` 경로에 추가해야 전체 지표와 그래프가 표시됩니다. 원자료가 없으면 대시보드에서 CSV를 직접 업로드할 수 있습니다.

## 실행 방법
```bash
python -m pip install -r requirements.txt
python analysis/build_analysis.py --input data/raw/cancer_incidence_1999_2023.csv
```

생성 파일:
- `data/processed/youth_all_cancers_by_year_sex.csv`: 연도·성별 전체 암 발생자수
- `data/processed/youth_all_cancers_by_age_band.csv`: 연도·5세 연령대별 전체 암 발생자수
- `data/processed/youth_cancer_type_by_year.csv`: 연도·성별·암종별 발생자수 및 조발생률(원자료 연령대 값)
- `data/processed/youth_cancer_type_summary_1999_2023.csv`: 25년 누적 암종별 발생자수
- `data/processed/youth_annual_totals.csv`: 연도별 청년층 전체 합계

## 분석 시 주의사항
- 원자료의 연령군은 5세 단위이므로 15~39세는 다섯 연령군을 합산합니다. `연령전체`, `85세이상` 등은 포함하지 않습니다.
- 암종별 자료에는 '모든암' 합계 행과 개별 암종 행이 함께 있습니다. 암종별 발생자수를 합산할 때 '모든암'과 개별 암종을 더하면 중복 집계되므로, 전체 규모 분석과 암종별 분석을 분리합니다.
- 연령대별 조발생률은 서로 더할 수 없습니다. 15~39세 전체 조발생률을 산출하려면 각 연령대의 인구 분모가 필요합니다. 본 프로젝트는 원자료의 조발생률을 연령대별로 보존하고, 합산 발생자수와 구분합니다.
- 발생자수 변화는 인구 규모 변화의 영향을 받습니다. 기간 비교에서는 조발생률을 함께 검토합니다.
- 1999~2023년 장기 추세는 진단·등록 체계 및 암종 분류의 변화 가능성을 고려해 해석합니다.
- 본 자료는 인구집단 통계이며 개인의 암 위험도나 원인을 진단하지 않습니다.

## 현재 저장소 상태
분석 기준, 출처, 재현 가능한 처리 스크립트 및 1999년·2023년 공식 공개표에서 확인 가능한 기초 집계가 등록되어 있습니다. 전체 37,050행 원자료 CSV는 공공데이터포털에서 내려받아 `data/raw/`에 추가해야 25개 연도 전체 분석 CSV를 생성할 수 있습니다.

## License / citation
원자료의 이용허락범위는 공공데이터포털에 표시된 조건을 따릅니다. 분석 결과를 재배포하거나 인용할 때는 국립암센터 중앙암등록본부의 국가암등록통계를 출처로 명시하십시오.
