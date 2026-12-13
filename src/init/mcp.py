# 標準ライブラリ
import os, signal, importlib, asyncio, uuid

# 外部ライブラリ
from fastmcp import FastMCP, Client, Context
from fastmcp.client.elicitation import ElicitResult
from concurrent.futures import Future
from ollama  import AsyncClient
from pydantic import BaseModel

# 自製モジュール
from src.common.util import *
from src.common.file import *

class ConfirmInput(BaseModel):
    approved: bool

class ElicitationManager:
    _instance    = None
    _initialized = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self, web):
        if self._initialized: return
        self.waiting = {}
        self.web = web
        self._initialized = True

    async def request(self, message, response_type, params, context):

        request_id = str(uuid.uuid4())
        future = Future()
        self.waiting[request_id] = {
            "future": future,
            "response_type": response_type
        }

        self.web.private("elicitation_request", {
            "id": request_id,
            "message": message,
            "schema": params.requested_schema
        })

        try:
            return await asyncio.wait_for(asyncio.wrap_future(future),timeout=600)
        except asyncio.TimeoutError:
            return ElicitResult(action="cancel")
        finally:
            self.waiting.pop(request_id, None)

    def answer(self, request_id, data):
        item = self.waiting.get(request_id)
        if not item:
            return False
        future = item["future"]
        if future.done(): return False
        if data.get("action") == "decline":
            future.set_result(ElicitResult(action="decline"))
            return True
        if data.get("action") == "cancel":
            future.set_result(ElicitResult(action="cancel"))
            return True
        response_type = item["response_type"]
        if response_type is None:
            future.set_result(ElicitResult(action="accept"))
        else:
            future.set_result(response_type(**data.get("values", {})))
        return True

class MCPServer:

    cnt = 0
    default = ddd({"port":60000,"host":"127.0.0.1"})
    list = {}
    
    def __init__(self, outline:str="MCP", transport:str="streamable-http", host:str="127.0.0.1", port:int=None, public:bool=True):
        self.id        = MCPServer.cnt
        self.transport = transport
        self.host      = host
        self.port      = port if port is not None else MCPServer.default.port + self.id
        self.outline   = outline
        self.instance  = FastMCP(outline)
        self.genre     = "mcp-server"
        self.pid_file  = TextData(f"etc/pid/mcp{self.id}.pid",first_read=True)
        self.is_public = public

        MCPServer.cnt += 1

    def run(self):
        if not self.host in ["localhost","127.0.0.1"]:
            return False
        try:
            self.pid_file.data = str(os.getpid())
            self.pid_file.write()
            self.instance.run(
                transport=self.transport,
                host="0.0.0.0" if self.is_public else self.host,
                port=self.port
            )
            return True
        except Exception as e:
            print(e)
            return False


    def end(self):
        if not self.host in ["localhost","127.0.0.1","0.0.0.0"]:
                    return False
        try:
            self.pid_file.read()
            self.pid_file.delete()
            os.kill(int(self.pid_file.data), signal.SIGTERM)
            return True
        except Exception as e:
            print(e)
            return False

    @classmethod
    def load(cls, mcp_dir_path:str="src/mcp"):
        servers = {}
        dd = DirData(dir_path=mcp_dir_path)
        for m in dd.files.keys():
            if ".py" in m and "__" not in m:
                module = importlib.import_module(m.replace("/",".").replace(".py",""))
                if hasattr(module,"mcp"):
                    servers[module.mcp.id] = module.mcp

        return servers

    @classmethod
    def config(cls, mcp_dir_path:str="src/mcp"):
        servers = cls.load(mcp_dir_path)
        conf = ddd({"mcpServers":{}})
        for id, mcp in servers.items():
            conf.mcpServers[mcp.genre] = {"url":f"http://{mcp.host}:{mcp.port}/mcp"}
        cls.list = conf
        return conf.to_dict()

    @classmethod
    def other(cls, mcpServers):
        """
        内部MCPサーバ以外の外部MCPサーバ情報を登録するメソッド
        """
        lst = ddd()
        outer = ddd(mcpServers)
        inner = ddd(cls.list)
        if cls.list:
            for k, v in inner.mcpServers.items():
                lst[k] = v
            for k, v in outer.mcpServers.items():
                lst[k] = v 
            cls.list = lst
        else:
            cls.list = mcpServers

    @classmethod
    def info(cls, mcp_dir_path:str="src/mcp", is_include_instance=False):
        servers = cls.load(mcp_dir_path)
        conf = ddd({"mcpServerList":[],"keys":["id","pid_file_path","pid","genre","url","outline"]})
        for id, mcp in servers.items():
            if not mcp.pid_file.read():
                mcp.pid_file.data = None

            conf.mcpServerList.append({
                "id":id,
                "pid_file_path":mcp.pid_file.file_path,
                "pid":mcp.pid_file.data,
                "genre": mcp.genre,
                "url":f"http://{mcp.host}:{mcp.port}/mcp",
                "outline": mcp.outline,
                "instance": mcp if is_include_instance else None,
            })

        return conf.to_dict()

