# 標準ライブラリ
import sys, subprocess
# 外部ライブラリ

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import *

# MCP Server
mcp = MCPServer("Python Meta MCP")
mcp.genre = "python-meta"

@mcp.instance.tool
def pip_list() -> dict:
    """pip listの結果を返す"""
    return _python([sys.executable,"-m","pip","list"])

@mcp.instance.tool
def pip_install(option:list) -> dict:
    """pip installを実行する。ライブラリやバージョンを引数で指定する。"""
    return _python([sys.executable,"-m","pip","install", *option])

def _python(option:list) -> dict:
    result = subprocess.run([*option], shell=True, capture_output=True, text=True)
    out = ddd()
    out.returncode = result.returncode
    out.stdout     = result.stdout
    out.stderr     = result.stderr
    return {"result":out.to_dict()}

if __name__ == "__main__":
    mcp.run()