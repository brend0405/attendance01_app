import streamlit as st
import pandas as pd
import datetime

# 앱 설정
st.set_page_config(page_title="근태 관리 시스템", layout="wide")
st.title("🏢 사업장 통합 근태 관리 (테스트 버전)")

# 사이드바 설정
st.sidebar.header("📍 관리자 설정")
branch = st.sidebar.selectbox("사업장 선택", ["서울", "경기", "대전", "부산"])

# 메뉴 선택
menu = st.sidebar.radio("메뉴", ["근태 입력", "실시간 대시보드"])

# 가상의 데이터 저장소 (실제 운영시 구글 시트 연동 필요)
if 'data' not in st.session_state:
    st.session_state.data = pd.DataFrame(columns=["사업장", "이름", "날짜", "구분", "시간/일수", "비고"])

if menu == "근태 입력":
    st.subheader(f"📝 {branch} 사업장 입력")
    with st.form("input_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("직원 성명")
            date = st.date_input("날짜", datetime.date.today())
        with col2:
            type_ = st.selectbox("구분", ["연장근로", "연차사용", "반차사용"])
            amount = st.number_input("수량 (시간 또는 일수)", min_value=0.5, step=0.5)
        
        note = st.text_input("사유/비고")
        submit = st.form_submit_button("저장하기")
        
        if submit:
            new_data = {"사업장": branch, "이름": name, "날짜": date, "구분": type_, "시간/일수": amount, "비고": note}
            st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_data])], ignore_index=True)
            st.success("데이터가 임시 저장되었습니다!")

elif menu == "실시간 대시보드":
    st.subheader("📊 전체 통계")
    if st.session_state.data.empty:
        st.info("아직 입력된 데이터가 없습니다.")
    else:
        st.write("### 현재 입력 현황")
        st.dataframe(st.session_state.data, use_container_width=True)
        
        # 간단한 합계 계산
        total_ot = st.session_state.data[st.session_state.data['구분'] == '연장근로']['시간/일수'].sum()
        st.metric("이번 달 총 연장근로 합계", f"{total_ot} 시간")