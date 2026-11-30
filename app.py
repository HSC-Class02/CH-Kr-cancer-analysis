import base64
import gzip
import io
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="국내 청년 암 발생 대시보드", page_icon="🩺", layout="wide")
st.title("국내 청년층 암 발생 대시보드")
st.caption("대한민국 · 15~39세 · 1999~2023년 | 자료: 국립암센터·중앙암등록본부")
DATA = Path("data/processed")
AGE_ORDER = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]

@st.cache_data
def load(name):
    compressed = base64.b64decode((DATA / (name + ".gz.b64")).read_text(encoding="ascii"))
    payload = gzip.decompress(compressed)
    return pd.read_csv(io.BytesIO(payload), encoding="utf-8-sig")

annual = load("youth_all_cancers_by_year_sex.csv")
age = load("youth_all_cancers_by_age_band.csv")
cumulative = load("youth_cancer_type_summary_1999_2023.csv")
latest_cancer = load("youth_cancer_type_2023.csv")
cancer_by_year = load("youth_cancer_type_by_year.csv")

st.sidebar.header("분석 조건")
years = sorted(annual["발생연도"].unique().tolist())
yrange = st.sidebar.slider("분석 기간", int(min(years)), int(max(years)), (int(min(years)), int(max(years))))
ages = st.sidebar.multiselect("연령대", AGE_ORDER, default=AGE_ORDER)
if not ages:
    st.warning("연령대를 하나 이상 선택해 주세요.")
    st.stop()

filtered_age = age[age["발생연도"].between(*yrange) & age["연령군"].isin(ages)]
all_sex = filtered_age[filtered_age["성별"].eq("남녀전체")]
male = filtered_age[filtered_age["성별"].eq("남자")]
female = filtered_age[filtered_age["성별"].eq("여자")]
total_count = int(all_sex["발생자수"].sum())
male_count = int(male["발생자수"].sum())
female_count = int(female["발생자수"].sum())
latest_year = int(all_sex["발생연도"].max())
latest_rows = all_sex[all_sex["발생연도"].eq(latest_year)]
# The source rates are rounded to one decimal; reconstructed pooled rate is approximate.
pop = (latest_rows.loc[latest_rows["조발생률"].gt(0), "발생자수"] /
       latest_rows.loc[latest_rows["조발생률"].gt(0), "조발생률"] * 100000).sum()
latest_rate = latest_rows["발생자수"].sum() / pop * 100000 if pop else None

k1,k2,k3,k4 = st.columns(4)
k1.metric("선택 기간 누적 발생자수", f"{total_count:,}명")
k2.metric("남성 누적 발생자수", f"{male_count:,}명")
k3.metric("여성 누적 발생자수", f"{female_count:,}명")
k4.metric(f"{latest_year}년 조발생률", f"{latest_rate:,.1f}" if latest_rate is not None else "산출 불가", "명/10만 명")
st.caption("조발생률은 인구 10만 명당 발생자수입니다. 서로 다른 연령대의 조발생률은 합산하지 않으며, 선택 연령대 통합률은 각 연령대의 인구 분모를 복원해 가중 계산한 근사치입니다.")

st.subheader("1. 연도별 성별 발생 추이")
trend = filtered_age[filtered_age["성별"].isin(["남자","여자"])].groupby(
    ["발생연도","성별"],as_index=False)["발생자수"].sum()
st.plotly_chart(px.line(trend,x="발생연도",y="발생자수",color="성별",markers=True,
                        title="연도별 남녀 암 발생자수"),use_container_width=True)

st.subheader("2. 연령대별 발생 현황")
age_latest = latest_rows.copy()
age_latest["연령군"] = pd.Categorical(age_latest["연령군"],AGE_ORDER,ordered=True)
st.plotly_chart(px.bar(age_latest.sort_values("연령군"),x="연령군",y="발생자수",
                       title=f"{latest_year}년 연령대별 발생자수"),use_container_width=True)
