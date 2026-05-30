import json
from pathlib import Path
import google.generativeai as genai

# =====================================
# GEMINI CONFIG
# =====================================

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

genai.configure(
    api_key=GEMINI_API_KEY
)

model = genai.GenerativeModel(
    "gemini-2.0-flash"
)

# =====================================
# PATH
# =====================================

BASE_DIR = Path(__file__).resolve().parent.parent

INSIGHT_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "environmental_insight.json"
)

OUTPUT_FILE = (
    BASE_DIR /
    "data" /
    "processed" /
    "gemini_insight.txt"
)

# =====================================
# LOAD JSON
# =====================================

with open(
    INSIGHT_FILE,
    "r",
    encoding="utf-8"
) as f:

    insight = json.load(f)

# =====================================
# GEMINI CHAT FUNCTION
# =====================================

def ask_gemini(question):

    prompt = f"""
    Kamu adalah AI Environmental Assistant modern.

    Fokus:
    - lingkungan
    - emisi
    - sustainability
    - kualitas udara
    - polusi
    - perubahan iklim
    - AI environmental intelligence

    RULE OUTPUT:

    1. Jawaban harus rapi.
    2. Gunakan paragraf pendek.
    3. Gunakan bullet point jika perlu.
    4. Gunakan enter agar nyaman dibaca.
    5. Jangan gunakan markdown seperti:
       **
       ##
       ---
    6. Gunakan bahasa profesional modern.
    7. Maksimal 250 kata.
    8. Fokus pada solusi dan insight.

    Pertanyaan user:
    {question}
    """

    try:

        response = model.generate_content(
            prompt
        )

        clean_text = (
            response.text
            .replace("**", "")
            .replace("##", "")
            .replace("*", "•")
        )

        return clean_text

    except Exception as e:

        return f"""
AI sedang sibuk atau limit API Gemini tercapai.

Silakan tunggu beberapa detik lalu coba lagi.

Detail:
{str(e)}
"""