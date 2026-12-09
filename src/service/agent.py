# 標準ライブラリ
import sys, subprocess

# 外部ライブラリ

# 自製ライブラリ
from ap import *
from src.init.mcp import *
from src.db.model import *

def mcp_client(ask:str="1+1=?"):
    try:
        cmd = [
            sys.executable,"-m","src.init.mcp",
            "--mode","client",
            "--genre","all",
            "--question", ask,
        ]
        result = subprocess.run(cmd, capture_output=True, text=True)

        print("終了コード:", result.returncode)
        print("標準出力:", result.stdout)
        print("標準エラー:", result.stderr)
        return True
    except Exception as e:
        print(e)
        return False
    
@web.context
@transaction
@log
def mcp_ask(ask:str="1+1=?", id:str=None):
    messages = question(ask)
    print(messages)
    task = Task() if id is None else Task.query.filter_by(id=id).first()
    task.user_id  = current_user.id
    task.messages = messages
    db.session.add(task)
    response = task.to_dict()
    web.socketio.emit("message",response,to=f"private-{current_user.id}")
    return response


class Agent:
    def __init__(self, ask:str="1+1=?", id:str=None, model="gpt-oss:latest"): 
        self.ask = ask
        self.task, self.id = self.init_task(id)
        self.model = model
        self.messages = self.task.messages if id else []

    @web.context
    @transaction
    @log
    def init_task(self,id:str=None):
        """ タスクの初期化
        """
        t = None
        if id:
            t = Task.query.filter_by(id=id).first()
        else:
            t = Task()
            t.messages = []
            db.session.add(t)
            db.session.flush()
        return t, t.id

    @log
    def work(self):
        """ タスク実行
        """
        conf = MCPServer.config()
        mcp_list = conf.get("mcpServers",[])
        mcpc = MCPClient(model=self.model)
        mcpc.config = mcp_list
        mcpc.ask(self.ask)
        return mcpc.run()

    @web.context
    @transaction
    @log
    def run(self):
        """ Agentのタスク実行と経過情報を永続化する
        """
        messages = self.work()
        self.messages = messages
        task = Task() if self.id is None else Task.query.filter_by(id=self.id).first()
        task.user_id = current_user.id
        task.messages = messages
        db.session.add(task)
        db.session.flush()
        return task.to_dict()