
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, render_template

# 自製モジュール
from ap import *
from src.service.agent import *
from src.service.chat  import *

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")

@bp.route("create", methods=["POST"])
@login_required
def create():
    data = request.get_json()
    id   = data.get("id",None)
    messages  = data.get("messages",None)
    if id is None and messages:
        messages.append({"role":"system","content":"日本語で回答してください。"})
    if messages:
        agent = Agent(messages=messages,id=id,model="qwen3:8b")
        return jsonify(agent.run(elicitation_manager=elicitation_manager))
    else:
        return jsonify({"error":"MCPサーバの作成に失敗しました。"})

@bp.route("title", methods=["POST"])
@login_required
@transaction
def title():
    data = request.get_json()
    messages = data.get("messages", [])
    id       = data.get("id", None)
    task = Task.query.filter_by(id=id,user_id=current_user.id).first()
    client = OllamaChat(model="qwen3:8b")
    messages.append({"role":"user","content":"これまでの会話を要約し、必ず２０文字以内のタイトルだけを回答してください。"})
    response = client.chat_normarl(messages=messages)
    result = {}
    if response.get("content",None) and task:
        task.name = response["content"]
        db.session.add(task)
        db.session.flush()
        result = task.to_dict()
    return jsonify(result)

@bp.route("index", methods=["GET"])
@login_required
def index():
    lst = Task.to_dict_list(Task.query.filter_by(user_id=current_user.id).all())
    return jsonify([{k:v for k,v in d.items() if k !="messages"} for d in lst])

@bp.route("search", methods=["POST"])
@login_required
def search():
    data = request.get_json()
    words = data.get("words","").replace("　"," ").split(" ")
    print(words)
    lst = Task.query.filter_by(user_id=current_user.id).all()
    target = Task.to_dict_list([c for c in lst if any([w for w in words if w in (c.name or "")]) or any([w for w in words if w in (json.dumps(c.messages,ensure_ascii=False) or "")])])
    return jsonify([{k:v for k,v in d.items() if k !="messages"} for d in target])

@bp.route("history/<task_id>", methods=["GET"])
@login_required
def history(task_id):
    return render_template(f"{NAME}/history.html", title="TASK", id = None if task_id == "new" else task_id)

@bp.route("read/<task_id>", methods=["GET"])
@login_required
def read(task_id):
    return jsonify(Task.query.filter_by(id=task_id).first().to_dict())

@bp.route("update", methods=["POST"])
@login_required
@transaction
def update():
    data = request.get_json()
    id   = data.get("id",None)
    obj  = None
    try:
        obj = Task.query.filter_by(id=id,user_id=current_user.id).first()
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
        task = Task.query.filter_by(id=id,user_id=current_user.id).first()
        if task:
            db.session.delete(task)
            message = {"message":"削除が成功しました。","result":True}
        else:
            message = {"message":"削除が失敗しました。","result":False}
    except Exception as e:
        print(e)
        message = {"message":"削除が失敗しました。","result":False}
    return jsonify(message)

@web.socketio.event
def elicitation_response(data):
    print(data)
    request_id = data.get("id")
    success = elicitation_manager.answer(request_id, data)
    web.private("elicitation_received", {
        "id": request_id,
        "success": success,
    })
