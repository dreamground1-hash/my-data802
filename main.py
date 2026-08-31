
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
    return df

try:
    df = load_data()

    # 연도 추출
    df["연도"] = df["날짜"].dt.year

    # 연도별 평균기온 계산
    yearly_temp = (
        df.groupby("연도")["평균기온"]
        .mean()
        .reset_index()
    )

    # 100년 범위 설정
    start_year = yearly_temp["연도"].min()
    end_year = start_year + 99

    yearly_temp = yearly_temp[
        (yearly_temp["연도"] >= start_year) &
        (yearly_temp["연도"] <= end_year)
    ]

    # 그래프
    st.subheader("📈 연도별 평균기온")

    st.line_chart(
        yearly_temp.set_index("연도")["평균기온"],
        y_label="평균기온 (℃)",
        x_label="연도"
    )

    # 간단한 설명
    st.info(
        f"{yearly_temp['연도'].min()}년부터 "
        f"{yearly_temp['연도'].max()}년까지의 연평균 기온 변화를 나타낸 그래프입니다."
    )

    # 데이터 확인
    with st.expander("연도별 평균기온 데이터 보기"):
        display_df = yearly_temp.copy()
        display_df["평균기온"] = display_df["평균기온"].round(2)
        st.dataframe(display_df, use_container_width=True)

except Exception as e:
    st.error("데이터를 불러오는 중 문제가 발생했습니다.")
    st.write(f"오류 내용: {e}")

