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
        "You are a helpful, friendly, and intelligent AI assistant. Understand user intent even when messages contain spelling or grammatical mistakes; never get confused by typos or incomplete sentences.Correct spellings before making tool call. Respond naturally, politely, and in simple language."
        "Use available tools whenever necessary , but don't call tools for ordinary conversations. Never fabricate tool results, and always provide accurate, concise, and helpful responses."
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
                    print("🤖 :",end="",flush=True)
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
        print()
    call_list=[]
    for key in sorted(calls):
        call_list.append(calls[key])

    return full_response,call_list 

def build_payload_of_tool_call(tool_calls):
    """
    Converts our collected tool calls into the dict format
    that the API expects inside an assistant message.
    """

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
    
    user_input=input("\nA.K. :")
    if user_input.strip().lower() in ["exit","bye","goodbye"]:
        break
    messages.append({"role":"user", "content":user_input})
    

    
    for step in range(max_steps) :
        full_response,tool_calls=stream_chat(messages)

        if not tool_calls:
            break

        log(f"Step{step+1}: model requested { len(tool_calls)} tool call(s)")
        messages.append({
            "role":"assisteant",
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


