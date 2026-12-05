from datetime import datetime
import requests
def getTime():
    return datetime.now().strftime("%d/%m/%Y, %H:%M:%S") 

def get_city_weather(city):
    url=f"https://wttr.in/{city}?format=3"
    response=requests.get(url,timeout=10)
    return response.text


TOOL=[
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


fn_name_to_fn={
    "getTime":getTime,
    "get_city_weather":get_city_weather,
}