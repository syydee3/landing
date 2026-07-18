import google.generativeai as geani
from app.core.config import settings
from app.core.logger import logger

geani.configure(api_key=settings.AI_API_KEY)

model = geani.GenerativeModel('gemini-3.5-flash')

def analyze_sentiment(comment_text: str) -> str:
    """
    
    """

    promt = (
        "Ты анализатор тональности. Прочитай следующий комментарий и ответь "
        "только одним словом (Positive, Negative или Neutral):\n\n"
        f"Комментарий: {comment_text}"
    )

    try:
        response = model.generate_content(promt)
        return response.text.strip()
    except Exception as e:
        logger.error(f"Gemini API Error: {str(e)}")
        return "AI analysis unavailable"
