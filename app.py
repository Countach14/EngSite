import os
import json
import docx
import base64
import streamlit as st
from openai import OpenAI
from pypdf import PdfReader
from dotenv import load_dotenv

st.set_page_config(page_title="Learn Language Helper", page_icon="icon_eng.png", layout="wide")


load_dotenv()
client = OpenAI(
    api_key=os.getenv("API_KEY"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
)

def analyze_text(text: str):
    system_prompt = """
    Ты опытный преподаватель - лингвист. 
    Проанализируй текст пользователя:
    1) Определи язык (ответ дай на русском)
    2) Определи уровень по шкале CEFR (A1-C2) и объясни почему; 
    3) Выпиши 10-20 слов/фраз из текста для заучивания, давая пользователю слова и фразы, которые позволят расширить словарный запас по теме текста
    Верни ответ строго в формате JSON со следующими ключами:
{
  "language": "Язык текста"
  "cefr_level": "Уровень от A1 до C2",
  "explanation": "Одно предложение - о чем текст, 2-3 предложения почему такой уровень",
  "vocabulary": [
    {
      "word": "слово или фраза",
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
        temperature = 0.3
    )
    return json.loads(response.choices[0].message.content)


st.title('LangTim - анализ иностранных текстов')
st.caption("Загрузите текст на любом языке, чтобы узнать его уровень (A1-C2) и получить список слов для заучивания.")
uploaded_file = st.file_uploader("Выберите текстовый файл", type=["txt", "pdf", "docx"])
text_area = st.text_area("Или вставьте текст сюда")

def taking_text(file) -> str:
    file_name = file.name.lower()
    if file_name.endswith('.txt'):
        text = file.read().decode('utf-8')
        return text
    elif file_name.endswith('.pdf'):
        reader = PdfReader(file)
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    elif file_name.endswith('.docx'):
        doc = docx.Document(file)
        paragraphs = [p.text for p in doc.paragraphs]
        return "\n".join(paragraphs)
    else:
        st.warning('Файл должен быть формата .txt, .docx или .pdf')
        return ""

if st.button("Проанализировать текст", type = 'primary'):
    text_to_analyze = ""
    if uploaded_file is not None:
        text_to_analyze = taking_text(uploaded_file)
    elif text_area.strip():
        text_to_analyze = text_area

    if text_to_analyze:
        with st.spinner("Анализ текста..."):
            data = analyze_text(text_to_analyze)

        st.divider()
        st.subheader(data["language"])
        col1, col2 = st.columns([1, 3])
        with col1:
            st.metric("Уровень", data["cefr_level"])
        with col2:
            st.info(data["explanation"])

        st.subheader("Словарь для изучения")
        st.dataframe(data["vocabulary"], use_container_width=True)
    else:
        st.warning("Сначала загрузите файл или вставьте текст")


#Настройки страницы
with open("theme.png", "rb") as f:
    encoded = base64.b64encode(f.read()).decode()

st.markdown(
    f"""
    <style>
    /* Скрытие верхней панели */
    [data-testid="stToolbar"] {{ visibility: hidden; display: none; }}
    #MainMenu {{ visibility: hidden; }}
    header {{ visibility: hidden; }}

    /* Фоновое изображение с лёгким белым затемнением (0.75) для читаемости текста */
    [data-testid="stAppViewContainer"] {{
        background-image: linear-gradient(rgba(255, 255, 255, 0.75), rgba(255, 255, 255, 0.75)),
                          url("data:image/png;base64,{encoded}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    /* Кнопка Upload: цвет #8B5A2B и скрытие английского текста */
    [data-testid="stFileUploader"] button {{
        background-color: #8B5A2B !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px;
        font-size: 0 !important;
        padding: 8px 16px !important;
    }}

    /* Эффект при наведении на кнопку */
    [data-testid="stFileUploader"] button:hover {{
        background-color: #704822 !important;
        color: #FFFFFF !important;
    }}

    /* Белый цвет иконки загрузки */
    [data-testid="stFileUploader"] button svg {{
        fill: #FFFFFF !important;
        width: 18px;
        height: 18px;
    }}

    /* Новый русский текст на кнопке */
    [data-testid="stFileUploader"] button::after {{
        content: "Загрузить файл";
        font-size: 15px !important;
        font-weight: 500;
        margin-left: 8px;
    }}
    
    
    /* Блок пояснения st.info */
    [data-testid="stAlert"] {{
        background-color: #FDFBF7 !important;
        color: #3E2723 !important;
        border: 1px solid #C8B6A6 !important;
        border-left: 5px solid #8B5A2B !important;
        border-radius: 8px;
    }}
    
    /* Цвет текста внутри блока st.info */
    [data-testid="stAlert"] p {{
        color: #3E2723 !important;
    }}
    
        /* Главная кнопка "Проанализировать текст" */
    button[kind="primary"] {{
        background-color: #8B5A2B !important;
        border-color: #8B5A2B !important;
        color: #FFFFFF !important;
    }}
    
    button[kind="primary"]:hover {{
        background-color: #704822 !important;
        border-color: #704822 !important;
    }}
    </style>

    """,

    unsafe_allow_html=True
)

