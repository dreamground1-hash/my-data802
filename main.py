
import streamlit as st
import pandas as pd

# 페이지 설정
st.set_page_config(
    page_title="서울 연평균 기온 변화",
    page_icon="🌡️",
    layout="wide"
)

# 제목
st.title("🌡️ 서울의 연평균 기온 변화")
st.write("서울의 기온 데이터를 이용하여 연도별 평균기온의 변화를 살펴봅니다.")

# 데이터 주소
DATA_URL = "https://raw.githubusercontent.com/greatsong/modudata/main/data/seoul.csv"


# 데이터 불러오기
@st.cache_data
def load_data():
    df = pd.read_csv(DATA_URL)

    df["날짜"] = pd.to_datetime(df["날짜"])
    df["평균기온"] = pd.to_numeric(df["평균기온"], errors="coerce")
    df["최저기온"] = pd.to_numeric(df["최저기온"], errors="coerce")
    df["최고기온"] = pd.to_numeric(df["최고기온"], errors="coerce")

    return df


try:
    df = load_data()

    # ==================================================
    # 1. 원본 데이터 요약통계
    # ==================================================
    st.subheader("📊 원본 데이터 요약통계")

    st.write(
        "원본 데이터에 포함된 기온 자료의 개수, 평균, 최솟값, "
        "최댓값 등을 나타낸 통계입니다."
    )

    # 기온 데이터 요약통계
    summary = df[["평균기온", "최저기온", "최고기온"]].describe().T

    summary = summary.rename(
        columns={
            "count": "개수",
            "mean": "평균",
            "std": "표준편차",
            "min": "최소",
            "25%": "1사분위수",
            "50%": "중앙값",
            "75%": "3사분위수",
            "max": "최대"
        }
    )

    # 소수점 둘째 자리까지 표시
    summary = summary.round(2)

    # 행과 열 바꾸기
    summary = summary.T

    st.dataframe(
        summary,
        use_container_width=True
    )

    # ==================================================
    # 2. 데이터 기본 정보
    # ==================================================
    st.subheader("📋 원본 데이터 기본 정보")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("전체 데이터 개수", f"{len(df):,}개")

    with col2:
        st.metric(
            "관측 시작일",
            df["날짜"].min().strftime("%Y-%m-%d")
        )

    with col3:
        st.metric(
            "관측 종료일",
            df["날짜"].max().strftime("%Y-%m-%d")
        )

    # ==================================================
    # 3. 연평균 기온 계산
    # ==================================================
    df["연도"] = df["날짜"].dt.year

    yearly_temp = (
        df.groupby("연도")["평균기온"]
        .mean()
        .reset_index()
    )

    # 100년 범위
    start_year = yearly_temp["연도"].min()
    end_year = start_year + 99

    yearly_temp = yearly_temp[
        (yearly_temp["연도"] >= start_year) &
        (yearly_temp["연도"] <= end_year)
    ]

    # ==================================================
    # 4. 연평균 기온 변화 그래프
    # ==================================================
    st.subheader("📈 연도별 평균기온 변화")

    st.line_chart(
        yearly_temp.set_index("연도")["평균기온"],
        y_label="평균기온 (℃)",
        x_label="연도"
    )

    st.info(
        f"{yearly_temp['연도'].min()}년부터 "
        f"{yearly_temp['연도'].max()}년까지의 "
        f"연평균 기온 변화를 나타낸 그래프입니다."
    )

    # ==================================================
    # 5. 연도별 데이터 확인
    # ==================================================
    with st.expander("📄 연도별 평균기온 데이터 보기"):
        display_df = yearly_temp.copy()
        display_df["평균기온"] = display_df["평균기온"].round(2)

        st.dataframe(
            display_df,
            use_container_width=True
        )

    # ==================================================
    # 6. 원본 데이터 확인
    # ==================================================
    with st.expander("📄 원본 데이터 보기"):
        st.dataframe(
            df.drop(columns=["연도"]),
            use_container_width=True
        )

except Exception as e:
    st.error("데이터를 불러오는 중 문제가 발생했습니다.")
    st.write(f"오류 내용: {e}")

