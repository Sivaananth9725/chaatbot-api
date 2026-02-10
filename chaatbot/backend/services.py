from groq import Groq
import os

GROQ_API_KEY = os.getenv("GROQ_API_KEY")  # or paste key
client = Groq(api_key=GROQ_API_KEY)

MODEL = "llama-3.3-70b-versatile"

def generate_ai_response(prompt: str, document: str = "") -> str:
    full_prompt = prompt
    if document:
        full_prompt += f"\n\nDocument:\n{document}"

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": full_prompt}
        ]
    )

    return response.choices[0].message.content
