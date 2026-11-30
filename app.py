import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="국내 청년 암 발생 대시보드", page_icon="🩺", layout="wide")
st.title("국내 청년층 암 발생 대시보드")
st.caption("대한민국 · 15~39세 · 1999~2023년 | 자료: 중앙암등록본부·국립암센터")

AGE_ORDER = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]
REQUIRED = ["발생연도", "성별", "국제질병분류", "암종", "연령군", "발생자수", "조발생률"]

def normalize_age(v):
    s = str(v).strip().replace(" ", "").replace("~", "-")
    return s if s.endswith("세") else s + "세"

def prepare(raw):
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise ValueError(f"필수 컬럼 누락: {', '.join(missing)}")
    d = raw.copy()
    d["발생연도"] = pd.to_numeric(d["발생연도"], errors="coerce")
    d["발생자수"] = pd.to_numeric(d["발생자수"], errors="coerce")
    d["조발생률"] = pd.to_numeric(d["조발생률"], errors="coerce")
    d["연령군"] = d["연령군"].map(normalize_age)
    d = d[d["발생연도"].between(1999, 2023) & d["연령군"].isin(AGE_ORDER)].copy()
    d["발생연도"] = d["발생연도"].astype(int)
    d["발생자수"] = d["발생자수"].fillna(0)
    return d

def weighted_rate(frame):
    # Reconstruct population denominator from count / crude rate; never sum rates.
    x = frame.dropna(subset=["조발생률"]).copy()
    x = x[x["조발생률"] > 0]
    if x.empty:
        return None
    population = (x["발생자수"] / x["조발생률"] * 100000).sum()
    return (x["발생자수"].sum() / population * 100000) if population else None

