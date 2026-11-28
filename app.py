import streamlit as st

st.title("AI 대화형 웹앱")

# 1. 비밀번호 확인 기능 (과제 필수 조건)
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    password = st.text_input("비밀번호를 입력하세요:", type="password")
    if st.button("접속"):
        if password == "pnumis":
            st.session_state.authenticated = True
            st.rerun()
        else:
            st.error("비밀번호가 틀렸습니다.")
    st.stop()  # 비밀번호 통과 전에는 아래 코드가 실행되지 않음

# 2. 대화 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

# 이전 대화 내용 화면에 출력
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. 사용자 입력 및 응답 처리
if prompt := st.chat_input("메시지를 입력하세요..."):
    # 사용자 메시지 저장 및 출력
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # AI 응답 생성 (여기에 OpenAI/Gemini API 호출 코드를 넣으면 됩니다)
    response = f"입력하신 내용: {prompt}"
    
    st.session_state.messages.append({"role": "assistant", "content": response})
    with st.chat_message("assistant"):
        st.markdown(response)
