# 🧠 YOUTH CANCER INSIGHT
## 대한민국 청년층 암 발생 데이터 분석 · 인터랙티브 대시보드

국립암센터 국가암등록통계를 바탕으로 대한민국 **15~39세 청년층**의 암 발생 현황과 장기적인 변화 양상을 탐색하는 데이터 분석 프로젝트입니다.

<p align="center">
  <img src="https://img.shields.io/badge/RESEARCH-YOUTH%20CANCER-142B4A?style=for-the-badge" alt="Research">
  <img src="https://img.shields.io/badge/PERIOD-1999--2023-3678F5?style=for-the-badge" alt="Period">
  <img src="https://img.shields.io/badge/STATUS-DASHBOARD%20SOURCE%20ADDED-18A6A6?style=for-the-badge" alt="Status">
  <img src="https://img.shields.io/badge/FOCUS-HEALTH%20DATA-F28C72?style=for-the-badge" alt="Focus">
</p>

<p align="center">
  <a href="dashboard-20261207.html">📊 인터랙티브 대시보드</a> ·
  <a href="index.html">🏠 프로젝트 웹페이지</a> ·
  <a href="app.py">🐍 Streamlit 앱</a>
</p>

---

## 🔎 연구 한눈에 보기

| 항목 | 내용 |
|---|---|
| 연구 주제 | 대한민국 청년층 암 발생 현황 분석 |
| 데이터 | 국립암센터 국가암등록통계 |
| 분석 대상 | 만 15~39세 |
| 분석 기간 | 1999~2023년 |
| 연령 구분 | 15~19세 · 20~24세 · 25~29세 · 30~34세 · 35~39세 |
| 주요 관심 변수 | 성별, 연령대, 암종, 발생연도 |
| 주요 지표 | 신규 발생자수, 조발생률(인구 10만 명당) |

## 📊 대시보드 바로가기

**[인터랙티브 대시보드 열기 →](dashboard-20261207.html)**

대시보드에서 기간·성별·연령대 조건을 변경하며 다음 내용을 살펴볼 수 있습니다.

1. **종합 현황** — 누적 발생자수, 최근 연도 발생자수, 연도별 발생 추이
2. **성별 비교** — 남녀 발생 규모와 연도별 변화
3. **연령대 분석** — 5세 단위 연령군별 발생 구성
4. **암종 분석** — 최신 연도 암종별 순위와 주요 암종의 장기 추이
5. **데이터 탐색** — 분석에 사용한 통계표와 원자료 확인

> 웹 대시보드는 GitHub Pages에서 제공할 수 있도록 정적 HTML로 구성되어 있습니다. 저장소의 GitHub Pages 배포가 활성화되면 `index.html`이 프로젝트 첫 화면으로 제공됩니다.

## 🧭 프로젝트 웹페이지 미리보기

프로젝트 소개 페이지: **[index.html](index.html)**

- 프로젝트 개요와 연구 범위
- 연구 한눈에 보기 표
- 인터랙티브 대시보드 바로가기
- 데이터 출처 안내

## 🗂️ 저장소 구성

```text
CH-Kr-cancer-analysis/
├── .github/
│   └── workflows/
│       └── dashboard-validation.yml
├── .streamlit/
│   └── config.toml
├── analysis/
│   └── build_analysis.py
├── data/
│   ├── raw/
│   └── processed/
│       ├── youth_all_cancers_by_age_band.csv.gz.b64
│       ├── youth_all_cancers_by_year_sex.csv.gz.b64
│       ├── youth_cancer_type_2023.csv.gz.b64
│       ├── youth_cancer_type_by_year.csv.gz.b64
│       └── youth_cancer_type_summary_1999_2023.csv.gz.b64
├── app.py
├── dashboard.html
├── index.html
├── requirements.txt
└── README.md
```

## ⚙️ 실행 방법

### 웹 대시보드
저장소 루트의 `dashboard.html`을 웹 서버 또는 GitHub Pages에서 엽니다. 대시보드는 `data/processed/`의 압축 CSV 데이터를 불러옵니다.

### Streamlit 앱
```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## 🚀 GitHub Pages 배포

1. GitHub 저장소의 **Settings → Pages**로 이동합니다.
2. Build and deployment에서 **Deploy from a branch**를 선택합니다.
3. Branch는 `main`, 폴더는 `/(root)`로 지정합니다.
4. 저장 후 Pages가 배포되면 프로젝트 웹페이지에서 대시보드로 이동할 수 있습니다.

## 📁 데이터 구조

대시보드는 `data/processed/`에 저장된 gzip 압축 및 Base64 인코딩 CSV 파일을 사용합니다.

- `youth_all_cancers_by_age_band.csv.gz.b64`
- `youth_all_cancers_by_year_sex.csv.gz.b64`
- `youth_cancer_type_2023.csv.gz.b64`
- `youth_cancer_type_by_year.csv.gz.b64`
- `youth_cancer_type_summary_1999_2023.csv.gz.b64`

원자료를 다시 가공하려면 국립암센터 원본 CSV를 `data/raw/cancer_incidence_1999_2023.csv`에 배치한 뒤 실행합니다.

```bash
python analysis/build_analysis.py
```

## 📚 데이터 출처

- 국립암센터 중앙암등록본부, 국립암센터_암발생 통계 정보
- [공공데이터포털 원자료](https://www.data.go.kr/data/3039563/fileData.do)
- [KOSIS 암발생자수](https://kosis.kr/visual/nsportalStats/detailContents.do?listId=D&statJipyoId=3678&vStatJipyoId=4865)
- [국가암정보센터](https://www.cancer.go.kr/lay1/S1T639C640/contents.do)

## ⚠️ 해석 시 유의사항

- 본 프로젝트는 인구집단 수준의 통계 분석이며 개인의 암 위험을 진단하거나 예측하지 않습니다.
- 누적 발생자수는 해당 기간 연도별 신규 발생자수의 합계입니다.
- 조발생률을 여러 연령군에 걸쳐 합산·비교할 때에는 인구 분모와 가중 방식에 유의해야 합니다.
- 원자료의 분류 기준 및 갱신에 따라 통계값이 달라질 수 있습니다.
