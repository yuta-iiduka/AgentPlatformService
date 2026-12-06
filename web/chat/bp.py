
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, Response, request, stream_with_context

# 自製モジュール
from ap import *
from src.init.mcp import * 
from src.service.chat import OllamaChat

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")

@bp.route("chat/stream", methods=["POST"])
@login_required
def chat_stream():
    data = request.get_json()
    print(data)
    messages = data.get("messages", [])
    id       = data.get("id", None)
    if id:
        messages.append({"role":"system","content":"日本語で回答してください。"})
    client = OllamaChat()
    client.finish = client.save
    return Response(
        stream_with_context(client.chat_stream(id=id,messages=messages)),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )
