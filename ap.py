""" Agent Platform Service
"""

# 標準ライブラリ

# 外部ライブラリ
from flask          import Blueprint, render_template, jsonify, request, session, flash, redirect, url_for
from flask_login    import login_user, logout_user, login_required, current_user
from flask_socketio import join_room, leave_room, emit

# 自製モジュール
from src.common.logger import logger, log, make_logger
from src.common.logo   import Logo
from src.common.util   import *
from src.common.file   import *
from src.init.config   import Config
from src.init.web      import *
from src.init.mcp      import *

conf = Config("etc/config")
settings = ddd(conf.file.settings.data)
constant = ddd(conf.file.constant.data)
messages = ddd(conf.file.messages.data)

web = WebServer(__name__)

def create_web():
    """ webを構築
    ```
        web.app.run()
    ```
    """
    web.app.config = {**web.app.config, **settings.web.config}
    web.load_blueprint("web")
    print("[ENDPOINTS]", web.endpoints)
    print("[WEBSOCKET]", web.websockets)
    web.init_app()

    login_manager = web.login_manager
    login_manager.login_view = "auth.login"
    login_manager.login_message = ""
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.filter_by(id=user_id).first()

    app = web.app
    @app.context_processor
    def inject_const():
        return {"settings":settings,"constant":constant,"messages":messages, "endpoints":web.endpoints, "websockets":web.websockets}

    # Homeのみ初期化
    from web.home.bp import home
    @app.route("/",methods=["GET"])
    @login_required
    def guest():
        return redirect(url_for("home.home"))
    
    return web

def get_app():
    if WebServer._instance is not None:
        return WebServer._instance.app
    else:
        return create_web().app

def create_celery():
    """ celeryを構築
    ```
        ws.celery.Worker(loglevel="INFO",pool="solo").start()
    ```
    """
    global web
    web = WebServer(__name__)
    web.app.config = settings.web.config
    web.load_blueprint("web")
    web.load_source("src")
    return web

if __name__ == "__main__":
    # ロゴの表示
    Logo.big("Agent Platform")    
    print(settings,constant,messages)
    ws = create_web()
    ws.socketio.run(ws.app, settings.web.host, settings.web.port)