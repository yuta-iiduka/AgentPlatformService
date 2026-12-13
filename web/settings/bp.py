
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, render_template

# 自製モジュール
from ap import *

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")

@bp.route("index",methods=["GET"])
@login_required
def index():
    return render_template("settings/index.html",title="SETTINGS")

@bp.route("mcp/index",methods=["GET"])
@login_required
def mcp_index():
    return jsonify(MCPServer.info())


@bp.route("mcp/on/<mcp_id>")
@login_required
def mcp_on(mcp_id):
    id = int(mcp_id)
    mcpm = MCPManager()
    result = mcpm.start(id)
    return jsonify({"id":int(id),"result":result})

@bp.route("mcp/off/<mcp_id>")
@login_required
def mcp_off(mcp_id):
    id = int(mcp_id)
    mcpm = MCPManager()
    result = mcpm.stop(id)
    return jsonify({"id":id,"result":result})

@bp.route("server/off",methods=["POST"])
@login_required
def server_off():
    result = False
    try:
        stop()
        result = True
    except Exception as e:
        result = False
    return jsonify({"result":result})
