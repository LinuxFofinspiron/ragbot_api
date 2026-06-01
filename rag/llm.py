import os
from dotenv import load_dotenv
from openrouter import OpenRouter

# Load variables from .env into the system's environment variables
load_dotenv()

# Create variable for openrouter llm that can be used in retrieval.py
model = OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY"))

def generate_response(messages=[
    {"role": "user", "content": "What is the meaning of life?"}
]):
    with OpenRouter(api_key=os.getenv("OPENROUTER_API_KEY")) as client:
        response = client.chat.send(
            model=os.getenv("OPENROUTER_MODEL"),  # e.g., "gpt-4o"
            messages=messages,
        )

        return response.choices[0].message.content


    

# print(generate_response())



