from google import genai
from google.genai import types

from config import (
    GEMINI_API_KEY,
    MODEL_NAME,
    TEMPERATURE,
    MAX_OUTPUT_TOKENS,
)

class GeminiClient:
    """Client condiviso per effettuare richieste alle API Gemini."""

    def __init__(self):
        if not GEMINI_API_KEY:
            raise ValueError("GEMINI_API_KEY non configurata.")

        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model = MODEL_NAME

    def generate(self, prompt: str) -> str:
        """Invia un prompt a Gemini e restituisce il testo generato."""

        response = self.client.models.generate_content(
            model=self.model,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=TEMPERATURE,
                max_output_tokens=MAX_OUTPUT_TOKENS,
            ),
        )

        if response.text is None:
            raise RuntimeError("Gemini non ha restituito una risposta testuale.")

        return response.text
