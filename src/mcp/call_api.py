# 標準ライブラリ

# 外部ライブラリ
import requests

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import *

# MCP Server （FastMCPベースのオブジェクト）
mcp = MCPServer("This MCP server is designed to call external APIs using the provided URI, method, and data, returning the result as a dictionary.")
mcp.genre = "api-caller"

# MCP Value (特に必要なければ何も定義しなくてよい)

# MCP Server Tools
@mcp.instance.tool
def call_api(uri:str, method:str, data:dict):
    """指定したURIのAPIを呼び出す"""
    response = requests.request(method, uri, json=data)
    return response.json()

if __name__ == "__main__":
    mcp.run()