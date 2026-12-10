import os
import numpy as np
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def cosine_similarity(vec1, vec2):
    """Compute the cosine similarity between two vectors."""
    dot_product = np.dot(vec1, vec2)
    norm_vec1 = np.linalg.norm(vec1)
    norm_vec2 = np.linalg.norm(vec2)
    return dot_product / (norm_vec1 * norm_vec2)

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key="API_KEY"
)

def get_embedding(text):
    response=client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding
    

text1=get_embedding("my name is Arjun Kumar")
text2=get_embedding("you can call me Arjun Kumar")
text3=get_embedding("i love to code in python")

print(cosine_similarity(text1,text2))
print(cosine_similarity(text1,text3))
print(cosine_similarity(text2,text3))