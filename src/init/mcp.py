# 標準ライブラリ
import functools, importlib

# 外部ライブラリ
from fastmcp import FastMCP, Client
from ollama  import AsyncClient

# 自製モジュール
from src.common.util import *
from src.common.file import *


class MCPServer:

    cnt = 0
    default = ddd({"port":9000,"host":"127.0.0.1"})

    def __init__(self, outline:str="MCP", transport:str="streamable-http", host:str="127.0.0.1", port:int=None):
        self.id        = MCPServer.cnt
        self.transport = transport
        self.host      = host
        self.port      = port if port is not None else MCPServer.default.port + self.id
        self.outline   = outline
        self.instance  = FastMCP(outline)

        MCPServer.cnt += 1

    def run(self):
        self.instance.run(
            transport=self.transport,
            host=self.host,
            port=self.port
        )


class MCPClient:

    def __init__(self, mcp_url:str="http://127.0.0.1:8000/mcp", model="qwen3"):
        self.url    = mcp_url
        self.model  = model
        self.ollama = AsyncClient()

    async def run(self):
        async with Client(self.url) as mcp:
            print("MCP Server connected")
            # toolの初期化
            mcp_tools = await mcp.list_tools()
            ollama_tools = []
            for tool in mcp_tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name"        : tool.name,
                        "description" : tool.description or "",
                        "parameters"  : tool.input_schema
                    }
                })
                print("tool",tool.name)

            messages = [
                {"role": "user", "content": "1 + 1 を計算してください"}
            ]

            for _ in range(5):
                response = await self.ollama.chat(
                    model=self.model,
                    messages=messages,
                    tools=ollama_tools
                )

                # LLMの応答を会話履歴に追加
                messages.append(response.message)

                tool_calls = response.message.tool_calls or []

                # ツール呼び出しがなければ終了
                if not tool_calls:
                    print("\nAI:", response.message.content)
                    break

                # MCPツール実行
                for call in tool_calls:

                    tool_name = call.function.name
                    arguments = call.function.arguments

                    print(f"\nMCP Call: {tool_name}")
                    print("Arguments:", arguments)

                    # MCPサーバーに処理を依頼
                    result = await mcp.call_tool(
                        tool_name,
                        arguments
                    )

                    # MCPの戻り値を文字列に変換
                    output = "\n".join(
                        item.text
                        for item in result.content
                        if hasattr(item, "text")
                    )

                    if result.is_error:
                        output = "MCP Error: " + output

                    print("Result:", output)

                    # LLMにツール実行結果を返す
                    messages.append({
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": output
                    })

            else:
                print("Tool call limit reached")


if __name__ == "__main__":
    pass