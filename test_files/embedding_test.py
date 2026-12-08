import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key="API_KEY"
)

response=client.embeddings.create(
    model="nomic-embed-text",
    input="Arjun"
)

print(response.data[0].embedding)