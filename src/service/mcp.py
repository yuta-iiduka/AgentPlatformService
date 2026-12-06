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
