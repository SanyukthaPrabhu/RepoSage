from groq import Groq

from backend.config.settings import GROQ_API_KEY


class GroqClient:

    """
    Wrapper around Groq API.
    """

    def __init__(self):

        self.client = Groq(
            api_key=GROQ_API_KEY
        )

    def generate(
        self,
        prompt,
        model="llama-3.3-70b-versatile"
    ):

        completion = self.client.chat.completions.create(

            model=model,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.2,

            max_tokens=1024
        )

        return completion.choices[0].message.content

    def chat_completion(
        self,
        messages,
        tools=None,
        tool_choice="auto",
        model="llama-3.1-8b-instant"
    ):
        params = {
            "model": model,
            "messages": messages,
            "temperature": 0.2,
            "max_tokens": 1024
        }
        if tools:
            params["tools"] = tools
            params["tool_choice"] = tool_choice

        return self.client.chat.completions.create(**params)