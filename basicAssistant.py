import os

from types import SimpleNamespace
from dotenv import load_dotenv
from openai import OpenAI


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
    # """
    # Converts our collected tool calls into the dict format
    # that the API expects inside an assistant message.
    # """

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
                            

while True:
    
    user_input=input("A.K.:")
    if user_input.strip().lower() in ["exit","bye","goodbye"]:
        break
    messages.append({"role":"user", "content":user_input})
    

    
    for step in range(max_steps) :
        full_response,tool_calls=stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step{step+1}: model requested { len(tool_calls)} tool call(s)")
        messages.append({
            "role":"assistant",
            "content":"full_response",
            "tool_calls":build_payload_of_tool_call(tool_calls)
        })
        
        for tool_call in tool_calls:
            result=run_tool(tool_call)          

            messages.append({"role":"tool","tool_call_id":tool_call.id,"content":str(result)})
       
    else:
        # if step limit exceeds
        fallback="Sorry I couldn't finish the answer within the step limit"
        messages.append({"role":"assistant", "content":fallback})
        print("assistant:"+fallback)
        continue


    messages.append({"role":"assistant", "content":full_response})
    
     
    
#ollama->JSON->openApi client-> python object  


