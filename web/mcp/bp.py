
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, render_template

# 自製モジュール
from ap import *
from src.service.mcp import *

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")


@bp.route("index", methods=["GET"])
@login_required
def index():
    return jsonify({"message":"ok"})

@bp.route("control", methods=["GET"])
@login_required
def control():
    return render_template(f"{NAME}/control.html")

@bp.route("create", methods=["POST"])
@login_required
def create():
    data = request.form
    ask = data.get("question",None)
    if ask:
        return jsonify({"message":mcp_ask(ask=ask)})
    else:
        return jsonify({"error":"MCPサーバの作成に失敗しました。"})

@bp.route("read/<task_id>", methods=["GET"])
@login_required
def read(task_id):
    return jsonify({"message":Task.query.filter_by(id=task_id).first().to_dict()})

@bp.route("update", methods=["POST"])
@login_required
def update():
    return jsonify({"message":"ok"})

@bp.route("delete", methods=["POST"])
@login_required
def delete():
    return jsonify({"message":"ok"})

