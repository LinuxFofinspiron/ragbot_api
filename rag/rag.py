
import os
import requests

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_openrouter import ChatOpenRouter
from langchain_core.embeddings import Embeddings

# Load variables from .env into the system's environment variables
load_dotenv()


class OpenRouterEmbeddings(Embeddings):
    def __init__(self, model: str):
        self.model = model
        self.api_key = os.getenv("OPENROUTER_API_KEY")

    def embed_documents(self, texts):
        return [self._embed(t) for t in texts]

    def embed_query(self, text):
        return self._embed(text)

    def _embed(self, text):
        response = requests.post(
            "https://openrouter.ai/api/v1/embeddings",
            headers={
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": self.model,
                "input": text
            }
        )

        data = response.json()

        return data["data"][0]["embedding"]


model = ChatOpenRouter(
    model=os.getenv("OPENROUTER_MODEL"),
    temperature=0,
    api_key=os.getenv("OPENROUTER_API_KEY"),
    # openrouter_provider={"order": ["Anthropic"]},
)

# embeddings = OpenAIEmbeddings(
#     model=os.getenv("OPENROUTER_EMBEDDING_MODEL"),
#     api_key=os.getenv("OPENROUTER_API_KEY"),
#     base_url="https://openrouter.ai/api/v1",
# )
embeddings = OpenRouterEmbeddings(model=os.getenv("OPENROUTER_EMBEDDING_MODEL"))

if __name__ == "__main__":
    resp = model.invoke("Write a haiku about the ocean.")
    print(resp.content)
    resp = embeddings.embed_query("What is the capital of France?")
    print(resp)