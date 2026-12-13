from datetime import datetime 
from fastmcp import FastMCP
import requests

mcp= FastMCP("Utility Server")


@mcp.tool()
def get_city_weather(city):
    """use thisa tool to fetch the weather of the city by tha name of the city in real time"""

    url=f"https://wttr.in/{city}?format=3"
    response=requests.get(url,timeout=10)

    response.raise_for_status() # show HTTPexception is API fail
    return response.text

mcp.run(show_banner=False)