st.dataframe(age_latest[["연령군","발생자수","조발생률"]].rename(
    columns={"조발생률":"조발생률(명/10만 명)"}),hide_index=True,use_container_width=True)

st.subheader("3. 암종별 발생 순위")
st.caption("아래 순위는 2023년 및 1999~2023년 누적 발생자수 기준입니다. '모든암' 합계 행은 중복 방지를 위해 제외했습니다.")
cancer_sex = st.selectbox("암종별 성별",["남녀전체","남자","여자"])
c1,c2 = st.columns(2)
with c1:
    st.markdown("**2023년 상위 암종**")
    c23=latest_cancer[latest_cancer["성별"].eq(cancer_sex)].sort_values("발생자수",ascending=False).head(15)
    st.plotly_chart(px.bar(c23.sort_values("발생자수"),x="발생자수",y="암종",orientation="h",
                           title="2023년 암종별 발생자수 상위 15개"),use_container_width=True)
    st.dataframe(c23[["암종","발생자수","조발생률"]].rename(
        columns={"조발생률":"조발생률(명/10만 명)"}),hide_index=True,use_container_width=True)
with c2:
    st.markdown("**1999~2023년 누적 상위 암종**")
    cs=cumulative[cumulative["성별"].eq(cancer_sex)].sort_values("누적발생자수",ascending=False).head(15)
    st.plotly_chart(px.bar(cs.sort_values("누적발생자수"),x="누적발생자수",y="암종",orientation="h",
                           title="25년 누적 암종별 발생자수 상위 15개"),use_container_width=True)

st.markdown("**암종별 연도 추이**")
st.caption("연령대 필터와 별개로 15~39세 전체 연령을 합산한 값이며, 기간 필터는 적용됩니다.")
cancer_options = sorted(cancer_by_year["암종"].unique().tolist())
selected_cancer = st.selectbox("추이 확인 암종", cancer_options, index=0)
cancer_trend = cancer_by_year[
    cancer_by_year["성별"].eq(cancer_sex)
    & cancer_by_year["암종"].eq(selected_cancer)
    & cancer_by_year["발생연도"].between(*yrange)
]
ct1, ct2 = st.columns(2)
with ct1:
    st.plotly_chart(px.line(cancer_trend, x="발생연도", y="발생자수", markers=True,
                            title=f"{selected_cancer} 연도별 발생자수 ({cancer_sex})"), use_container_width=True)
with ct2:
    st.plotly_chart(px.line(cancer_trend, x="발생연도", y="조발생률", markers=True,
                            title=f"{selected_cancer} 연도별 조발생률 ({cancer_sex})"), use_container_width=True)

st.subheader("4. 연도별 데이터 표")
st.dataframe(annual[annual["발생연도"].between(*yrange)],hide_index=True,use_container_width=True)
st.download_button("연도·성별 발생 통계 CSV 다운로드",
                   annual[annual["발생연도"].between(*yrange)].to_csv(index=False).encode("utf-8-sig"),
                   "youth_all_cancers_by_year_sex.csv","text/csv")
with st.expander("지표 정의 및 해석 유의사항"):
    st.markdown("""
    - 대상은 15~39세이며 5세 단위 다섯 연령군을 사용합니다.
    - 발생자수는 해당 연도 신규 암 발생자 수입니다.
    - 조발생률은 인구 10만 명당 신규 발생자 수입니다.
    - 15~39세 통합 조발생률은 연령군별 발생자수와 조발생률로 인구 분모를 복원해 가중 계산한 근사치입니다. 원자료의 조발생률이 소수 첫째 자리로 반올림되어 있어 근사값입니다.
    - 암종별 순위는 개별 암종만 포함하며 '모든암' 합계 행은 제외합니다.
    - 발생자수 변화에는 인구 규모 변화도 영향을 미치므로 발생률과 함께 해석해야 합니다.
    - 본 대시보드는 인구집단 통계이며 개인의 암 위험을 진단하지 않습니다.
    """)
