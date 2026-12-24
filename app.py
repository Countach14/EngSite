import os
import json
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def analyze_text(text: str):
    system_prompt = """
    Ты опытный преподаватель английского. 
    Проанализируй текст пользователя: 
    1) Определи уровень по шкале CEFR (A1-C2) и объясни почему; 
    2) Выпиши 10-20 полезных слов/фраз из текста
    Верни ответ строго в формате JSON со следующими ключами:
{
  "cefr_level": "уровень от A1 до C2",
  "explanation": "краткое объяснение уровня в 2-3 предложениях",
  "vocabulary": [
    {
      "word": "слово или фраза",
      "transcription": "транскрипция",
      "translation": "перевод",
      "example": "пример предложения из текста"
    }
  ]
}

    """
    response = client.chat.completions.create(
        model="gemini-3.5-flash-lite",
        messages = [{'role':'system', 'content':system_prompt}, {'role':'user', 'content':text}],
        response_format = {"type": "json_object"},
        temperature = 0.2
    )
    return json.loads(response.choices[0].message.content)



st.set_page_config(page_title="English Helper", page_icon="📚", layout="wide")
st.title('Анализ английских текстов')
st.caption("Загрузите текст на английском, чтобы узнать её уровень (CEFR) и получить список слов для заучивания.")
uploaded_file = st.file_uploader("Выберите текстовый файл", type=["txt"])
text_area = st.text_area("Или вставьте текст сюда")

if st.button("Проанализировать текст"):
    text_to_analyze = ""
    if uploaded_file is not None:
        text_to_analyze = uploaded_file.read().decode("utf-8")
    elif text_area.strip():
        text_to_analyze = text_area

    if text_to_analyze:
        with st.spinner("ИИ изучает текст..."):
            data = analyze_text(text_to_analyze)

        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("Уровень", data["cefr_level"])
        with col2:
            st.info(data["explanation"])

        st.subheader("Словарь для изучения")
        st.dataframe(data["vocabulary"], use_container_width=True)
    else:
        st.warning("Сначала загрузите файл или вставьте текст!")


