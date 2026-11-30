# 標準ライブラリ
import functools, importlib

# 外部ライブラリ
from fastmcp import FastMCP, Client
from ollama  import AsyncClient

# 自製モジュール
from src.common.util import *
from src.common.file import *


class MCPServer:

    def __init__(self, transport):
        self.transport = transport

class MCPClient:

    def __init__(self, mcp_url:str="http://127.0.0.1:8000/mcp", model="qwen3"):
        self.url = mcp_url
        self.model = model


if __name__ == "__main__":
    pass