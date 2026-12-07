import os

from dotenv import load_dotenv
from openai import OpenAI


from tools import TOOL, run_tool
from utilities.utilities import log

load_dotenv() # if we name the .env file with another name then we have to give in the load_dotenv(.name)


client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
message=[]
message.append({"role":"system","content":"You are a helpful, friendly, and intelligent AI assistant. Understand user intent even when messages contain spelling or grammatical mistakes; never get confused by typos or incomplete sentences.Correct spellings before making tool call. Respond naturally, politely, and in simple language."})
message.append({"role":"system","content":"Use available tools whenever necessary , but don't call tools for ordinary conversations. Never fabricate tool results, and always provide accurate, concise, and helpful responses."})

while True:
    
    user_input=input("🙋:")
    
    if user_input.lower() in ["exit","bye","goodbye"]:
        break
    message.append({"role":"user", "content":user_input})

    max_steps=10
    for step in range(max_steps) :
        response=client.chat.completions.create(
                model=os.getenv("MODEL"),
                messages=message,
                tools=TOOL
            )
        
        ans=response.choices[0].message


        if not ans.tool_calls:
            break

        log(f"Step{step+1}: model requested { len(ans.tool_calls)} tool call(s)")
        message.append(ans)
        
        for tool_calls in ans.tool_calls:
            result=run_tool(tool_calls)          

            message.append({"role":"tool","tool_call_id":tool_calls.id,"content":str(result)})
       
    else:
        # if step limit exceeds
        fallback="Sorry I couldn't finish the answer within the step limit"
        message.append({"role":"assistant", "content":fallback})
        print("assistant:"+fallback)
        continue


    message.append({"role":"assistant", "content":ans.content})
    print("🤖:"+ (ans.content or ""))
     
    
#ollama->JSON->openApi client-> python object  


