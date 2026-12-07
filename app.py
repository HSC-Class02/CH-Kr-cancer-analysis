from __future__ import annotations

import base64
import gzip
import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# YOUTH CANCER INSIGHT | Korea, ages 15–39, 1999–2023
# ============================================================
st.set_page_config(
    page_title="청년층 암 발생 인사이트",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data" / "processed"
AGE_ORDER = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]
SEX_ORDER = ["남녀전체", "남자", "여자"]
NAVY = "#142B4A"
BLUE = "#3678F5"
TEAL = "#18A6A6"
CORAL = "#F28C72"
PALE = "#EEF3FA"
MUTED = "#738198"

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] {font-family:'DM Sans','Noto Sans KR',sans-serif;}
.stApp {background:#F5F7FB;color:#182B45;}
.block-container {max-width:1480px;padding-top:1.7rem;padding-bottom:3rem;}
[data-testid="stSidebar"] {background:#142B4A;}
[data-testid="stSidebar"] * {color:#F4F7FB;}
[data-testid="stSidebar"] [data-baseweb="select"] * {color:#142B4A;}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {color:#C6D2E1;}
[data-testid="stMetric"] {background:#FFFFFF;border:1px solid #E5EAF2;border-radius:15px;padding:16px 18px;box-shadow:0 3px 14px rgba(20,43,74,.035);}
[data-testid="stMetricLabel"] {color:#738198;font-weight:600;}
[data-testid="stMetricValue"] {color:#142B4A;font-weight:800;}
.hero {background:linear-gradient(115deg,#142B4A 0%,#1C426C 68%,#28718A 100%);padding:30px 34px;border-radius:20px;color:white;margin-bottom:22px;}
.hero .eyebrow {font-size:11px;letter-spacing:2px;color:#9CC2FF;font-weight:800;}
.hero h1 {font-size:clamp(27px,3vw,42px);line-height:1.15;color:white;margin:9px 0;font-weight:800;}
.hero p {color:#D7E3F0;margin:0;font-size:14px;}
.hero .tags {margin-top:18px;display:flex;gap:8px;flex-wrap:wrap;}
.hero .tag {border:1px solid #6E8CAA;color:#E3EDF7;border-radius:30px;padding:5px 10px;font-size:11px;}
.section-kicker {color:#3678F5;font-size:11px;letter-spacing:1.5px;font-weight:800;margin:8px 0 4px;}
.section-title {color:#142B4A;font-size:23px;font-weight:800;margin:0 0 5px;}
.section-desc {color:#738198;font-size:13px;margin:0 0 16px;}
.panel {background:white;border:1px solid #E5EAF2;border-radius:16px;padding:18px 20px;margin:8px 0 14px;}
.note {background:#EAF1FF;border-left:4px solid #3678F5;padding:12px 15px;border-radius:8px;color:#345174;font-size:13px;margin:12px 0;}
.small-muted {color:#8996A8;font-size:11px;}
div[data-testid="stTabs"] button {font-weight:700;}
</style>
""", unsafe_allow_html=True)


# ---------------------------- Data ----------------------------
@st.cache_data(show_spinner=False)
def load_table(stem: str) -> pd.DataFrame:
    path = DATA_DIR / f"{stem}.csv.gz.b64"
    if not path.exists():
        raise FileNotFoundError(f"필수 데이터 파일이 없습니다: {path}")
    encoded = path.read_text(encoding="ascii").strip()
    raw = gzip.decompress(base64.b64decode(encoded))
    df = pd.read_csv(io.BytesIO(raw), encoding="utf-8-sig")
    for col in ["발생연도", "발생자수", "조발생률", "누적발생자수"]:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    if "연령군" in df.columns:
        df["연령군"] = df["연령군"].astype(str).str.strip().str.replace("~", "-", regex=False)
    if "성별" in df.columns:
        df["성별"] = df["성별"].astype(str).str.strip()
    return df


@st.cache_data(show_spinner=False)
def load_all():
    names = {
        "age": "youth_all_cancers_by_age_band",
        "annual": "youth_all_cancers_by_year_sex",
        "cancer_year": "youth_cancer_type_by_year",
        "cancer_2023": "youth_cancer_type_2023",
        "cumulative": "youth_cancer_type_summary_1999_2023",
    }
    return {key: load_table(stem) for key, stem in names.items()}


try:
    DATA = load_all()
    age_df = DATA["age"]
    annual_df = DATA["annual"]
    cancer_year_df = DATA["cancer_year"]
    cancer_2023_df = DATA["cancer_2023"]
    cumulative_df = DATA["cumulative"]
except Exception as exc:
    st.error(f"데이터를 불러오지 못했습니다. data/processed 폴더를 확인해 주세요.\n\n{exc}")
    st.stop()

required = {"발생연도", "성별", "연령군", "발생자수", "조발생률"}
if not required.issubset(age_df.columns):
    st.error(f"연령대 데이터의 필수 컬럼이 없습니다: {sorted(required - set(age_df.columns))}")
    st.stop()

years = sorted(age_df["발생연도"].dropna().astype(int).unique().tolist())
if not years:
    st.error("분석 가능한 연도가 없습니다.")
    st.stop()


# ---------------------------- Helpers ----------------------------
def section(kicker: str, title: str, desc: str = ""):
    st.markdown(
        f'<div class="section-kicker">{kicker}</div><div class="section-title">{title}</div><div class="section-desc">{desc}</div>',
        unsafe_allow_html=True,
    )


def style_chart(fig, height=360, legend=True):
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Noto Sans KR, sans-serif", color=NAVY, size=12),
        margin=dict(l=16, r=18, t=42, b=18),
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1) if legend else dict(visible=False),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E5EAF2", zeroline=False)
    fig.update_yaxes(gridcolor="#EDF1F6", zeroline=False)
    return fig


def pooled_crude_rate(rows: pd.DataFrame):
    """Approximate pooled crude rate from age-band rates rounded to 1 decimal."""
    valid = rows[rows["조발생률"].gt(0) & rows["발생자수"].notna()]
    if valid.empty:
        return None
    estimated_population = (valid["발생자수"] / valid["조발생률"] * 100000).sum()
    count = valid["발생자수"].sum()
    return count / estimated_population * 100000 if estimated_population else None


def clean_cancer_rows(frame: pd.DataFrame):
    if frame.empty or "암종" not in frame.columns:
        return frame.copy()
    return frame[~frame["암종"].astype(str).str.contains("모든암|모든 암|전체|All cancers", case=False, regex=True)].copy()


# ---------------------------- Sidebar ----------------------------
with st.sidebar:
    st.markdown("## ◉ YOUTH CANCER")
    st.markdown("**INSIGHT · DATA DASHBOARD**")
    st.markdown("---")
    page = st.radio(
        "대시보드 메뉴",
        ["종합 대시보드", "성별 분석", "연령대 분석", "암종 분석", "데이터 탐색"],
        label_visibility="visible",
    )
    st.markdown("---")
    st.markdown("### 분석 조건")
    year_range = st.slider("분석 기간", min_value=min(years), max_value=max(years),
                           value=(min(years), max(years)), step=1)
    selected_ages = st.multiselect("연령대", AGE_ORDER, default=AGE_ORDER)
    selected_sex = st.selectbox("성별", SEX_ORDER, index=0)
    st.markdown("---")
    st.markdown("### 분석 범위")
    st.markdown("**대상** 대한민국 15~39세")
    st.markdown("**기간** 1999~2023년")
    st.markdown("**자료** 국립암센터 국가암등록통계")
    st.markdown("---")
    st.caption("인구집단 통계 분석용 자료입니다. 개인의 질병 위험을 진단하지 않습니다.")

if not selected_ages:
    st.warning("분석할 연령대를 하나 이상 선택해 주세요.")
    st.stop()

base = age_df[
    age_df["발생연도"].between(year_range[0], year_range[1])
    & age_df["연령군"].isin(selected_ages)
].copy()
if selected_sex == "남녀전체":
    selected_rows = base[base["성별"].eq("남녀전체")].copy()
else:
    selected_rows = base[base["성별"].eq(selected_sex)].copy()

if selected_rows.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
    st.stop()

latest_year = int(selected_rows["발생연도"].max())
latest_rows = selected_rows[selected_rows["발생연도"].eq(latest_year)].copy()
total_cases = int(selected_rows["발생자수"].fillna(0).sum())
latest_cases = int(latest_rows["발생자수"].fillna(0).sum())
latest_rate = pooled_crude_rate(latest_rows)
first_year = int(selected_rows["발생연도"].min())

# Sex reference for comparison: always use the separate male/female rows.
sex_reference = base[base["성별"].isin(["남자", "여자"])].copy()
sex_totals = sex_reference.groupby("성별", as_index=False)["발생자수"].sum()
male_cases = int(sex_totals.loc[sex_totals["성별"].eq("남자"), "발생자수"].sum())
female_cases = int(sex_totals.loc[sex_totals["성별"].eq("여자"), "발생자수"].sum())
female_share = female_cases / (male_cases + female_cases) * 100 if male_cases + female_cases else 0


# ---------------------------- Header ----------------------------
st.markdown(f"""
<div class="hero">
  <div class="eyebrow">KOREA · CANCER INCIDENCE DATA</div>
  <h1>YOUTH CANCER INSIGHT</h1>
  <p>대한민국 청년층 암 발생 현황을 데이터로 읽다</p>
  <div class="tags">
    <span class="tag">AGE 15–39</span>
    <span class="tag">{year_range[0]}–{year_range[1]}</span>
    <span class="tag">NATIONAL CANCER REGISTRY</span>
  </div>
</div>
""", unsafe_allow_html=True)

# ---------------------------- Overview ----------------------------
if page == "종합 대시보드":
    section("OVERVIEW / 01", "청년층 암 발생 현황", "선택한 조건에 따른 주요 지표와 장기적인 발생 흐름을 확인합니다.")
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("선택 기간 누적 발생자수", f"{total_cases:,}명")
    m2.metric(f"{latest_year}년 발생자수", f"{latest_cases:,}명")
    m3.metric(f"{latest_year}년 조발생률", f"{latest_rate:,.1f}" if latest_rate is not None else "산출 불가", "명 / 인구 10만 명")
    m4.metric("여성 발생자 비중", f"{female_share:.1f}%", "선택 기간 · 남녀 비교 기준")

    st.markdown('<div class="small-muted">※ 누적 발생자수는 연도별 신규 발생자수의 합입니다. 조발생률은 선택한 연령군의 인구 분모를 복원해 가중 계산한 근사치입니다.</div>', unsafe_allow_html=True)
    st.write("")
    left, right = st.columns([1.45, 1])
    with left:
        st.markdown("**연도별 청년층 암 발생 추이**")
        trend = sex_reference.groupby(["발생연도", "성별"], as_index=False)["발생자수"].sum()
        if selected_sex != "남녀전체":
            trend = trend[trend["성별"].eq(selected_sex)]
        fig = px.line(trend, x="발생연도", y="발생자수", color="성별", markers=True,
                      color_discrete_map={"남자": BLUE, "여자": CORAL},
                      labels={"발생연도": "발생연도", "발생자수": "발생자수(명)", "성별": "성별"})
        fig.update_traces(line=dict(width=3), marker=dict(size=5))
        st.plotly_chart(style_chart(fig, 390), use_container_width=True)
    with right:
        st.markdown("**연령대별 누적 발생 구성**")
        age_mix = selected_rows.groupby("연령군", as_index=False)["발생자수"].sum()
        age_mix["연령군"] = pd.Categorical(age_mix["연령군"], AGE_ORDER, ordered=True)
        age_mix = age_mix.sort_values("연령군")
        fig = px.pie(age_mix, names="연령군", values="발생자수", hole=.62,
                     color_discrete_sequence=[BLUE, TEAL, "#8EA8D4", CORAL, "#B9C7D9"])
        fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(style_chart(fig, 390, legend=False), use_container_width=True)

    section("KEY COMPARISON", "성별 발생자수 비교", "남성과 여성의 누적 발생자수를 같은 기간과 연령대 조건으로 비교합니다.")
    sex_chart = px.bar(sex_totals, x="성별", y="발생자수", color="성별",
                       color_discrete_map={"남자": BLUE, "여자": CORAL}, text_auto=",",
                       labels={"성별": "성별", "발생자수": "발생자수(명)"})
    st.plotly_chart(style_chart(sex_chart, 300, legend=False), use_container_width=True)
    st.markdown('<div class="note">발생자수는 인구 규모의 영향을 받습니다. 성별·연령대 간 위험도를 비교할 때에는 발생자수뿐 아니라 인구 10만 명당 조발생률도 함께 확인해야 합니다.</div>', unsafe_allow_html=True)

# ---------------------------- Sex analysis ----------------------------
elif page == "성별 분석":
    section("SEX ANALYSIS / 02", "성별 암 발생 비교", "남성·여성의 신규 발생자수와 조발생률을 비교합니다.")
    by_sex = sex_reference.groupby(["발생연도", "성별"], as_index=False).agg(발생자수=("발생자수", "sum"))
    annual_rates = []
    for (yr, sex), group in sex_reference.groupby(["발생연도", "성별"]):
        rate = pooled_crude_rate(group)
        annual_rates.append({"발생연도": yr, "성별": sex, "조발생률": rate})
    rate_df = pd.DataFrame(annual_rates)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("**연도별 발생자수**")
        fig = px.line(by_sex, x="발생연도", y="발생자수", color="성별", markers=True,
                      color_discrete_map={"남자": BLUE, "여자": CORAL},
                      labels={"발생연도": "발생연도", "발생자수": "발생자수(명)", "성별": "성별"})
        fig.update_traces(line=dict(width=3))
        st.plotly_chart(style_chart(fig, 370), use_container_width=True)
    with c2:
        st.markdown("**연도별 조발생률**")
        fig = px.line(rate_df, x="발생연도", y="조발생률", color="성별", markers=True,
                      color_discrete_map={"남자": BLUE, "여자": CORAL},
                      labels={"발생연도": "발생연도", "조발생률": "조발생률(명/10만 명)", "성별": "성별"})
        fig.update_traces(line=dict(width=3))
        st.plotly_chart(style_chart(fig, 370), use_container_width=True)
    latest_sex = by_sex[by_sex["발생연도"].eq(latest_year)]
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{latest_year}년 성별 발생자수**")
        fig = px.bar(latest_sex, x="성별", y="발생자수", color="성별",
                     color_discrete_map={"남자": BLUE, "여자": CORAL}, text_auto=",",
                     labels={"성별": "성별", "발생자수": "발생자수(명)"})
        st.plotly_chart(style_chart(fig, 310, legend=False), use_container_width=True)
    with c2:
        st.markdown("**선택 기간 성별 누적 발생자수**")
        fig = px.pie(sex_totals, names="성별", values="발생자수", hole=.58,
                     color="성별", color_discrete_map={"남자": BLUE, "여자": CORAL})
        fig.update_traces(textposition="inside", textinfo="percent+label")
        st.plotly_chart(style_chart(fig, 310, legend=False), use_container_width=True)
    st.dataframe(by_sex.pivot(index="발생연도", columns="성별", values="발생자수").reset_index(),
                 hide_index=True, use_container_width=True)

# ---------------------------- Age analysis ----------------------------
elif page == "연령대 분석":
    section("AGE ANALYSIS / 03", "5세 단위 연령대별 비교", "15~39세를 다섯 구간으로 나누어 발생자수와 조발생률의 차이를 살펴봅니다.")
    age_latest = latest_rows.copy()
    age_latest["연령군"] = pd.Categorical(age_latest["연령군"], AGE_ORDER, ordered=True)
    age_latest = age_latest.sort_values("연령군")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown(f"**{latest_year}년 연령대별 발생자수**")
        fig = px.bar(age_latest, x="연령군", y="발생자수", color="발생자수",
                     color_continuous_scale=["#C9D9FA", BLUE], text_auto=",",
                     labels={"연령군": "연령대", "발생자수": "발생자수(명)"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig, 370, legend=False), use_container_width=True)
    with c2:
        st.markdown(f"**{latest_year}년 연령대별 조발생률**")
        fig = px.line(age_latest, x="연령군", y="조발생률", markers=True,
                      labels={"연령군": "연령대", "조발생률": "조발생률(명/10만 명)"})
        fig.update_traces(line=dict(color=TEAL, width=3), marker=dict(size=9, color=TEAL))
        st.plotly_chart(style_chart(fig, 370, legend=False), use_container_width=True)

    st.markdown("**연도별 연령대 발생자수 변화**")
    age_trend = selected_rows.groupby(["발생연도", "연령군"], as_index=False)["발생자수"].sum()
    fig = px.line(age_trend, x="발생연도", y="발생자수", color="연령군", markers=False,
                  category_orders={"연령군": AGE_ORDER},
                  labels={"발생연도": "발생연도", "발생자수": "발생자수(명)", "연령군": "연령대"})
    st.plotly_chart(style_chart(fig, 390), use_container_width=True)

    display = age_latest[["연령군", "발생자수", "조발생률"]].copy()
    display["조발생률"] = display["조발생률"].round(1)
    st.dataframe(display.rename(columns={"연령군": "연령대", "발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"}),
                 hide_index=True, use_container_width=True)
    st.markdown('<div class="note">연령대가 여러 개인 경우 조발생률은 각 연령대 인구 분모를 복원해 가중 계산합니다. 연령대별 조발생률을 단순 합산하거나 산술평균하지 않습니다.</div>', unsafe_allow_html=True)

# ---------------------------- Cancer type ----------------------------
elif page == "암종 분석":
    section("CANCER TYPE / 04", "암종별 발생 구조", "주요 암종의 발생 규모와 1999~2023년 장기 변화를 확인합니다.")
    cancer_sex = selected_sex
    if cancer_sex == "남녀전체":
        cancer_sex = "남녀전체"
    current = cancer_year_df[
        cancer_year_df["발생연도"].eq(latest_year)
        & cancer_year_df["성별"].eq(cancer_sex)
    ].copy()
    if current.empty and latest_year == 2023:
        current = cancer_2023_df[cancer_2023_df["성별"].eq(cancer_sex)].copy()
    current = clean_cancer_rows(current)
    if current.empty:
        st.info("선택한 성별·연도에 해당하는 암종 데이터가 없습니다.")
    else:
        top = current.sort_values("발생자수", ascending=False).head(15)
        c1, c2 = st.columns([1.2, 1])
        with c1:
            st.markdown(f"**{latest_year}년 암종별 발생자수 TOP 15**")
            fig = px.bar(top.sort_values("발생자수"), x="발생자수", y="암종", orientation="h",
                         color="발생자수", color_continuous_scale=["#C9D9FA", BLUE],
                         labels={"암종": "암종", "발생자수": "발생자수(명)"})
            fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(style_chart(fig, 520, legend=False), use_container_width=True)
        with c2:
            st.markdown("**상위 암종 구성**")
            pie = top.head(7)
            fig = px.pie(pie, names="암종", values="발생자수", hole=.58,
                         color_discrete_sequence=[BLUE, TEAL, CORAL, "#8EA8D4", "#9DB9AE", "#B9C7D9", "#A6A0D8"])
            fig.update_traces(textposition="outside", textinfo="percent+label")
            st.plotly_chart(style_chart(fig, 520, legend=False), use_container_width=True)
        if "조발생률" in top.columns:
            table = top[["암종", "발생자수", "조발생률"]].copy()
            table["조발생률"] = table["조발생률"].round(2)
            st.dataframe(table.rename(columns={"발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"}),
                         hide_index=True, use_container_width=True)

    st.markdown("---")
    st.markdown("**암종별 장기 추이**")
    cancer_choices = sorted(cancer_year_df.loc[
        cancer_year_df["성별"].eq(cancer_sex), "암종"
    ].dropna().astype(str).unique().tolist())
    cancer_choices = [x for x in cancer_choices if not any(t in x for t in ["모든암", "모든 암", "전체", "All cancers"])]
    if cancer_choices:
        preferred = "갑상선" if "갑상선" in cancer_choices else cancer_choices[0]
        selected_cancer = st.selectbox("분석할 암종", cancer_choices, index=cancer_choices.index(preferred))
        trend = cancer_year_df[
            cancer_year_df["성별"].eq(cancer_sex)
            & cancer_year_df["암종"].astype(str).eq(selected_cancer)
            & cancer_year_df["발생연도"].between(year_range[0], year_range[1])
        ].copy()
        c1, c2 = st.columns(2)
        with c1:
            fig = px.line(trend, x="발생연도", y="발생자수", markers=True,
                          labels={"발생연도": "발생연도", "발생자수": "발생자수(명)"})
            fig.update_traces(line=dict(color=BLUE, width=3))
            st.plotly_chart(style_chart(fig, 330, legend=False), use_container_width=True)
        with c2:
            fig = px.line(trend, x="발생연도", y="조발생률", markers=True,
                          labels={"발생연도": "발생연도", "조발생률": "조발생률(명/10만 명)"})
            fig.update_traces(line=dict(color=TEAL, width=3))
            st.plotly_chart(style_chart(fig, 330, legend=False), use_container_width=True)

    st.markdown("---")
    st.markdown("**1999~2023년 누적 암종 순위**")
    cumulative = clean_cancer_rows(cumulative_df[cumulative_df["성별"].eq(cancer_sex)].copy())
    if not cumulative.empty:
        value_col = "누적발생자수" if "누적발생자수" in cumulative.columns else "발생자수"
        top_cum = cumulative.sort_values(value_col, ascending=False).head(12)
        fig = px.bar(top_cum.sort_values(value_col), x=value_col, y="암종", orientation="h",
                     color=value_col, color_continuous_scale=["#C9D9FA", NAVY],
                     labels={value_col: "누적 발생자수(명)", "암종": "암종"})
        fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(style_chart(fig, 430, legend=False), use_container_width=True)
    else:
        st.info("선택한 성별의 누적 암종 자료가 없습니다.")

# ---------------------------- Data explorer ----------------------------
elif page == "데이터 탐색":
    section("DATA EXPLORER / 05", "통계 데이터 탐색", "선택한 조건의 원 통계표를 확인하고 CSV 파일로 내려받을 수 있습니다.")
    table = selected_rows.sort_values(["발생연도", "연령군"]).copy()
    table["조발생률"] = table["조발생률"].round(2)
    st.metric("표시 데이터 행 수", f"{len(table):,}행")
    st.dataframe(table.rename(columns={
        "발생연도": "발생연도", "성별": "성별", "연령군": "연령대",
        "발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"
    }), hide_index=True, use_container_width=True)
    csv_data = table.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "↓ 선택 데이터 CSV 다운로드",
        data=csv_data,
        file_name=f"youth_cancer_{year_range[0]}_{year_range[1]}_{selected_sex}.csv",
        mime="text/csv",
        type="primary",
    )
    st.markdown("---")
    with st.expander("데이터 출처 및 지표 해설"):
        st.markdown("""
        - **자료 제공:** 국립암센터 중앙암등록본부, 국립암센터_암발생 통계 정보_20260120
        - **분석 범위:** 대한민국 15~39세, 1999~2023년
        - **연령군:** 15~19세, 20~24세, 25~29세, 30~34세, 35~39세
        - **발생자수:** 해당 연도에 새롭게 암 진단을 받은 신규 발생자 수
        - **조발생률:** 인구 10만 명당 신규 암 발생자 수
        - 연령 통합 조발생률은 각 연령대의 발생자수와 조발생률로 인구 분모를 역산한 근사치입니다. 원자료의 조발생률 반올림으로 오차가 발생할 수 있습니다.
        - 암종별 순위에서는 '모든암' 합계 행을 제외해 개별 암종의 중복 집계를 방지합니다.
        - 발생자수 변화는 인구 규모와 연령구조 변화의 영향을 받으므로 발생률과 함께 해석해야 합니다.
        - 본 대시보드는 인구집단 통계 분석용이며 개인의 질병 위험이나 암 발생 원인을 진단하지 않습니다.
        """)

# ---------------------------- Footer ----------------------------
st.markdown("---")
st.markdown(
    '<div class="small-muted">SOURCE · 국립암센터 중앙암등록본부 국가암등록통계 &nbsp; | &nbsp; PERIOD · 1999–2023 &nbsp; | &nbsp; AGE · 15–39</div>',
    unsafe_allow_html=True,
)
