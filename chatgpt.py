from httpx import Client
from openai import OpenAI
from dotenv import load_dotenv
from os import environ


class ChatGPT:
    def __init__(self):
        load_dotenv()

        proxy_url = environ.get("OPENAI_PROXY")
        api_key = environ["OPENAI_API_KEY"]
        self.client = OpenAI(api_key=api_key) \
            if proxy_url is None or proxy_url == "" else \
            OpenAI(http_client=Client(proxy=proxy_url), api_key=api_key)

    def ask(self, chat: list) -> str:
        completion = self.client.chat.completions.create(
            timeout=15,
            model="gpt-3.5-turbo",
            messages=chat
            #messages=[
            #    {"role": "user", "content": promt}
            #],
        )

        return completion.choices[0].message.content
