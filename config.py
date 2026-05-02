# config.py
import os
from dotenv import load_dotenv

load_dotenv()

EMAIL = os.getenv("EMAIL")
CLIENT_ID = os.getenv("CLIENT_ID")
CLIENT_SECRET = os.getenv("CLIENT_SECRET")
TENANT_ID = os.getenv("TENANT_ID", "consumers")
IMAP_SERVER = os.getenv("IMAP_SERVER")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", 60))
YOUR_NAME = os.getenv("YOUR_NAME", "")

# Ollama settings
OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "phi3:mini"

# Complexity threshold
COMPLEXITY_THRESHOLD = "simple"