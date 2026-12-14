# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, Response, request, stream_with_context

# 自製モジュール
from ap import *
from src.init.mcp import * 
from src.service.chat import OllamaChat

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")

@bp.route("stream", methods=["POST"])
@login_required
def stream():
    data = request.get_json()
    print(data)
    messages = data.get("messages", [])
    id       = data.get("id", None)
    if id:
        messages.append({"role":"system","content":"日本語で回答してください。"})
    client = OllamaChat(model="qwen3:8b")
    client.finish = client.save
    return Response(
        stream_with_context(client.chat_stream(id=id,messages=messages)),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no"
        }
    )

@bp.route("title", methods=["POST"])
@login_required
@transaction
def title():
    data = request.get_json()
    messages = data.get("messages", [])
    id       = data.get("id", None)
    if id:
        messages.append({"role":"system","content":"日本語で回答してください。"})
    ch = Chat.query.filter_by(id=id,user_id=current_user.id).first()
    client = OllamaChat(model="qwen3:8b")
    messages.append({"role":"user","content":"これまでの会話を要約し、必ず２０文字以内のタイトルだけを回答してください。"})
    response = client.chat_normarl(messages=messages)
    result = {}
    if response.get("content",None) and ch:
        ch.name = response["content"]
        db.session.add(ch)
        db.session.flush()
        result = ch.to_dict()
    return jsonify(result)

@bp.route("index", methods=["GET"])
@login_required
def index():
    lst = Chat.to_dict_list(Chat.query.filter_by(user_id=current_user.id).all())
    return jsonify([{k:v for k,v in d.items() if k !="messages"} for d in lst])

@bp.route("search", methods=["POST"])
@login_required
def search():
    data = request.get_json()
    words = data.get("words","").replace("　"," ").split(" ")
    print(words)
    lst = Chat.query.filter_by(user_id=current_user.id).all()
    target = Chat.to_dict_list([c for c in lst if any([w for w in words if w in (c.name or "")]) or any([w for w in words if w in (json.dumps(c.messages,ensure_ascii=False) or "")])])
    return jsonify([{k:v for k,v in d.items() if k !="messages"} for d in target])

@bp.route("history/<chat_id>", methods=["GET"])
@login_required
def history(chat_id):
    return render_template(f"{NAME}/history.html", title="CHAT", id = None if chat_id == "new" else chat_id)

@bp.route("read/<chat_id>", methods=["GET"])
@login_required
def read(chat_id):
    return jsonify(Chat.query.filter_by(id=chat_id).first().to_dict())

@bp.route("update", methods=["POST"])
@login_required
@transaction
def update():
    data = request.get_json()
    id   = data.get("id",None)
    obj  = None
    try:
        obj = Chat.query.filter_by(id=id,user_id=current_user.id).first()
        if obj:
            for k,v in data.items():
                if k != "id" and not k.startswith("_"):
                    setattr(obj,k,v)
            db.session.add(obj)
            db.session.flush()
    except Exception as e:
        print(e)
    return jsonify(obj.to_dict() if obj else {})

@bp.route("delete", methods=["POST"])
@login_required
@transaction
def delete():
    data = request.get_json()
    id = data.get("id",None)
    try:
        task = Chat.query.filter_by(id=id,user_id=current_user.id).first()
        if task:
            db.session.delete(task)
            message = {"message":"削除が成功しました。","result":True}
        else:
            message = {"message":"削除が失敗しました。","result":False}
    except Exception as e:
        print(e)
        message = {"message":"削除が失敗しました。","result":False}
    return jsonify(message)
