from datetime import datetime
import requests
import ast
import operator
import math
import json
from utilities.utilities import log
from rag import search
# tool excecution

def run_tool(tool_call):
            func_name =tool_call.function.name
            func_args={}
            
            try:
                func_args =json.loads(tool_call.function.arguments) # string to dict
                log(f"{func_name}({func_args})")
                fun=fn_name_to_fn[func_name]

                result=fun(**func_args)# result me string aayegi
                

            except Exception as e:

                result= f"error while running {func_name}:{e}"
            log(f" result:{result}")
            return result


# get time function
def getTime():
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S") 


#get city weather function
def get_city_weather(city):
    url=f"https://wttr.in/{city}?format=3"
    response=requests.get(url,timeout=10)
    response.raise_for_status() # show HTTPexception is API fail
    return response.text

# get city function
def get_user_city():
    return "Agra"

#calculator func
def calculate(expression: str):
    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.FloorDiv: operator.floordiv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.USub: operator.neg,
        ast.UAdd: operator.pos
    }

    def solve(node):
        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numbers are allowed")
            return node.value

        elif isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Unsupported operator")

            left = solve(node.left)
            right = solve(node.right)

            # Prevent excessively large calculations
            if op_type == ast.Pow and abs(right) > 100:
                raise ValueError("Exponent too large")

            result = operators[op_type](left, right)

            if isinstance(result, (int, float)):
                if not math.isfinite(result):
                    raise ValueError("Invalid result")
                if abs(result) > 1e100:
                    raise ValueError("Result too large")

            return result

        elif isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Unsupported unary operator")

            return operators[op_type](solve(node.operand))

        else:
            raise ValueError("Invalid mathematical expression")

    try:
        if not isinstance(expression, str) or len(expression) > 200:
            raise ValueError("Invalid or excessively long expression")

        tree = ast.parse(expression, mode="eval")
        result = solve(tree.body)

        return {
            "success": True,
            "expression": expression,
            "result": result
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


# tool architecture
TOOL=[
    #for get_time
    {
        "type":"function",
        "function":{
            "name":"getTime",
            "description":"This tool is use to tell the current date and time",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    },
    # for calculate
    {
        "type":"function",
        "function":{
            "name":"calculate",
            "description":"This tool is use to perform mathematical simple calculations",
            "parameters":{
                "type":"object",
                "properties":{
                    "expression":{
                        "type":"string",
                        "description":"expression on which calculation to be perform."
                    },
                },
                "required":["expression"]
            }
        }
    },

    # for get_user_city
    {
        "type":"function",
        "function":{
            "name":"get_user_city",
            "description":"This tool tell the user city where user live , use this when user say 'my city','my location' etc",
            "parameters":{
                "type":"object",
                "properties":{}
            }
        }
    },
    # for searching top chunk in the knowledge base
    {
        "type":"function",
        "function":{
            "name":"search_chunks",
            "description":"This tool searches the knowledge base of the conmapty internal data such as :leave policies,rca, hr, medical policies, hiring process"
                          " use it only when the question is abou company policies or document"
                          "return the most relevant result for the question",
            "parameters":{
                "type":"object",
                "properties":{
                    "query":{
                        "type":"string",
                        "description":"The usera question,rewritten as a short,self contain query"
                    },
                    "top_match":{
                        "type":"integer",
                        "description":"The number of top matches to return"
                    }
                },
                "required":["query"]
            }
        }
    },
           
    # for get_city_weather
    {
        "type":"function",
        "function":{
            "name":"get_city_weather",
            "description":"help to get the weather of hte city",
            "parameters":{
                "type":"object",
                "properties":{
                    "city":{
                        "type":"string",
                        "description":"city to get the weather for."
                    }
                },
                "required": ["city"]
            }
        }
    }
]

#function name to function: to get the function by its name only
def search_chunks(query, top_match=2):

    log(f"searching for {query}")

    r=search(query,top_match)

    if not r:
        log("No matching chunks found")
        return ""

    
    blocks=[]

    for i in r:
        chunk_source=i["source"]
        chunk_id=i["chunk_id"]
        text=i["content"]
        score=i["score"]

        log(f"score={score}, chunk id={chunk_id}, source={chunk_source}")

        header=f"[{chunk_source} #{chunk_id}]"
        block=f"{header}\n{text}"

        blocks.append(block)

    return "\n\n".join(blocks)        

    

fn_name_to_fn={
    "getTime":getTime,
    "get_city_weather":get_city_weather,
    "get_user_city":get_user_city,
    "search_chunks":search_chunks
}