# 標準ライブラリ
import functools, importlib

# 外部ライブラリ
from fastmcp import FastMCP

# 自製モジュール
from src.common.util import *
from src.common.file import *

# MCP Server
mcp = FastMCP("Calculator MCP")

@mcp.tool
def add(a: float, b: float) -> float:
    """2つの数値を加算する"""
    return a + b


@mcp.tool
def subtract(a: float, b: float) -> float:
    """2つの数値を減算する"""
    return a - b


@mcp.tool
def multiply(a: float, b: float) -> float:
    """2つの数値を乗算する"""
    return a * b


@mcp.tool
def divide(a: float, b: float) -> float:
    """2つの数値を除算する"""
    if b == 0:
        raise ValueError("0で除算することはできません")
    return a / b


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=9000,
    )