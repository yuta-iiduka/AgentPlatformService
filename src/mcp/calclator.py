# 標準ライブラリ

# 外部ライブラリ

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import * 

# MCP Server
mcp = MCPServer("Calculator MCP")
mcp.genre = "calculator"

@mcp.instance.tool
def add(a: float, b: float) -> float:
    """2つの数値を加算する。"""
    return a + b


@mcp.instance.tool
def subtract(a: float, b: float) -> float:
    """2つの数値を減算する。"""
    return a - b


@mcp.instance.tool
def multiply(a: float, b: float) -> float:
    """2つの数値を乗算する。"""
    return a * b


@mcp.instance.tool
def divide(a: float, b: float) -> float:
    """2つの数値を除算する。"""
    if b == 0:
        raise ValueError("0で除算することはできません")
    return a / b


if __name__ == "__main__":
    mcp.run()