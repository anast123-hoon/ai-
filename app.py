import streamlit as st
from google import genai

st.title("AI 대화형 웹앱")

# 1. 비밀번호 확인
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
    st.stop()

# 2. Gemini API 연결
client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 3. 사용자 입력 및 자동 모델 전환 응답 생성
if prompt := st.chat_input("메시지를 입력하세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 순서대로 시도 (앞 모델이 서버 오류면 다음 모델로 자동 전환)
    models_to_try = ["gemini-3.5-flash-lite", "gemini-3.6-flash", "gemini-3.8-flash"]
    reply_text = None

    with st.chat_message("assistant"):
        with st.spinner("답변을 생성 중입니다..."):
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=prompt
                    )
                    reply_text = response.text
                    break
                except Exception:
                    continue

        if reply_text:
            st.markdown(reply_text)
        else:
            reply_text = "현재 AI 서버가 혼잡합니다. 잠시 후 다시 시도해 주세요."
            st.warning(reply_text)

    st.session_state.messages.append({"role": "assistant", "content": reply_text})
