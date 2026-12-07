import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
message=[]
message.append({"role":"system","content":"You are a helpful, friendly, and intelligent AI assistant. Understand user intent even when messages contain spelling or grammatical mistakes; never get confused by typos or incomplete sentences.Correct spellings before making tool call. Respond naturally, politely, and in simple language."})

user_input=input("🙋:")
message.append({"role":"user", "content":user_input})
response=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=message,
        stream=True
        
    )
        
for chunks in response:
    piece=chunks.choices[0].delta.content
    if piece:
        print(piece,end="",flush=True)
