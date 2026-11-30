
# 標準ライブラリ

# 外部ライブラリ
from flask import Blueprint, render_template

# 自製モジュール
from ap import *

NAME = CurrentInfo.dir_name(__file__)
bp = Blueprint(NAME, __name__, url_prefix=f"/{NAME}")

@bp.route("/",methods=["GET"])
@log
def home():
    return render_template("home/home.html")