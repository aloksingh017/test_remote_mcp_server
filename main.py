from fastmcp import FastMCP
import random
import json


mcp = FastMCP("Simple Calculator Server")

#Tool: Add two numbers
@mcp.tool
def add(a:int, b:int)->int:
    return a+b

@mcp.tool
def random_number(min_val: int =1, max_val:int = 100)->int:
    return random.randint(min_val,max_val)

@mcp.resource("info://server")
def server_info()->str:
    info={
        "name": "Simple Calculator server",
        "veriosn":"1.0.0",
        "description":"A basic mcp server with math tool",
        "tools":["add","random_number"],
        "author":"your Name"
    }
    return json.dumps(info,indent=2)


if __name__ == "__main__":
    mcp.run(transport= "http", host="0.0.0.0", port=8000)