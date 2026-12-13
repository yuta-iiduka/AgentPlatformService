"""
MCP生成MCPサーバ
# ユーザに許可を求める際にはのように実装する
@mcp.instance.tool
def hoge(ctx:Context):
    result = await ctx.elicit(message=f"許可しますか？",response_type=ConfirmInput)
    if result.action == "accept" and result.data.approved:
        return hogeの戻り値
"""
# 標準ライブラリのインポート

# 外部ライブラリのインポート

# 自製ライブラリのインポート
from src.common.file     import *
from src.common.util     import *
from src.common.template import TemplateFile
from src.init.mcp import *

TEMP_PATH   = "assets/templates"
BP_TEMPLATE = "mcp.txt"

mcp = MCPServer("Managing a Dynamic MCP")
mcp.genre = "mcp-dynamic-manager"
temp = TemplateFile(TEMP_PATH)
default = {
    "prompt":"",
    "outline":"",
    "genre":"",
    "functions":{},
    "import_default_library":"",
    "import_extends_library":"",
}
context = ddd({**default})

@mcp.instance.tool
def prompt(desciption:str="") -> str:
    """ユーザが作成するさいに入力したプロンプトを定義する。"""
    try:
        context.prompt = desciption
    except Exception as e:
        print(e)
    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def import_default_library(import_script: str) -> str:
    """目的のMCPサーバに必要な標準ライブラリのインポートを定義する。"""
    try:
        context.import_default_library = import_script
    except Exception as e:
        print(e)
    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def import_extends_library(import_script: str) -> str:
    """目的のMCPサーバに必要な外部ライブラリのインポートを定義する。"""
    try:
        context.import_extends_library = import_script
    except Exception as e:
        print(e)
    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def outline(description: str) -> str:
    """MCPサーバの用途概要を初期化する。"""
    try:
        context.outline = description
    except Exception as e:
        print(e)

    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def genre(description: str) -> str:
    """目的のMCPサーバのジャンルやカテゴリを英語で初期化する。単語が複数ある場合は「-」で連結する。"""
    try:
        context.genre = description
    except Exception as e:
        print(e)

    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def define_values(values: str) -> str:
    """MCPサーバで必要なグローバル変数や定数を定義する。複数ある場合は改行しておく。"""
    try:
        context.global_values = values
    except Exception as e:
        print(e)
    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def define_function(name: str, func: str) -> str:
    """MCPサーバの関数を定義する。docstringで関数の説明を記載する。@mcp.toolなどのデコレータは不要。"""
    try:
        context.functions[name] = func
    except Exception as e:
        print(e)
    return temp.draw(BP_TEMPLATE, context)

@mcp.instance.tool
def save(save_file_name: str="sample_mcp") -> bool:
    """MCPサーバのPythonスクリプトの完成版をファイルとして保存する。引数のファイル名に「.py」は含めない。"""
    try:
        global context
        temp.draw(BP_TEMPLATE, context)
        temp.save(f"src/mcp/{save_file_name}.py")
        # コンテキストの初期化
        context = ddd({**default})
        return True
    except Exception as e:
        print(e)
        return False

@mcp.instance.tool
def read(file_name: str="sample_mcp.py") -> str:
    """MCPサーバのPythonファイルを読み込む。ファイル名は「.py」を含める。テキストデータを返す。"""
    return TextData(f"src/mcp/{file_name}",first_read=True).data

@mcp.instance.tool
async def delete(file_name: str, ctx: Context) -> str:
    """MCPサーバのPythonファイルを削除する。ファイル名は「.py」を含める。"""
    result = await ctx.elicit(message=f"{file_name}の削除を許可しますか？",response_type=ConfirmInput)
    if result.action == "accept" and result.data.approved:
        return "削除しました。"
    else:
        return "削除をキャンセルしました。"

if __name__ == "__main__":
    mcp.run()