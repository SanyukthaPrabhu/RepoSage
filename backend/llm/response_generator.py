from backend.llm.groq_client import GroqClient
from backend.llm.prompts import build_prompt


class ResponseGenerator:

    def __init__(self):

        self.llm = GroqClient()

    def generate(self, question, documents):

        prompt = build_prompt(question, documents)

        return self.llm.generate(prompt)