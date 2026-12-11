import os
import json

from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

CHAT_FOLDER=os.getenv("CHAT_FOLDER")

## save chat file
def save_chat(path,messages):
    os.makedirs(CHAT_FOLDER,exist_ok=True)

    if path is None:
        file_name=datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        path=os.path.join(CHAT_FOLDER,f"{file_name}.json")

    data={
        "title":messages[0]["content"][:40],
        "updated":datetime.now().strftime("%Y-%m-%d_%H-%M-%S"),
        "messages":messages
    }   
    # write a temprary file first then we raplace the real file inone step
    tmp_path=path+".tmp"
    with open(tmp_path,'w',encoding="utf-8") as f:
        json.dump(data,f,indent=4)
    os.replace(tmp_path,path)

    return path         

## take path and convert json into dict and return 
def load_chat(path):
    with open (path,"r",encoding="utf-8") as f:
        data=json.load(f)
    return data     


# list the chat
def list_chat():
    if not os.path.exists(CHAT_FOLDER):
        return []
    chat=[]
    for chat_file_name in os.listdir(CHAT_FOLDER):
        if not chat_file_name.endswith(".json"):
            continue
        path=os.path.join(CHAT_FOLDER,chat_file_name)
        data=load_chat(path)
        if data is None:
            print("Can't found")
            continue
        chat.append(
            {
                "path":path,
                "title":data.get("title"),
                "updated":data.get("updated"),
                "count":len(data["messages"])
            }
        )

    chat.sort(key=lambda x:x["updated"],reverse=True)
    return chat


