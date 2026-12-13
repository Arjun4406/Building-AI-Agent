from datetime import datetime 
from fastmcp import FastMCP

mcp= FastMCP("Utility Server")


@mcp.tool()
def getTime():
    """ return current date and time as formatted string """
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S") 
@mcp.tool()
def get_user_city():
    """return the city of the user, use it when user says e.g my city, my location,whare i live etc"""
    return "Agra"

mcp.run(show_banner=False)