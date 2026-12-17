import os
import asyncio

from fastmcp import Client
from pathlib import Path
# SERVER_FILE=os.path.join("mcp_servers","weather_server.py")

BASE_DIR = Path(__file__).resolve().parent.parent

SERVER_FILE = (
    BASE_DIR / "mcp_servers" /
    "knowledge_base_server" / "knowledge_base.py"
)

def result_to_text(result):

    parts =[]
    for item in result.content:
        if item.type == "text":
            parts.append(item.text)

    return "".join(parts).strip()           

user_input=input("give input:")
Sample={"search_chunks":{"query":user_input}}

async def main():
    async with Client(Path(SERVER_FILE)) as client:
        tools=await client.list_tools()
        print(f"{SERVER_FILE} has len({tools}) tool(s)")

        for tool in tools:
            print("Tools       :",tool.name)
            print("description :",tool.description)
            print("Input       :",tool.input_schema)

            result= await client.call_tool(tool.name,Sample.get(tool.name,{}))
            print("Result      :",result_to_text(result))
            print()


asyncio.run(main()) 