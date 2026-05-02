# llm_client.py
import requests
import json
import config

class LLMClient:
    def __init__(self):
        self.url = config.OLLAMA_URL
        self.model = config.OLLAMA_MODEL

    def generate(self, prompt):
        """Send prompt to local Ollama model"""
        try:
            response = requests.post(self.url, json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }, timeout=60)

            data = response.json()
            return data.get("response", "").strip()

        except Exception as e:
            print(f"❌ LLM error: {e}")
            return None