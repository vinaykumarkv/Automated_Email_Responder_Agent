# responder.py
from llm_client import LLMClient
import config

class EmailResponder:
    def __init__(self):
        self.llm = LLMClient()

    def generate_response(self, sender, sender_name, subject, body):
        name = sender_name if sender_name else sender.split("@")[0]

        prompt = f"""Write a short professional email reply.

ABSOLUTE RULES:
- Maximum 60 words
- ONLY use information explicitly stated in the email below
- Do NOT invent names, places, times, dates, venues or any details
- Do NOT assume anything about meetings, schedules or context
- If you cannot answer without inventing details, write ONLY:
  "Thank you for your email. I will get back to you shortly."
- Sign off as: {config.YOUR_NAME}
- No placeholder text like [Name] or [details]

Sender name: {name}
Subject: {subject}
Email: {body[:500]}

Reply (60 words max, no invented details):"""

        return self.llm.generate(prompt)