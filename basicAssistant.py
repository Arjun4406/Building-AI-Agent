import os
from dotenv import load_dotenv
from openai import OpenAI
from tools import TOOL, fn_name_to_fn
load_dotenv() # if we name the .env file with another name then we have to give in the load_dotenv(.name)
import json

client=OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)
message=[]
message.append({"role":"system","content":"Behave like a female helpful,friendly and give correct information"})
message.append({"role":"system","content":"respond under 50 words"})
while True:
    
    user_input=input("YOU:")
    
    if user_input.lower() in ["exit","bye","goodbye"]:
        break
    message.append({"role":"user", "content":user_input})

    response=client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=message,
        tools=TOOL
    )
    ans=response.choices[0].message
    if ans.tool_calls :
        message.append(ans)
        for tool_calls in ans.tool_calls:
            func_name =tool_calls.function.name
            func_args =json.loads(tool_calls.function.arguments) # string to dict

            fun=fn_name_to_fn[func_name]

            result=fun(**func_args)# result me string aayegi

            message.append({"role":"tool","tool_call_id":tool_calls.id,"content":str(result)})
            
        response=client.chat.completions.create(
            model=os.getenv("MODEL"),
            messages=message,
        )

        ans=response.choices[0].message




    message.append({"role":"assistant", "content":ans.content})
    print("assistant:")
    print(ans.content) 
    
#ollama->JSON->openApi client-> python object  


