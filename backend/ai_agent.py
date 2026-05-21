import os
import json

from groq import Groq
from dotenv import load_dotenv
from langdetect import detect

from tools import book_tool, cancel_tool

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def ask_ai(user_message):

    prompt = f"""
    You are a healthcare appointment AI assistant.

    Analyze the user message.

    Extract:
    - intent
    - patient_name
    - doctor_name
    - date
    - time

    Return ONLY JSON.

    Example:

    {{
      "intent": "book",
      "patient_name": "Rohith",
      "doctor_name": "Dr Sharma",
      "date": "2026-05-30",
      "time": "5 PM"
    }}

    User message:
    {user_message}
    """

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    ai_text = response.choices[0].message.content

    try:

        data = json.loads(ai_text)

        intent = data.get("intent", "").lower()

        # BOOK TOOL
        if intent == "book":

            return book_tool(
                patient_name=data.get("patient_name", "Unknown"),
                doctor_name=data.get("doctor_name", "Unknown"),
                date=data.get("date", "Unknown"),
                time=data.get("time", "Unknown")
            )

        # CANCEL TOOL
        elif intent == "cancel":

            return cancel_tool(
                patient_name=data.get("patient_name", "Unknown")
            )

        else:
            return ai_text

    except Exception as e:

        return f"AI parsing error: {str(e)}"