# 標準ライブラリ
import functools, importlib

# 外部ライブラリ
from flask import Flask
from flask_wtf.csrf import CSRFProtect
from flask_migrate  import Migrate
from flask_login    import LoginManager, current_user
from flask_socketio import SocketIO
import redis, celery

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.job.task import *     # aps
from src.db.model import *     # db

class WebServer:

    _instance    = None
    _initialized = False
    redis_host = "127.0.0.1"
    redis_port = 6379
    task_index_ws = 0
    task_index_broker = 1
    task_index_backend = 2
    timeout = 10
    result_expires=3600

    blueprint_filename = "bp.py"

    @property
    def redis_url(self):
        return f"redis://{self.redis_host}:{self.redis_port}/"

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self, name:str=None, async_mode:str="threading"):
        if self._initialized: return
        if name is None: raise Exception(f"{self.__class__.__name__}の初期化に失敗しました。")
        self.name       = name
        self.async_mode = async_mode
        self.create_server()
        self._initialized = True 


    def create_server(self):
        self.db            = db
        self.aps           = aps        
        self.app           = Flask(self.name)
        self.login_manager = LoginManager(self.app)
        self.migrate       = Migrate(self.app, db)
        self.csrf          = CSRFProtect(self.app)
        self.socketio      = SocketIO(self.app, async_mode=self.async_mode)
        self.celery        = celery.Celery("tasks", broker=f"{self.redis_url}{self.task_index_broker}", backend= f"{self.redis_url}{self.task_index_backend}")
        self.redis         = redis.Redis(
            host                   = self.redis_host,
            port                   = self.redis_port,
            db                     = self.task_index_backend,
            socket_connect_timeout = self.timeout,
            socket_timeout         = self.timeout,
        )

    def context(self, func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            with self.app.app_context():
                return func(*args, **kwargs)
        return wrapper

    def init_app(self, app=None):
        if app is None:
            app = self.app
        self.db.init_app(app)
        self.aps.init_app(app)
        self.aps.start()
        self.celery.conf.update(
            result_expires=self.result_expires,
            redis_backend_expires=self.result_expires
        )
        return self

    def load_blueprint(self,dir_path:str="web"):
        dd = DirData(dir_path=dir_path)
        for m in dd.files.keys():
            if self.blueprint_filename in m:
                module = importlib.import_module(m.replace("/",".").replace(".py",""))
                if hasattr(module,"bp"):
                    self.app.register_blueprint(module.bp)

    def load_source(self, dir_path:str="src"):
        dd = DirData(dir_path=dir_path)
        for m in dd.files.keys():
            if ".py" in m and "__" not in m:
                importlib.import_module(m.replace("/",".").replace(".py",""))

    @property
    def endpoints(self):
        endpoint_info = ddd()
        # URL Route
        for rule in self.app.url_map.iter_rules():
            print(rule,rule.endpoint)
            endpoint_info[str(rule)] = str(rule.endpoint)

        return endpoint_info

    @property
    def websockets(self):
        return self.socketio.server.handlers

    def private(self, event, data):
        self.socketio.emit(event, data, to=f"private-{current_user.id}")

    def public(self, event, data):
        self.socketio.emit(event, data, to="public")