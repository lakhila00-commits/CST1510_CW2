"""Optional AI explanations grounded in computed statistics, never user data."""
import os


class RoadSafetyAssistant:
    """Call an OpenAI-compatible client only when a key has been configured."""

    def __init__(self, api_key=None, client=None, model="gpt-4o-mini"):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.client = client
        self.model = model

    def answer(self, question, statistics):
        if not self.api_key and self.client is None:
            return False, "AI chat is unavailable: add OPENAI_API_KEY to Streamlit secrets or the environment."
        try:
            if self.client is None:
                from openai import OpenAI
                self.client = OpenAI(api_key=self.api_key, timeout=20.0)
            prompt = (
                "You are a road-safety assistant. Answer only from the verified statistics below. "
                "If the answer cannot be supported, say so. Explain that counts do not measure risk without exposure data. "
                f"Verified statistics: {statistics}\nQuestion: {question}"
            )
            response = self.client.chat.completions.create(
                model=self.model, messages=[{"role": "user", "content": prompt}], temperature=0.2
            )
            return True, response.choices[0].message.content
        except Exception:
            return False, "The AI service could not be reached. Try again later; dashboard statistics remain available."
