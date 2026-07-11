from backend.llm.groq_client import GroqClient

groq = GroqClient()

response = groq.generate(

"""
Explain what a Python function is in two sentences.
"""

)

print(response)