def main():
    st.sidebar.header("데이터")
    default_path = Path("data/raw/cancer_incidence_1999_2023.csv")
    uploaded = st.sidebar.file_uploader("국립암센터 원자료 CSV 업로드", type=["csv"])
    if uploaded is not None:
        raw = pd.read_csv(uploaded, encoding="utf-8-sig")
        source_label = "업로드한 원자료"
    elif default_path.exists():
        raw = pd.read_csv(default_path, encoding="utf-8-sig")
        source_label = "저장소 원자료"
    else:
        st.warning("대시보드에 연결할 원자료 CSV가 아직 없습니다.")
        st.markdown("""
        ### 데이터 연결 방법
        1. [공공데이터포털 국립암센터 암발생 통계](https://www.data.go.kr/data/3039563/fileData.do)에서 CSV를 내려받습니다.
        2. 파일을 `data/raw/cancer_incidence_1999_2023.csv`로 저장하거나 왼쪽 메뉴에서 업로드합니다.
        3. CSV는 1999~2023년, 성별·암종·5세 연령군별 발생자수와 조발생률을 포함해야 합니다.
        """)
        st.info("실제 원자료를 연결하기 전에는 수치를 임의로 채우지 않습니다.")
        st.stop()

    try:
        d = prepare(raw)
    except Exception as e:
        st.error(str(e))
        st.stop()
    if d.empty:
        st.error("15~39세 자료가 없습니다. 원자료의 연령군 표기를 확인하세요.")
        st.stop()

    st.sidebar.caption(f"데이터 출처: {source_label}")
    years = sorted(d["발생연도"].unique())
    year_range = st.sidebar.slider("분석 기간", min_value=int(min(years)), max_value=int(max(years)), value=(int(min(years)), int(max(years))))
    selected_age = st.sidebar.multiselect("연령대", AGE_ORDER, default=AGE_ORDER)
    period = d[d["발생연도"].between(year_range[0], year_range[1]) & d["연령군"].isin(selected_age)]
    allc = period[period["암종"].astype(str).str.strip().isin(["모든암", "모든 암", "All cancers"])]
    if allc.empty:
        st.error("원자료에서 '모든암' 합계 행을 찾지 못했습니다.")
        st.stop()

    overall = allc[allc["성별"].eq("남녀전체")].copy()
    if overall.empty:
        overall = allc[allc["성별"].isin(["남자", "여자"])].groupby(["발생연도", "연령군"], as_index=False).agg(발생자수=("발생자수", "sum"))
        overall["성별"] = "남녀전체"
        overall["조발생률"] = pd.NA
    total = int(overall["발생자수"].sum())
    male = int(allc.loc[allc["성별"].eq("남자"), "발생자수"].sum())
    female = int(allc.loc[allc["성별"].eq("여자"), "발생자수"].sum())
    latest_year = int(overall["발생연도"].max())
    latest = overall[overall["발생연도"].eq(latest_year)]
    rate = weighted_rate(latest)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("선택 기간 누적 발생자수", f"{total:,}명")
    c2.metric("남성 발생자수", f"{male:,}명")
    c3.metric("여성 발생자수", f"{female:,}명")
    c4.metric(f"{latest_year}년 청년층 조발생률", f"{rate:,.1f}" if rate is not None else "산출 불가", "명/10만 명")

    st.caption("발생자수는 선택한 연도·연령대의 합계입니다. 조발생률은 연령군별 발생자수와 조발생률로 인구 분모를 복원해 가중 계산하며, 단순 평균·합산하지 않습니다.")

    st.subheader("1. 성별 발생 추이")
    sex = allc[allc["성별"].isin(["남자", "여자"])]
    sex_year = sex.groupby(["발생연도", "성별"], as_index=False)["발생자수"].sum()
    if not sex_year.empty:
        st.plotly_chart(px.line(sex_year, x="발생연도", y="발생자수", color="성별", markers=True, title="연도별 남녀 발생자수"), use_container_width=True)
        rows = []
        for sex_name, group in allc[allc["발생연도"].eq(latest_year) & allc["성별"].isin(["남자", "여자"])].groupby("성별"):
            rows.append({"성별": sex_name, "발생자수": int(group["발생자수"].sum()), "조발생률": weighted_rate(group)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)

    st.subheader("2. 5세 연령대별 발생 현황")
    age = allc[allc["성별"].isin(["남자", "여자"])].groupby(["연령군", "성별"], as_index=False)["발생자수"].sum()
    age["연령군"] = pd.Categorical(age["연령군"], AGE_ORDER, ordered=True)
    age = age.sort_values("연령군")
    st.plotly_chart(px.bar(age, x="연령군", y="발생자수", color="성별", barmode="group", title="연령대·성별 발생자수"), use_container_width=True)

    st.subheader("3. 암종별 발생 현황")
    cancer = period[(period["성별"].eq("남녀전체")) & (~period["암종"].astype(str).str.strip().isin(["모든암", "모든 암", "All cancers"]))].copy()
    cancer_rank = cancer.groupby(["암종"], as_index=False)["발생자수"].sum().sort_values("발생자수", ascending=False).head(15)
    st.plotly_chart(px.bar(cancer_rank.sort_values("발생자수"), x="발생자수", y="암종", orientation="h", title="암종별 발생자수 상위 15개"), use_container_width=True)
    st.caption("암종별 순위는 선택한 기간·연령대의 발생자수 기준입니다. 원자료의 '모든암' 합계 행은 개별 암종과 중복되므로 순위에서 제외했습니다.")

    st.subheader("4. 연도별 데이터 표")
    trend = allc.groupby(["발생연도", "성별"], as_index=False)["발생자수"].sum()
    st.dataframe(trend, hide_index=True, use_container_width=True)

    st.download_button("현재 필터 원자료 CSV 다운로드", period.to_csv(index=False).encode("utf-8-sig"), "youth_cancer_filtered.csv", "text/csv")

    with st.expander("지표 정의 및 해석 유의사항"):
        st.markdown("""
        - **대상 연령:** 15~39세(15~19, 20~24, 25~29, 30~34, 35~39세).
        - **발생자수:** 해당 연도에 새로 발생한 암 환자 수.
        - **조발생률:** 인구 10만 명당 신규 발생자 수. 서로 다른 연령대의 단순 비교에는 인구 구조 차이를 고려해야 합니다.
        - **암종별 순위:** 발생자수 기준이며, 조발생률 순위와는 다를 수 있습니다.
        - **중복 방지:** '모든암' 합계 행과 개별 암종 행을 함께 합산하지 않습니다.
        - 이 대시보드는 인구집단 통계 분석용이며 개인의 질병 위험을 진단하지 않습니다.
        """)

main()
