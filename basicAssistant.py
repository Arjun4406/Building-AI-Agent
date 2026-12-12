import os

from types import SimpleNamespace
from dotenv import load_dotenv
from openai import OpenAI
from memory import load_chat, list_chat,save_chat


from tools import TOOL, run_tool
from utilities.utilities import log

load_dotenv() # if we name the .env file with another name then we have to give in the load_dotenv(.name)

max_steps=10
client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

SYSTEM={
    "role":"system",
    "content":(
        "**Instructions:**"
        "1. For company-related questions, use the RAG knowledge base to retrieve accurate information. Never invent company-specific facts."
        "2. If company-related information is unavailable in the knowledge base, clearly inform the user."
        "3. For general questions unrelated to the company, behave like a normal AI assistant and answer using your general knowledge."
        "4. Use available tools whenever required to perform tasks or retrieve real-time information."
        "5. Never claim a tool action succeeded without confirmation."
        "6. Keep responses friendly, professional, and concise."
        "7. Protect confidential company and employee information."
        "**Important:** Use RAG only when the user's question is related to the company. Do not unnecessarily invoke RAG for general questions."
    )
}

messages=[SYSTEM]

def stream_chat(history):
    stream=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=history,
        tools=TOOL,
        stream=True
    )

    full_response=""
    calls={}
    flag=False

    try:
        for chunk in stream:

            if not chunk.choices:
                continue

            delta=chunk.choices[0].delta
            # for chat stream
            if delta.content:
                if not flag:
                    print("🤖  :",end="",flush=True)
                    flag=True

                print(delta.content,end="",flush=True)
                
                full_response+=delta.content
                 
            # for tool stream
            for tc in (delta.tool_calls or []):

                obj = calls.setdefault(
                    tc.index,
                    SimpleNamespace(id=None, function=SimpleNamespace(name="", arguments="")),
                )

                if tc.id:
                    obj.id = tc.id

                if tc.function and tc.function.name:
                    obj.function.name += tc.function.name

                if tc.function and tc.function.arguments:
                    obj.function.arguments += tc.function.arguments   

    except KeyboardInterrupt:

        print("\n{stoped by you}")   
        calls={}

    if flag:
        print("\n")

    call_list=[]

    for key in sorted(calls):
        call_list.append(calls[key])

    return full_response,call_list 

def build_payload_of_tool_call(tool_calls):

    # Converts our collected tool calls into the dict format
    # that the API expects inside an assistant message.


    payload=[]
    for tool_call in tool_calls:

        tool_call_dict={

            "id":tool_call.id,
            "type":"function",
            "function":{
                "name":tool_call.function.name,
                "arguments":tool_call.function.arguments
            },
        }

        payload.append(tool_call_dict)

    return payload       
                            
# before starting the chat ask the user to resume previous chat
existing_chat=list_chat()
chat_path=None

if existing_chat:

    last_chat=existing_chat[0]

    answer=input(f"Do you want to continue the previous chat \"{last_chat["title"]}\"?(y/n):")

    answer=answer.strip().lower()

    if answer=="y":
        
        data=load_chat(last_chat["path"])

        if data is not None:
            messages=[SYSTEM] + data["messages"]
            chat_path =last_chat["path"]

            print(last_chat["title"])
            print(f"Resumed {last_chat["title"]}")

def show_chats(chats):

    chat_number=1

    for chat in chats:

        title=chat["title"]
        count =chat["count"]
        updated=chat["updated"]

        print(f"{chat_number}. {title} | Messages: {count} | Last Updated: {updated}")

        chat_number+=1



while True:
    
    user_input=input("A.K.:")

    command=user_input.strip().lower()

    if command in ["exit","bye","goodbye"]:
        print('\n')
        print("Signing off! Keep smiling, keep growing. Catch you later! ✨")
        print('\n')
        break

    if command =="/new":
        messages=[SYSTEM]
        chat_path=None 

        print("started new chat")
        continue

    if command=="/chats":
        chat=list_chat()
        if chat:
            show_chats(chat)
        else :
            print("no previous chat found ")  
        continue                      

    if command=="/del":
        chats=list_chat()
        if not chats:
            print("No previous chat available")
            continue
        show_chats(chats)
        
        choice=input("which chat you want to delete..?(Press Enter to cancel):")

        if not choice:
            continue

        choice=choice.strip()

        if not choice.isdigit() or not(1<=int (choice)<=len(chats)):
            print("Invalid Choice")
            continue

        picked_chat=chats[int(choice)-1]

        confirm = input(f"Are you sure you want to delete '{picked_chat['title']}'? (y/n): ")

        if confirm.strip().lower() != "y":
            print("Deletion cancelled")
            continue

        file_path = picked_chat["path"]

        if os.path.exists(file_path):

            os.remove(file_path)

            # Reset current conversation if it was deleted
            if chat_path == file_path:
                messages = [SYSTEM]
                chat_path = None

            print("Chat deleted successfully")

        else:
            print("File does not exist")

        continue


    if command=="/resume":

        chats=list_chat()

        if not chats:
            print("No previous chat available")
            continue

        show_chats(chats)

        choice=input("which chat you want to resume..?(Press Enter to cancel):")

        if not choice:
            continue

        choice=choice.strip()

        if not choice.isdigit() or not(1<=int (choice)<=len(chats)):
            print("Invalid Choice")
            continue

        piked_chat=chats[int(choice)-1]

        data=load_chat(piked_chat["path"])

        if data is None:
            print("chat couldn't load")
            continue
            
        messages=[SYSTEM]+data['messages']

        chat_path=piked_chat["path"]

        print(f"Resumed :{piked_chat["title"]}")
        continue


    messages.append({"role":"user", "content":user_input})
    

    
    for step in range(max_steps) :
        full_response,tool_calls=stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step{step+1}: model requested { len(tool_calls)} tool call(s)")

        messages.append({
            "role":"assistant",
            "content":full_response or None ,
            "tool_calls":build_payload_of_tool_call(tool_calls)
        })
        
        for tool_call in tool_calls:
            result=run_tool(tool_call)          

            messages.append({"role":"tool","tool_call_id":tool_call.id,"content":str(result)})
       
    else:
        # if step limit exceeds
        fallback="Sorry I couldn't finish the answer within the step limit"
        
        messages.append({"role":"assistant", "content":fallback})

        chat_path=save_chat(chat_path,messages[1:])
        
        print("assistant:"+fallback)
        continue


    messages.append({"role":"assistant", "content":full_response})
    chat_path=save_chat(chat_path,messages[1:]) # excluding system prompt
    
     
    
#ollama->JSON->openApi client-> python object  


