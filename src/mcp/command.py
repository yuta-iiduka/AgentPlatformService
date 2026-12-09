# MCP作成時のプロンプト
# 

# 標準ライブラリ
import subprocess
# 外部ライブラリ


# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import *

# MCP Server （FastMCPベースのオブジェクト）
mcp = MCPServer("WindowsコマンドプロンプトやPowerShellを操作してコマンドを実行するMCPサーバ")
mcp.genre = "command-execution"

# MCP Value (特に必要なければ何も定義しなくてよい)

# MCP Server Tools
@mcp.instance.tool
def execute_command(command:list):
    """コマンドを実行する。引数はコマンドとオプションなどのリスト。"""
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    out = ddd()
    out.returncode = result.returncode
    out.stdout     = result.stdout
    out.stderr     = result.stderr
    return {"result":out.to_dict()}


if __name__ == "__main__":
    mcp.run()