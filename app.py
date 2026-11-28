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

# 3. 사용자 입력 및 정확도 개선 응답 생성
if prompt := st.chat_input("메시지를 입력하세요..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 이전 대화 기록 전체를 API 형식으로 변환 (문맥 기억)
    history = [
        {
            "role": "user" if m["role"] == "user" else "model",
            "parts": [{"text": m["content"]}]
        }
        for m in st.session_state.messages
    ]

    # 구글 실시간 검색 연동 + 사실 기반 답변 지침
    config = types.GenerateContentConfig(
        system_instruction=(
            "너는 정확하고 친절한 AI 비서야. "
            "주소, 인물, 지역 정보, 최신 이슈 등 사실 확인이 필요한 질문은 "
            "반드시 Google 검색을 활용해 정확하게 답변하고, "
            "확실하지 않은 내용은 절대 지어내지 말고 모른다고 말해줘."
        ),
        tools=[types.Tool(google_search=types.GoogleSearch())]
    )

    # 최신 Gemini 4 Hydrogen 우선 시도 -> 혼잡 시 기존 Flash 모델로 자동 전환
    models_to_try = [
        "gemini-4-hydrogen",
        "gemini-3.8-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite"
    ]
    reply_text = None

    with st.chat_message("assistant"):
        with st.spinner("정확한 정보를 검색하여 답변을 생성 중입니다..."):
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
                except Exception:
                    continue

        if reply_text:
            st.markdown(reply_text)
        else:
            reply_text = "현재 AI 서버가 혼잡합니다. 잠시 후 다시 시도해 주세요."
            st.warning(reply_text)

    st.session_state.messages.append({"role": "assistant", "content": reply_text})
