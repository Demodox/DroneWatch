
import base64
from pathlib import Path
import time

from groq import Groq, RateLimitError
from config.settings import GROQ_API_KEY, GROQ_MODEL


SYSTEM_PROMPT = """You are a visual scene analyst for a drone security system.

Describe only what is visibly supported by the image.
Do not infer identity, authorization, intent, or criminal activity.
Do not label unknown people as intruders.

Focus on:
1. Overall scene description.
2. Visible activities and movement.
3. Notable changes or potentially relevant activity.
4. Whether anything appears unusual, without making unsupported claims.

Keep the response concise and factual.
Return plain text, not JSON."""


class GroqVisionAnalyzer:

    def __init__(self, api_key: str | None = None, model: str | None = None):
        key = api_key or GROQ_API_KEY

        if not key:
            raise RuntimeError(
                "GROQ_API_KEY is missing. Add it to your .env file."
            )

        self.client = Groq(api_key=key)
        self.model = model or GROQ_MODEL

    @staticmethod
    def _image_data_url(image_path: str) -> str:
        suffix = Path(image_path).suffix.lower()
        mime = "image/png" if suffix == ".png" else "image/jpeg"

        encoded = base64.b64encode(
            Path(image_path).read_bytes()
        ).decode("utf-8")

        return f"data:{mime};base64,{encoded}"

    def analyze(
        self,
        image_path: str,
        timestamp_seconds: float,
    ) -> str:

        prompt = (
            f"Analyze this drone surveillance frame at "
            f"{timestamp_seconds:.1f} seconds. "
            "Describe the scene and notable visible activity."
        )

        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {
                                    "type": "image_url",
                                    "image_url": {
                                        "url": self._image_data_url(image_path)
                                    },
                                },
                            ],
                        },
                    ],
                    temperature=0.2,
                    max_completion_tokens=250,
                )

                return (
                    response.choices[0].message.content or
                    "No scene description available."
                ).strip()

            except RateLimitError:
                if attempt == 2:
                    raise

                wait_time = 10 * (attempt + 1)
                print(
                    f"Groq rate limit reached. Retrying in {wait_time}s..."
                )
                time.sleep(wait_time)

        return "No scene description available."
    

    def answer_question(self, question: str, context: str) -> str:
        """Answer questions using stored video analysis context."""

        system_prompt = """
        You are DroneWatch, a drone security analysis assistant.

        Answer questions using ONLY the supplied video analysis context.

        Rules:
        1. Do not invent events, objects, or alerts.
        2. Distinguish tracked IDs from actual unique individuals.
        3. Never identify someone as an intruder without verified evidence.
        4. If information is missing, clearly say so.
        5. Give concise, factual answers.
        """

        prompt = f"""
        VIDEO ANALYSIS CONTEXT:
        {context}

        USER QUESTION:
        {question}

        Answer based only on the context above.
        """

        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.2,
                    max_completion_tokens=500,
                )

                return (
                    response.choices[0].message.content
                    or "No answer was generated."
                ).strip()

            except RateLimitError:
                if attempt == 2:
                    raise

                wait_time = 10 * (attempt + 1)
                print(
                    f"Groq rate limit reached. Retrying in {wait_time}s..."
                )
                time.sleep(wait_time)

        return "Unable to generate an answer."

