import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
import datetime

# 앱 설정
st.set_page_config(page_title="통합 근태 관리 시스템", layout="wide")
st.title("🚀 근태 관리 및 행정 페이지")

# 구글 시트 연결 (팀장님 시트 주소를 여기에 입력하세요)
url = "https://docs.google.com/spreadsheets/d/여러분의_시트_아이디/edit#gid=0"
conn = st.connection("gsheets", type=GSheetsConnection)

# 데이터 불러오기
# 1. 근태 기록 (기존)
df = conn.read(spreadsheet=url, worksheet="Sheet1") # 시트 이름이 다르면 수정하세요
df = df.dropna(how="all")

# 2. 사업장 리스트 (신규 - Settings 탭)
try:
    settings_df = conn.read(spreadsheet=url, worksheet="Settings")
    branch_list = settings_df["사업장명"].tolist()
except:
    branch_list = ["서울", "경기", "대전", "부산"] # Settings 시트가 없을 때의 기본값

# 사이드바 메뉴 구성
st.sidebar.header("🛠️ 관리 메뉴")
menu = st.sidebar.radio("이동할 페이지", ["근태 입력", "통계 및 조회", "관리자 설정"])

# --- 페이지 1: 근태 입력 ---
if menu == "근태 입력":
    st.subheader("📝 일일 근태 입력")
    selected_branch = st.selectbox("사업장 선택", branch_list)
    
    with st.form("input_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("직원 성명")
            date = st.date_input("날짜", datetime.date.today())
        with col2:
            type_ = st.selectbox("구분", ["연장근로", "연차사용", "반차사용"])
            amount = st.number_input("수량(시간/일)", min_value=0.5, step=0.5)
        
        note = st.text_input("비고")
        submit = st.form_submit_button("저장하기")
        
        if submit:
            new_row = pd.DataFrame([{"사업장": selected_branch, "이름": name, "날짜": str(date), "구분": type_, "시간_일수": amount, "비고": note}])
            updated_df = pd.concat([df, new_row], ignore_index=True)
            conn.update(spreadsheet=url, worksheet="Sheet1", data=updated_df)
            st.success("저장 완료!")

# --- 페이지 2: 통계 및 조회 (기간 필터 추가) ---
elif menu == "통계 및 조회":
    st.subheader("📊 기간별 근태 현황")
    
    # 기간 필터
    col1, col2 = st.columns(2)
    with col1:
        date_range = st.date_input("조회 기간 선택", [datetime.date.today() - datetime.timedelta(days=30), datetime.date.today()])
    
    if len(date_range) == 2:
        start_date, end_date = date_range
        # 날짜 데이터 형식 맞추기
        df['날짜'] = pd.to_datetime(df['날짜']).dt.date
        filtered_df = df[(df['날짜'] >= start_date) & (df['날짜'] <= end_date)]
        
        st.write(f"📅 **{start_date} ~ {end_date}** 조회 결과")
        st.dataframe(filtered_df, use_container_width=True)
        
        # 합계 지표
        ot_sum = filtered_df[filtered_df['구분'] == '연장근로']['시간_일수'].sum()
        st.metric("기간 내 총 연장근로", f"{ot_sum} 시간")

# --- 페이지 3: 관리자 설정 (사업장 관리) ---
elif menu == "관리자 설정":
    st.subheader("⚙️ 사업장 관리")
    st.info("여기서 사업장명을 수정하거나 추가하면 앱 전체에 반영됩니다.")
    
    # 현재 리스트 보여주기
    edited_branches = st.data_editor(settings_df, num_rows="dynamic")
    
    if st.button("설정 저장"):
        conn.update(spreadsheet=url, worksheet="Settings", data=edited_branches)
        st.success("사업장 리스트가 업데이트되었습니다!")
