import os
import chromadb
from openai import OpenAI
from dotenv import load_dotenv 

load_dotenv()

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)



EMBED_MODEL = os.getenv("EMBED_MODEL")
from dotenv import load_dotenv 

KB_FOLDER=os.getenv("KNOWLEDGE_BASE_FOLDER")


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
    ids=[]
    texts=[]
    i=0
    for document in documents:
        for para in document["content"].split("\n\n"):
            para=para.strip()
            if para:
                ids.append(str(i))
                texts.append(para)
                i += 1       
    return texts,ids           

texts,ids =create_chunks(documents)

def get_embedding(text):
    response=client.embeddings.create(
        model=EMBED_MODEL,
        input=text
    )
    return response.data[0].embedding



embeddings=[]

for chunk in texts:
    embedding=get_embedding(chunk)
    embeddings.append(embedding)




chroma=chromadb.PersistentClient(path="./chromaDB")


# make a collection and name it IntraMind

IntraMind_Collection=chroma.get_or_create_collection(#get_or_create_collection-> create a local db or fetch if already present
    name="IntraMind",
    configuration={
        "hnsw": {
            "space": "cosine",
        }
    }

)

IntraMind_Collection.upsert( #upsert--> automatically update and add new data in existing in case of chage in rag
    ids=ids,
    documents=texts,
    embeddings=embeddings
)

query="what is the policy if maternity leave"
query_embedding=get_embedding(query)

result=IntraMind_Collection.query(
    query_embeddings=[query_embedding],
    n_results=2
)

print( result["documents"][0][0],"\n")
print(result["documents"][0][1])