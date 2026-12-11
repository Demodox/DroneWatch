
from groq import Groq, RateLimitError
import time

from config.settings import GROQ_API_KEY, GROQ_MODEL


SYSTEM_PROMPT = """You are DroneWatch's video analysis assistant.

Answer questions using only the supplied video analysis context.

Rules:
1. Do not invent detections, activities, events, or alerts.
2. Distinguish detected objects from confirmed identities.
3. Do not label people as intruders without verified evidence.
4. If the context does not contain the answer, clearly say so.
5. Use timestamps and track IDs when relevant.
6. Give concise, factual answers.
"""


class VideoQuestionAnswerer:

    def __init__(self):
        if not GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is missing from .env.")

        self.client = Groq(api_key=GROQ_API_KEY)
        self.model = GROQ_MODEL

    def answer(self, question: str, context: str) -> str:

        for attempt in range(3):
            try:
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {
                            "role": "user",
                            "content": (
                                f"VIDEO ANALYSIS CONTEXT:\n{context}\n\n"
                                f"QUESTION:\n{question}"
                            ),
                        },
                    ],
                    temperature=0.2,
                    max_completion_tokens=500,
                )

                return (
                    response.choices[0].message.content
                    or "I could not generate an answer."
                ).strip()

            except RateLimitError:
                if attempt == 2:
                    raise

                wait_time = 10 * (attempt + 1)
                time.sleep(wait_time)

        return "I could not generate an answer."
