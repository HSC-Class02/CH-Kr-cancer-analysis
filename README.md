# YOUTH CANCER INSIGHT — 한국 청년층 암 발생 데이터 대시보드

국립암센터 국가암등록통계를 바탕으로 대한민국 15~39세 청년층의 암 발생 현황을 살펴보는 인터랙티브 대시보드입니다.

## 대시보드 구성
- **전체 흐름:** 선택 기간의 누적 발생자수, 최신 연도 발생자수·조발생률, 연도별 성별 발생 추이
- **연령대 분석:** 15~19세부터 35~39세까지 5세 단위 발생자수와 조발생률 비교
- **암종 분석:** 선택 연도 암종별 순위, 암종별 장기 추이, 1999~2023년 누적 암종 순위
- **데이터 탐색:** 필터링된 통계표 확인 및 CSV 다운로드

## 분석 범위
- 대상: 대한민국 15~39세
- 기간: 1999~2023년
- 연령군: 15~19세, 20~24세, 25~29세, 30~34세, 35~39세
- 분류: 성별, 연령대별, 암종별
- 지표: 신규 발생자수, 조발생률(인구 10만 명당)

## 실행 방법
Python 3.10 이상을 권장합니다.

\`\`\`bash
python -m pip install -r requirements.txt
streamlit run app.py
\`\`\`

브라우저에서 Streamlit이 안내하는 로컬 주소를 열면 대시보드를 확인할 수 있습니다.

## Streamlit Community Cloud 배포
1. [Streamlit Community Cloud](https://share.streamlit.io/)에 접속합니다.
2. GitHub 계정으로 로그인하고 이 저장소를 선택합니다.
3. Branch는 \`main\`, Main file path는 \`app.py\`로 지정합니다.
4. Deploy를 선택합니다.

## 데이터 파일
대시보드는 \`data/processed/\`에 저장된 gzip 압축 및 Base64 인코딩 CSV 파일을 직접 읽습니다. 원본 CSV 전체를 다시 내려받지 않아도 저장소의 가공 데이터를 사용해 실행할 수 있습니다.

- \`youth_all_cancers_by_age_band.csv.gz.b64\`
- \`youth_all_cancers_by_year_sex.csv.gz.b64\`
- \`youth_cancer_type_2023.csv.gz.b64\`
- \`youth_cancer_type_by_year.csv.gz.b64\`
- \`youth_cancer_type_summary_1999_2023.csv.gz.b64\`

## 출처
- 국립암센터, 국립암센터_암발생 통계 정보_20260120
- [공공데이터포털 원자료](https://www.data.go.kr/data/3039563/fileData.do)
- [KOSIS 암발생자수](https://kosis.kr/visual/nsportalStats/detailContents.do?listId=D&statJipyoId=3678&vStatJipyoId=4865)

## 해석 시 유의사항
- 조발생률은 인구 10만 명당 발생자수입니다.
- 서로 다른 연령대의 조발생률을 단순 합산하거나 산술평균하지 않습니다. 연령 통합률은 연령대별 인구 분모를 복원해 가중 계산한 근사치이며, 원자료 조발생률의 소수 첫째 자리 반올림으로 오차가 있을 수 있습니다.
- 암종별 순위는 개별 암종만 포함하고 '모든암' 합계 행은 제외합니다.
- 발생자수 변화에는 인구 규모 변화도 영향을 미치므로 발생률과 함께 해석해야 합니다.
- 본 프로젝트는 인구집단 통계 분석용이며 개인의 질병 위험이나 암 발생 원인을 진단하지 않습니다.
