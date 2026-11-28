import streamlit as st
from google import genai
from google.genai import types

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

# 3. 사용자 입력 및 대화 문맥 유지 응답 생성
if prompt := st.chat_input("메시지를 입력하세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 이전 대화 기록 전체를 전달 (앞뒤 문맥 기억)
    history = [
        {
            "role": "user" if m["role"] == "user" else "model",
            "parts": [{"text": m["content"]}]
        }
        for m in st.session_state.messages
    ]

    # 거짓 답변 방지 지침 (무료 등급 호환을 위해 Google 검색 도구 제외)
    config = types.GenerateContentConfig(
        system_instruction=(
            "너는 정확하고 친절한 AI 비서야. "
            "이전 대화의 문맥을 잘 기억해서 자연스럽게 답변해줘. "
            "확실하지 않거나 모르는 지역 정보, 고유명사, 최신 사실은 절대 지어내지 말고 "
            "'정확한 정보를 확인하기 어렵습니다'라고 솔직하게 말해줘."
        )
    )

    # 최신 Gemini 4 Hydrogen 우선 시도 -> 혼잡 시 기존 Flash 모델로 자동 전환
    models_to_try = [
        "gemini-4-hydrogen",
        "gemini-3.8-flash",
        "gemini-3.5-flash-lite"
    ]
    reply_text = None
    last_error = None

    with st.chat_message("assistant"):
        with st.spinner("답변을 생성 중입니다..."):
            for model_name in models_to_try:
                try:
                    response = client.models.generate_content(
                        model=model_name,
                        contents=history,
                        config=config
                    )
                    if response and response.text:
                        reply_text = response.text
                        break
                except Exception as e:
                    last_error = str(e)
                    continue

        if reply_text:
            st.markdown(reply_text)
        else:
            reply_text = "현재 AI 서버가 혼잡합니다. 잠시 후 다시 시도해 주세요."
            st.warning(reply_text)
            if last_error:
                st.caption(f"참고 오류: {last_error}")

    st.session_state.messages.append({"role": "assistant", "content": reply_text})
