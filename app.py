import base64
import gzip
import io
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ------------------------------------------------------------
# Page setup
# ------------------------------------------------------------
st.set_page_config(
    page_title="YOUTH CANCER INSIGHT | 청년 암 발생 데이터",
    page_icon="◉",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAVY = "#142B4A"
BLUE = "#2F6BFF"
CYAN = "#36B9C7"
ORANGE = "#F39A52"
MUTED = "#728198"
BG = "#F4F7FB"
AGE_ORDER = ["15-19세", "20-24세", "25-29세", "30-34세", "35-39세"]
SEX_ORDER = ["남녀전체", "남자", "여자"]
DATA_DIR = Path("data/processed")

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Noto+Sans+KR:wght@400;500;600;700;800&display=swap');
    html, body, [class*="css"] { font-family: 'DM Sans','Noto Sans KR',sans-serif; }
    .stApp { background: #F4F7FB; }
    [data-testid="stHeader"] { background: rgba(244,247,251,.92); }
    [data-testid="stSidebar"] { background: #142B4A; }
    [data-testid="stSidebar"] * { color: #F4F7FB !important; }
    [data-testid="stSidebar"] [data-baseweb="select"] * { color: #142B4A !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #B9C8DB !important; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1440px; }
    .eyebrow { color: #2F6BFF; font-size: .75rem; letter-spacing: .16em; font-weight: 800; }
    .hero { background: linear-gradient(115deg,#142B4A 0%,#1C426C 68%,#28618B 100%);
            border-radius: 22px; padding: 30px 34px; color: white; margin-bottom: 22px; }
    .hero h1 { color: white; font-size: clamp(1.7rem,3vw,2.55rem); line-height: 1.18;
               margin: 8px 0 10px 0; font-weight: 800; }
    .hero p { color: #D6E2F0; margin: 0; font-size: .95rem; }
    .hero-tag { display:inline-block; padding:6px 10px; border:1px solid #7896B8;
                border-radius:99px; color:#D6E2F0; font-size:.72rem; margin-right:6px; }
    .section-kicker { color:#2F6BFF; font-size:.72rem; letter-spacing:.12em; font-weight:800; margin-bottom:4px; }
    .section-title { color:#142B4A; font-size:1.28rem; font-weight:800; margin:0 0 4px 0; }
    .section-sub { color:#728198; font-size:.85rem; margin-bottom:14px; }
    .metric-card { background:white; border:1px solid #E4EAF2; border-radius:16px;
                   padding:17px 19px; min-height:118px; box-shadow:0 4px 16px rgba(20,43,74,.035); }
    .metric-label { color:#728198; font-size:.78rem; font-weight:600; }
    .metric-value { color:#142B4A; font-size:1.75rem; font-weight:800; margin-top:7px; line-height:1.15; }
    .metric-note { color:#91A0B3; font-size:.72rem; margin-top:7px; }
    .insight { background:#EAF1FF; border-left:4px solid #2F6BFF; padding:13px 16px;
               border-radius:8px; color:#28456B; font-size:.88rem; margin:10px 0 18px 0; }
    .source-note { color:#8996A8; font-size:.73rem; }
    div[data-testid="stMetric"] { background:white; border:1px solid #E4EAF2; border-radius:16px; padding:15px 18px; }
    div[data-testid="stMetricLabel"] { color:#728198; }
    div[data-testid="stMetricValue"] { color:#142B4A; }
    div[data-testid="stTabs"] button { font-weight:700; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------
# Data loading
# ------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_table(name: str) -> pd.DataFrame:
    file_path = DATA_DIR / f"{name}.csv.gz.b64"
    if not file_path.exists():
        raise FileNotFoundError(f"데이터 파일을 찾을 수 없습니다: {file_path}")
    compressed = base64.b64decode(file_path.read_text(encoding="ascii"))
    payload = gzip.decompress(compressed)
    frame = pd.read_csv(io.BytesIO(payload), encoding="utf-8-sig")
    if "발생연도" in frame.columns:
        frame["발생연도"] = pd.to_numeric(frame["발생연도"], errors="coerce").astype("Int64")
    if "발생자수" in frame.columns:
        frame["발생자수"] = pd.to_numeric(frame["발생자수"], errors="coerce").fillna(0)
    if "조발생률" in frame.columns:
        frame["조발생률"] = pd.to_numeric(frame["조발생률"], errors="coerce")
    return frame


try:
    age_data = load_table("youth_all_cancers_by_age_band")
    annual_data = load_table("youth_all_cancers_by_year_sex")
    cancer_2023 = load_table("youth_cancer_type_2023")
    cancer_year = load_table("youth_cancer_type_by_year")
    cancer_cumulative = load_table("youth_cancer_type_summary_1999_2023")
except Exception as exc:
    st.error(f"데이터를 불러오지 못했습니다. 저장소의 data/processed 파일을 확인해 주세요. ({exc})")
    st.stop()

required = {"발생연도", "성별", "연령군", "발생자수", "조발생률"}
if not required.issubset(age_data.columns):
    st.error(f"연령대 데이터의 필수 컬럼이 부족합니다: {sorted(required - set(age_data.columns))}")
    st.stop()

valid_years = sorted(int(y) for y in age_data["발생연도"].dropna().unique())
if not valid_years:
    st.error("분석 가능한 발생연도 데이터가 없습니다.")
    st.stop()


# ------------------------------------------------------------
# Sidebar filters
# ------------------------------------------------------------
with st.sidebar:
    st.markdown("## ◉ YOUTH CANCER")
    st.markdown("**DATA INSIGHT**")
    st.markdown("---")
    st.markdown("### 분석 조건")
    year_range = st.slider(
        "분석 기간",
        min_value=min(valid_years),
        max_value=max(valid_years),
        value=(min(valid_years), max(valid_years)),
        step=1,
    )
    selected_ages = st.multiselect("연령대", AGE_ORDER, default=AGE_ORDER)
    selected_sex = st.selectbox("성별", SEX_ORDER, index=0)
    st.markdown("---")
    st.markdown("### 데이터 안내")
    st.markdown("**대상**  대한민국 15~39세")
    st.markdown("**기간**  1999~2023년")
    st.markdown("**출처**  국립암센터 국가암등록통계")
    st.markdown("---")
    st.caption("인구집단 통계 분석용 대시보드이며 개인의 질병 위험을 진단하지 않습니다.")

if not selected_ages:
    st.warning("분석할 연령대를 하나 이상 선택해 주세요.")
    st.stop()

sex_for_rows = ["남자", "여자"] if selected_sex == "남녀전체" else [selected_sex]
filtered_age = age_data[
    age_data["발생연도"].between(year_range[0], year_range[1])
    & age_data["연령군"].isin(selected_ages)
    & age_data["성별"].isin(sex_for_rows + (["남녀전체"] if selected_sex == "남녀전체" else []))
].copy()

# Prefer the source's combined-sex rows for total counts/rates.
if selected_sex == "남녀전체":
    metric_rows = filtered_age[filtered_age["성별"].eq("남녀전체")].copy()
else:
    metric_rows = filtered_age[filtered_age["성별"].eq(selected_sex)].copy()

if metric_rows.empty:
    st.warning("선택한 조건에 해당하는 데이터가 없습니다.")
    st.stop()

latest_year = int(metric_rows["발생연도"].max())
latest_rows = metric_rows[metric_rows["발생연도"].eq(latest_year)]
period_total = int(metric_rows["발생자수"].sum())
latest_total = int(latest_rows["발생자수"].sum())

# Reconstruct population denominators from each age band's rounded crude rate.
valid_rate_rows = latest_rows[latest_rows["조발생률"].gt(0)].copy()
estimated_population = (
    (valid_rate_rows["발생자수"] / valid_rate_rows["조발생률"] * 100000).sum()
    if not valid_rate_rows.empty else 0
)
latest_rate = latest_total / estimated_population * 100000 if estimated_population else None

sex_reference = age_data[
    age_data["발생연도"].between(year_range[0], year_range[1])
    & age_data["연령군"].isin(selected_ages)
    & age_data["성별"].isin(["남자", "여자"])
]
male_total = int(sex_reference.loc[sex_reference["성별"].eq("남자"), "발생자수"].sum())
female_total = int(sex_reference.loc[sex_reference["성별"].eq("여자"), "발생자수"].sum())
female_share = female_total / (male_total + female_total) * 100 if male_total + female_total else 0


# ------------------------------------------------------------
# Header and KPI row
# ------------------------------------------------------------
st.markdown(
    f"""
    <div class="hero">
      <div class="eyebrow" style="color:#9CC2FF">KOREA · CANCER INCIDENCE DATA</div>
      <h1>YOUTH CANCER<br>INSIGHT</h1>
      <p>청년층 암 발생 현황을 데이터로 읽다</p>
      <div style="margin-top:18px">
        <span class="hero-tag">15–39 YEARS</span>
        <span class="hero-tag">{year_range[0]}–{year_range[1]}</span>
        <span class="hero-tag">NATIONAL CANCER REGISTRY</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown('<div class="section-kicker">AT A GLANCE</div><div class="section-title">핵심 지표</div>', unsafe_allow_html=True)
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("선택 기간 누적 발생자수", f"{period_total:,}명")
with k2:
    st.metric(f"{latest_year}년 발생자수", f"{latest_total:,}명")
with k3:
    st.metric(f"{latest_year}년 조발생률", f"{latest_rate:,.1f}" if latest_rate is not None else "산출 불가", "명 / 10만 명")
with k4:
    st.metric("선택 기간 여성 비중", f"{female_share:.1f}%", "남녀전체 선택 시 참고 지표")

st.markdown(
    '<div class="source-note">※ 선택한 연령대·성별·기간 기준입니다. 조발생률은 인구 10만 명당 신규 발생자 수이며, 연령 통합률은 연령대별 인구 분모를 복원해 가중 계산한 근사치입니다.</div>',
    unsafe_allow_html=True,
)
st.markdown("")


# ------------------------------------------------------------
# Chart helpers
# ------------------------------------------------------------
def chart_layout(fig, height=360):
    fig.update_layout(
        height=height,
        paper_bgcolor="white",
        plot_bgcolor="white",
        font=dict(family="Noto Sans KR, sans-serif", color=NAVY, size=12),
        margin=dict(l=18, r=18, t=55, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        hoverlabel=dict(bgcolor=NAVY, font_color="white"),
    )
    fig.update_xaxes(showgrid=False, linecolor="#E7ECF3", zeroline=False)
    fig.update_yaxes(gridcolor="#EDF1F6", zeroline=False)
    return fig


# ------------------------------------------------------------
# Dashboard tabs
# ------------------------------------------------------------
tab_overview, tab_age, tab_cancer, tab_data = st.tabs(
    ["01  전체 흐름", "02  연령대 분석", "03  암종 분석", "04  데이터 탐색"]
)

with tab_overview:
    st.markdown('<div class="section-kicker">TREND OVERVIEW</div><div class="section-title">연도별 암 발생 흐름</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">선택한 기간 동안 청년층에서 발생한 암 신규 환자 수의 변화입니다.</div>', unsafe_allow_html=True)

    trend_rows = filtered_age[filtered_age["성별"].isin(["남자", "여자"])].copy()
    trend = trend_rows.groupby(["발생연도", "성별"], as_index=False)["발생자수"].sum()
    if selected_sex != "남녀전체":
        trend = trend[trend["성별"].eq(selected_sex)]
    fig = px.line(
        trend, x="발생연도", y="발생자수", color="성별", markers=True,
        color_discrete_map={"남자": BLUE, "여자": ORANGE},
        labels={"발생연도": "발생연도", "발생자수": "발생자수", "성별": "성별"},
    )
    fig.update_traces(line=dict(width=3), marker=dict(size=6))
    st.plotly_chart(chart_layout(fig, 390), use_container_width=True)

    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("**성별 누적 발생자수**")
        sex_totals = filtered_age[filtered_age["성별"].isin(["남자", "여자"])].groupby("성별", as_index=False)["발생자수"].sum()
        sex_fig = px.bar(
            sex_totals, x="성별", y="발생자수", color="성별",
            color_discrete_map={"남자": BLUE, "여자": ORANGE},
            labels={"성별": "성별", "발생자수": "발생자수"},
            text_auto=",",
        )
        sex_fig.update_layout(showlegend=False)
        st.plotly_chart(chart_layout(sex_fig, 310), use_container_width=True)
    with right:
        st.markdown("**선택 조건별 연령 구성**")
        age_totals = metric_rows.groupby("연령군", as_index=False)["발생자수"].sum()
        age_totals["연령군"] = pd.Categorical(age_totals["연령군"], AGE_ORDER, ordered=True)
        age_totals = age_totals.sort_values("연령군")
        age_fig = px.pie(
            age_totals, names="연령군", values="발생자수", hole=.62,
            color_discrete_sequence=[BLUE, CYAN, "#8CA7D8", ORANGE, "#B7C5D9"],
        )
        age_fig.update_traces(textposition="outside", textinfo="percent+label")
        st.plotly_chart(chart_layout(age_fig, 310), use_container_width=True)

    st.markdown(
        '<div class="insight">해석할 때는 발생자수와 조발생률을 함께 확인해야 합니다. 발생자수 증감에는 해당 연령대 인구 규모의 변화도 영향을 줍니다.</div>',
        unsafe_allow_html=True,
    )

with tab_age:
    st.markdown('<div class="section-kicker">AGE GROUP COMPARISON</div><div class="section-title">5세 단위 연령대별 비교</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="section-sub">{latest_year}년 기준 발생자수와 조발생률을 비교합니다.</div>', unsafe_allow_html=True)

    age_latest = latest_rows.copy()
    age_latest["연령군"] = pd.Categorical(age_latest["연령군"], AGE_ORDER, ordered=True)
    age_latest = age_latest.sort_values("연령군")
    a1, a2 = st.columns(2)
    with a1:
        count_fig = px.bar(
            age_latest, x="연령군", y="발생자수",
            color="발생자수", color_continuous_scale=["#BFD2FF", BLUE],
            labels={"연령군": "연령대", "발생자수": "발생자수"},
            text_auto=",",
        )
        count_fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_layout(count_fig, 360), use_container_width=True)
    with a2:
        rate_fig = px.line(
            age_latest, x="연령군", y="조발생률", markers=True,
            labels={"연령군": "연령대", "조발생률": "조발생률 (명/10만 명)"},
        )
        rate_fig.update_traces(line=dict(color=CYAN, width=3), marker=dict(size=10, color=CYAN))
        st.plotly_chart(chart_layout(rate_fig, 360), use_container_width=True)

    display_age = age_latest[["연령군", "발생자수", "조발생률"]].copy()
    display_age["조발생률"] = display_age["조발생률"].map(lambda x: f"{x:,.1f}" if pd.notna(x) else "-")
    st.dataframe(
        display_age.rename(columns={"연령군": "연령대", "발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"}),
        hide_index=True, use_container_width=True,
    )
    st.caption("선택한 연령대가 여러 개인 경우 통합 조발생률은 각 연령대의 인구 분모를 복원해 가중 계산합니다. 연령대별 조발생률을 단순 합산하거나 평균하지 않습니다.")

with tab_cancer:
    st.markdown('<div class="section-kicker">CANCER TYPE PROFILE</div><div class="section-title">암종별 발생 구조</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">암종별 순위는 개별 암종 기준이며, 전체 합계 행은 중복 집계를 막기 위해 제외합니다.</div>', unsafe_allow_html=True)

    cancer_sex = selected_sex
    current_cancer = cancer_year[
        cancer_year["발생연도"].eq(latest_year)
        & cancer_year["성별"].eq(cancer_sex)
        & ~cancer_year["암종"].astype(str).str.contains("모든암|전체", regex=True)
    ].copy()
    if current_cancer.empty:
        current_cancer = cancer_2023[
            cancer_2023["성별"].eq(cancer_sex)
            & ~cancer_2023["암종"].astype(str).str.contains("모든암|전체", regex=True)
        ].copy()
        st.caption("선택한 연도별 암종 자료가 없어 2023년 암종 자료를 표시합니다.")

    if "발생자수" in current_cancer.columns and not current_cancer.empty:
        top_cancers = current_cancer.sort_values("발생자수", ascending=False).head(12)
        c1, c2 = st.columns([1.15, 1])
        with c1:
            rank_fig = px.bar(
                top_cancers.sort_values("발생자수"), x="발생자수", y="암종", orientation="h",
                labels={"암종": "암종", "발생자수": "발생자수"},
                color="발생자수", color_continuous_scale=["#BFD2FF", BLUE],
                text_auto=",",
            )
            rank_fig.update_layout(coloraxis_showscale=False)
            st.plotly_chart(chart_layout(rank_fig, 440), use_container_width=True)
        with c2:
            top_share = top_cancers.head(6)
            pie_fig = px.pie(
                top_share, names="암종", values="발생자수", hole=.58,
                color_discrete_sequence=[BLUE, CYAN, ORANGE, "#8CA7D8", "#9DB9AE", "#B7C5D9"],
            )
            pie_fig.update_traces(textposition="outside", textinfo="percent+label")
            st.plotly_chart(chart_layout(pie_fig, 440), use_container_width=True)

        if "조발생률" in top_cancers.columns:
            cancer_table = top_cancers[["암종", "발생자수", "조발생률"]].copy()
            cancer_table["조발생률"] = cancer_table["조발생률"].map(lambda x: f"{x:,.1f}" if pd.notna(x) else "-")
            st.dataframe(cancer_table.rename(columns={"발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"}), hide_index=True, use_container_width=True)

    st.markdown("---")
    st.markdown("**암종별 장기 추이**")
    cancer_choices = sorted(cancer_year.loc[cancer_year["성별"].eq(cancer_sex), "암종"].dropna().astype(str).unique())
    cancer_choices = [c for c in cancer_choices if not any(term in c for term in ["모든암", "전체"])]
    if cancer_choices:
        default_index = cancer_choices.index("갑상선") if "갑상선" in cancer_choices else 0
        selected_cancer = st.selectbox("추이를 확인할 암종", cancer_choices, index=default_index)
        cancer_trend = cancer_year[
            cancer_year["성별"].eq(cancer_sex)
            & cancer_year["암종"].astype(str).eq(selected_cancer)
            & cancer_year["발생연도"].between(year_range[0], year_range[1])
        ].copy()
        t1, t2 = st.columns(2)
        with t1:
            ct_count = px.line(cancer_trend, x="발생연도", y="발생자수", markers=True,
                               labels={"발생연도": "발생연도", "발생자수": "발생자수"})
            ct_count.update_traces(line=dict(color=BLUE, width=3))
            st.plotly_chart(chart_layout(ct_count, 320), use_container_width=True)
        with t2:
            ct_rate = px.line(cancer_trend, x="발생연도", y="조발생률", markers=True,
                              labels={"발생연도": "발생연도", "조발생률": "조발생률 (명/10만 명)"})
            ct_rate.update_traces(line=dict(color=CYAN, width=3))
            st.plotly_chart(chart_layout(ct_rate, 320), use_container_width=True)

    st.markdown("---")
    st.markdown("**1999~2023년 누적 암종 순위**")
    cumulative = cancer_cumulative[
        cancer_cumulative["성별"].eq(cancer_sex)
        & ~cancer_cumulative["암종"].astype(str).str.contains("모든암|전체", regex=True)
    ].copy()
    if not cumulative.empty:
        value_col = "누적발생자수" if "누적발생자수" in cumulative.columns else "발생자수"
        cumulative_top = cumulative.sort_values(value_col, ascending=False).head(10)
        cum_fig = px.bar(
            cumulative_top.sort_values(value_col), x=value_col, y="암종", orientation="h",
            labels={value_col: "누적 발생자수", "암종": "암종"},
            color=value_col, color_continuous_scale=["#C9D8F5", NAVY],
        )
        cum_fig.update_layout(coloraxis_showscale=False)
        st.plotly_chart(chart_layout(cum_fig, 390), use_container_width=True)

with tab_data:
    st.markdown('<div class="section-kicker">DATA EXPLORER</div><div class="section-title">통계 데이터 탐색 및 다운로드</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-sub">선택한 분석 조건에 해당하는 연도·연령대 통계를 표로 확인하고 CSV로 내려받을 수 있습니다.</div>', unsafe_allow_html=True)

    table = metric_rows.sort_values(["발생연도", "연령군"]).copy()
    table["조발생률"] = table["조발생률"].round(1)
    st.dataframe(
        table.rename(columns={
            "발생연도": "발생연도", "성별": "성별", "연령군": "연령대",
            "발생자수": "발생자수(명)", "조발생률": "조발생률(명/10만 명)"
        }),
        hide_index=True, use_container_width=True,
    )
    csv_bytes = table.to_csv(index=False).encode("utf-8-sig")
    st.download_button(
        "선택 데이터 CSV 다운로드",
        data=csv_bytes,
        file_name=f"youth_cancer_{year_range[0]}_{year_range[1]}.csv",
        mime="text/csv",
        type="primary",
    )
    st.markdown("---")
    with st.expander("지표 정의 및 분석 유의사항"):
        st.markdown(
            """
            - 분석 대상은 대한민국 15~39세이며, 5세 단위 다섯 연령군을 사용합니다.
            - 발생자수는 해당 연도에 새롭게 암 진단을 받은 신규 발생자 수입니다.
            - 조발생률은 인구 10만 명당 신규 암 발생자 수입니다.
            - 연령대가 여러 개인 경우 통합 조발생률은 각 연령대의 발생자수와 조발생률로 인구 분모를 복원해 가중 계산한 근사치입니다. 원자료 조발생률이 소수 첫째 자리로 반올림되어 있어 오차가 있을 수 있습니다.
            - 암종별 순위에서는 '모든암' 합계 행을 제외해 개별 암종 간 중복 집계를 방지합니다.
            - 발생자수 변화는 인구 규모 변화의 영향을 받으므로 발생률과 함께 해석해야 합니다.
            - 본 대시보드는 인구집단 통계 분석용이며 개인의 질병 위험이나 암 발생 원인을 진단하지 않습니다.
            """
        )

st.markdown("---")
st.markdown(
    '<div class="source-note">DATA SOURCE · 국립암센터 중앙암등록본부 국가암등록통계 | 분석 기간 1999–2023 | 대상 연령 15–39세</div>',
    unsafe_allow_html=True,
)
