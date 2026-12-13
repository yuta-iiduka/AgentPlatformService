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
async def execute_command(command:list,ctx:Context):
    """コマンドを実行する。引数はコマンドとオプションなどのリスト。"""
    confirm = await ctx.elicit(message=f"{' '.join(command)}許可しますか？",response_type=ConfirmInput)
    if confirm.action == "accept" and confirm.data.approved:
        result = subprocess.run(command, shell=True, capture_output=True, text=True)
        out = ddd()
        out.returncode = result.returncode
        out.stdout     = result.stdout
        out.stderr     = result.stderr
        return {"result":out.to_dict()}
    else:
        return {"result":"コマンド実行を拒否されました。"}


if __name__ == "__main__":
    mcp.run()