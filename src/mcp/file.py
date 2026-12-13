# 標準ライブラリ
import os, json
# 外部ライブラリ

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import *

# MCP Server （FastMCPベースのオブジェクト）
mcp = MCPServer("テキストファイルのCRUD機能を提供するMCPサーバー")
mcp.genre = "file-manager"

# MCP Value (特に必要なければ何も定義しなくてよい)

# MCP Server Tools
iob = IOBuilder()
root = ".work/"

@mcp.instance.tool
def create(file_path:str) -> dict:
    """新規ファイル作成する。"""
    fd = iob.build(f"{root}{file_path}")
    fd.data = ""
    return {"create": fd.write()}
    
@mcp.instance.tool
def read(file_path:str) -> dict:
    """ファイルを読み込む。"""
    fd = iob.build(f"{root}{file_path}")
    return {"read": fd.data}

@mcp.instance.tool
def update(file_path:str, data:dict) -> dict:
    """ファイル更新する。"""
    fd = iob.build(f"{root}{file_path}")
    fd.data = data
    return {"update": fd.write()}

@mcp.instance.tool
def delete(file_path:str) -> dict:
    """ファイル削除する。"""
    fd = iob.build(f"{root}{file_path}")
    return {"delete": fd.delete()}

if __name__ == "__main__":
    mcp.run()