class MCPClient:

    OLLAMA_HOST = "http://127.0.0.1:11434"
    RETRY       = 200

    def __init__(self, mcp_url:str="http://127.0.0.1:60000/mcp", model="qwen3:8b", elicitation=None): #"gpt-oss:latest"
        self.url      = mcp_url
        self.model    = model
        self.ollama   = AsyncClient(self.OLLAMA_HOST)
        self.question = ""
        self.messages = []
        self.result   = []
        self.config   = None
        self.event    = ddd({"tool":None,"finish":None,"limit":None,"confirm":None})
        self.elicitation = elicitation

    def ask(self, question="1 + 1 を計算してください"):
        self.question = question
        return self

    def run(self):
        return asyncio.run(self.async_run())

    async def async_run(self):
        async with Client(self.config or self.url, mode="legacy", elicitation_handler=self.elicitation.request) as mcp:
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
                        "parameters"  : tool.input_schema,
                    }
                })
                print("tool",tool.name)

            messages = self.messages
            if self.question and self.question != "":
                messages = messages + [{"role": "user", "content": self.question}]

            for _ in range(self.RETRY):
                response = await self.ollama.chat(
                    model=self.model,
                    messages=messages,
                    tools=ollama_tools,
                    stream=False,
                )

                # LLMの応答を会話履歴に追加
                messages.append(response.message.model_dump())

                tool_calls = response.message.tool_calls or []

                # ツール呼び出しがなければ終了
                if not tool_calls:
                    print("\nAI:", response.message.content)
                    break

                # MCPツール実行
                for call in tool_calls:

                    tool_name = call.function.name
                    arguments = call.function.arguments
                    if callable(self.event.get("tool")):
                        self.event.call_tool(tool_name)

                    print(f"\nMCP Call: {tool_name}")
                    print("Arguments:", arguments)

                    # MCPサーバーに処理を依頼
                    result = await mcp.call_tool(tool_name, arguments)

                    # MCPの戻り値を文字列に変換
                    output = "\n".join( item.text for item in result.content if hasattr(item, "text"))

                    if result.is_error:
                        output = "MCP Error: " + output

                    print("Result:", output)

                    # LLMにツール実行結果を返す
                    messages.append({
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": output
                    })

                if callable(self.event.get("finish")):
                    self.event.finish()

            else:
                print("Tool call limit reached")
                if callable(self.event.get("limit")):
                    self.event.limit()

            self.result = messages
        return self.result


class MCPManager(Singleton):

    def __init__(self):
        self.info = ddd(MCPServer.info(is_include_instance=True))

    def start(self,id:int=0):
        result = True
        target = next(filter(lambda mcp: mcp["id"] == id, self.info.mcpServerList),None)
        genre  = target.get("genre",None)
        print("[MCP]", "start", genre)
        try:
            cmd = [
                sys.executable,"-m","src.init.mcp",
                "--mode", "server",
                "--genre", genre,
            ]
            p = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        except Exception as e:
            print(e)
            result = False
        return result

    def stop(self,id:int=0):
        result = False
        target = next(filter(lambda mcp: mcp["id"] == id, self.info.mcpServerList),None)
        genre  = target.get("genre",None)
        print("[MCP]", "stop", genre)
        for mcp in self.info.mcpServerList:
            if mcp.get("genre",None) == genre:
                mcp.instance.end()
                mcp.pid = None
                result = True
                break
        return result

def question(ask:str="何ができますか?"):
    conf = MCPServer.config()["mcpServers"]
    mcpc = MCPClient()
    mcpc.config = conf
    print(ask)
    mcpc.ask(ask)
    return mcpc.run()

if __name__ == "__main__":

    sysargs = SysArgs("MCP Controller")
    sysargs.add_option("-m","--mode", help="mode")
    sysargs.add_option("-g","--genre", help="genre")
    sysargs.add_option("-q","--question", help="question")
    result = sysargs.parse()
    genre = result.genre
    if result.mode == "server":
        print("[INFO]","RUNNING MCP SERVER")
        servers = MCPServer.load().values()
        for mcp in servers:
            if mcp.genre == genre:
                mcp.run()

    elif result.mode == "client":
        print("[INFO]","RUNNING MCP CLIENT")
        conf = MCPServer.config()["mcpServers"]
        mcpc = MCPClient(conf[genre]["url"] if conf.get(genre) else "http://127.0.0.1:60000/mcp")
        if genre == "all":
            mcpc.config = conf
        print(result.question)
        mcpc.ask(result.question or "何ができますか？")
        mcpc.run()

    elif result.mode == "info":
        conf = MCPServer.config()
        for name, info in conf["mcpServers"].items():
            print(name, info["url"])
        if conf.get(genre):
            print("[INFO]",conf[genre],conf[genre]["url"])