import os
import json

from openai import OpenAI
from dotenv import load_dotenv
import numpy as np


load_dotenv()

client =OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBED_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER= os.getenv("KNOWLEDGE_BASE_FOLDER")
VECTOR_STORE_FILE=os.getenv("VECTOR_STORE_PATH")


def load_doc(folder=KB_FOLDER):

    documents=[]
    for file_name in(sorted(os.listdir(folder))):

        if not file_name.endswith(".txt"):
            continue
        path=os.path.join(folder,file_name)
        with open (path,"r",encoding="utf-8") as f:
            documents.append(
                {
                    "source":file_name,
                    "content":f.read(),
                }
            )

    return documents

documents=load_doc() 



def create_chunks(documents):
    chunks=[]
    for document in documents:
        chunks.extend(chunk_document(document)) #appending list into list

    return chunks        



# take one file and break into chunks. one para == one chunk
def chunk_document(document):
    doc_chunks=[]
    
    for para in document["content"].split("\n\n"):
        para.strip()
        if para:
            doc_chunks.append(
                {
                    "source":document["source"],
                    "chunk_id":len(doc_chunks),
                    "content":para
                }
           )

    return doc_chunks


def cosine_similarity(A, B):
    dot_prod = np.dot(A, B)
    norm_a = np.linalg.norm(A)
    norm_b = np.linalg.norm(B)
    return dot_prod / (norm_a * norm_b)

def get_embedding(text):
    response=client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )     

    return response.data[0].embedding  

def add_embeddings(chunks):
    for chunk in chunks:
        vector=get_embedding(chunk["content"])
        chunk["vector"]=vector

    return chunks

def search(query, chunks,top_match=3):
    query_vector=get_embedding(query)

    result=[]
    for chunk in chunks:
        score=cosine_similarity(query_vector,chunk["vector"])
        result.append(
            {
                "source":chunk["source"],
                "chunk_id":chunk["chunk_id"],
                "content":chunk["content"],
                "score":score

            }
        )

        result=sorted(result, key=lambda x: x["score"], reverse=True)

    return result[:top_match ]


def test(query,chunks,k):

    result=search(query,chunks,k)
    print(f"top {k} result or match:") 
    for r in result:
        print(f"source={r["source"]}, chunk_id={r["chunk_id"]}, score={r["score"]}")
        print (f"content={r["content"]}")

def save_vector_data(chunks):
    with open (VECTOR_STORE_FILE,"w",encoding="utf-8") as f:
        json.dump(chunks,f,ensure_ascii=False,indent=4)

def load_vector_data():
    with open(VECTOR_STORE_FILE,"r",encoding="utf-8") as f:
        return json.load(f)        
    
if os.path.exists(VECTOR_STORE_FILE):
    chunks=load_vector_data()
    print(f"{len(chunks)} chunks loaded form the database(existed file)")

else:    
    chunks=create_chunks(documents)
    chunks=add_embeddings(chunks)
    save_vector_data(chunks)
    print(f"{len(chunks)} chunks saves in {VECTOR_STORE_FILE} successfully")

print(f"we have embaded {len(chunks)} chunks")

query=input("your query:")

test(query,chunks,3)


