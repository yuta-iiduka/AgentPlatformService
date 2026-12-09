
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, render_template

# 自製モジュール
from ap import *
from src.service.agent import *

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")


@bp.route("index", methods=["GET"])
@login_required
def index():
    return jsonify(Task.to_dict_list(Task.query.filter_by(user_id=current_user.id).all()))

@bp.route("history/<task_id>", methods=["GET"])
@login_required
def history(task_id):
    return render_template(f"{NAME}/history.html", title="TASK", id = None if task_id == "new" else task_id)

@bp.route("create", methods=["POST"])
@login_required
def create():
    data = request.get_json()
    id   = data.get("id",None)
    ask  = data.get("ask",None)
    if ask:
        agent = Agent(ask=ask,id=id,model="qwen3:8b")
        return jsonify(agent.run(elicitation_manager=elicitation_manager))
    else:
        return jsonify({"error":"MCPサーバの作成に失敗しました。"})


@bp.route("read/<task_id>", methods=["GET"])
@login_required
def read(task_id):
    return jsonify(Task.query.filter_by(id=task_id).first().to_dict())

@bp.route("update", methods=["POST"])
@login_required
def update():
    return jsonify({"message":"ok"})

@bp.route("delete", methods=["POST"])
@login_required
def delete():
    return jsonify({"message":"ok"})

@web.socketio.event
def elicitation_response(data):
    print(data)
    request_id = data.get("id")
    success = elicitation_manager.answer(request_id, data)
    web.private("elicitation_received", {
        "id": request_id,
        "success": success,
    })
