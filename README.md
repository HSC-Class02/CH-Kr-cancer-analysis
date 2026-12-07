# YOUTH CANCER INSIGHT
## 대한민국 청년층 암 발생 데이터 대시보드

국립암센터 국가암등록통계를 활용해 대한민국 15~39세 청년층의 암 발생 현황을 탐색하는 인터랙티브 대시보드입니다.

## 분석 범위
- 대상: 대한민국 15~39세
- 기간: 1999~2023년
- 연령군: 15~19세, 20~24세, 25~29세, 30~34세, 35~39세
- 분류: 성별, 연령대별, 암종별
- 지표: 신규 발생자수, 조발생률(인구 10만 명당)

## 대시보드 메뉴
1. **종합 대시보드** — 핵심 지표, 연도별 발생 추이, 연령 구성, 성별 비교
2. **성별 분석** — 남성·여성 발생자수 및 조발생률의 연도별 비교
3. **연령대 분석** — 5세 단위 연령대별 발생자수·조발생률과 장기 추이
4. **암종 분석** — 최신 연도 암종별 순위, 암종별 장기 추이, 1999~2023 누적 순위
5. **데이터 탐색** — 상세 통계표와 CSV 다운로드

사이드바에서 분석 기간, 연령대, 성별을 선택하면 각 페이지의 분석 결과에 동일하게 반영됩니다.

## 실행 방법
Python 3.10 이상을 권장합니다.

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Streamlit Community Cloud 배포
1. [Streamlit Community Cloud](https://share.streamlit.io/)에 접속합니다.
2. GitHub 계정으로 로그인한 뒤 이 저장소를 선택합니다.
3. Branch를 `main`, Main file path를 `app.py`로 지정합니다.
4. Deploy를 선택합니다.

## 데이터 구조
대시보드는 `data/processed/`에 있는 gzip 압축 및 Base64 인코딩 CSV 파일을 읽습니다.

- `youth_all_cancers_by_age_band.csv.gz.b64`
- `youth_all_cancers_by_year_sex.csv.gz.b64`
- `youth_cancer_type_2023.csv.gz.b64`
- `youth_cancer_type_by_year.csv.gz.b64`
- `youth_cancer_type_summary_1999_2023.csv.gz.b64`

원자료를 다시 가공하려면 국립암센터 원본 CSV를 `data/raw/cancer_incidence_1999_2023.csv` 경로에 둔 뒤 다음 명령을 실행합니다.

```bash
python analysis/build_analysis.py
```

## 데이터 출처
- 국립암센터 중앙암등록본부, 국립암센터_암발생 통계 정보_20260120
- [공공데이터포털 원자료](https://www.data.go.kr/data/3039563/fileData.do)
- [KOSIS 암발생자수](https://kosis.kr/visual/nsportalStats/detailContents.do?listId=D&statJipyoId=3678&vStatJipyoId=4865)
- [국가암정보센터](https://www.cancer.go.kr/lay1/S1T639C640/contents.do)

## 해석 시 유의사항
- 조발생률은 인구 10만 명당 발생자수입니다.
- 연령대별 조발생률을 단순 합산하거나 산술평균하지 않습니다. 여러 연령대를 합친 조발생률은 각 연령대의 인구 분모를 복원해 가중 계산한 근사치이며, 원자료의 소수 첫째 자리 반올림으로 오차가 발생할 수 있습니다.
- 암종별 순위에서는 '모든암' 합계 행을 제외해 개별 암종 간 중복 집계를 방지합니다.
- 발생자수 변화에는 인구 규모와 연령구조 변화도 영향을 미치므로 발생률과 함께 해석해야 합니다.
- 본 프로젝트는 인구집단 통계 분석용이며 개인의 질병 위험이나 암 발생 원인을 진단하지 않습니다.

## 기술 스택
Python · Streamlit · Pandas · Plotly
