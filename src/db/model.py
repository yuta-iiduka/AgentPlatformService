# 標準ライブラリのインポート
from functools import wraps
import datetime, inspect, sys, json, ast, uuid, decimal, enum

# 外部ライブラリ
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import or_, and_, func
from sqlalchemy.types import TypeDecorator, Text
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

# デコレータの初期化
def transaction(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            db.session.begin(True)
            result = func(*args, **kwargs)
            db.session.commit()
            return result
            
        except Exception as e:
            db.session.rollback()
            raise e
    return wrapper

class JsonText(TypeDecorator):
    impl = Text
    cache_ok = True
    def process_bind_param(self, value, dialect):
        """Python → SQLite"""
        if value is None:
            return None
        return json.dumps(value, ensure_ascii=False)
    
    def process_result_value(self, value, dialect):
        """SQLite → Python"""
        if value is None: return None
        return json.loads(value)
    
class Models():
    """ Modelの複数管理クラス
    ```
    m = Models()
    print(m.index)
    for k, v in m.info.items():
        print(k,v)
    ```
    """

    @property
    def index(self):
        mdls = inspect.getmembers( sys.modules[__name__], inspect.isclass)
        return {name:cls for name, cls in mdls if hasattr(cls,"__tablename__")}

    @property
    def info(self):
        tmp = {}
        for model_name, model_class in self.index.items():
            tmp[model_name] = {
                "class": model_class,
                "name": model_name,
                "tablename": model_class.__tablename__,
                "columns": self.columns(model_class),
                "primary_keys": self.primary_keys(model_class),
                "types": self.types(model_class),
            }
        return tmp

    def primary_keys(self, model):
        return [key.name for key in model.__table__.primary_key.columns]

    def columns(self, model):
        return [col.name for col in model.__table__.columns]

    def types(self, model):
        return {col.name: col.type.__str__() for col in model.__table__.columns}

class CRUD():
    def __init__(self,model):
        self.model = model

    def create(self,data) -> object | None:
        obj = None
        try:
            obj = self.model.__class__()
            db.session.add(obj)
            db.session.flush()
        except Exception as e:
            print(e)
        return obj

    def index(self, option) -> list:
        obj = []
        try:
            obj = self.model.__class__.query.filter_by(**option).all()
        except Exception as e:
            print(e)
        return obj

    def read(self, option) -> object | None:
        obj = None
        try:
            obj = self.model.__class__.query.filter_by(**option).first()
        except Exception as e:
            print(e)
        return obj

    def update(self, data) -> object | None:
        obj = None
        try:
            id = data.get("id")
            if id:
                obj = self.model.__class__().query.filter_by(id=id).first()
                for k,v in data.items():
                    if k != "id" and not k.startswith("_"):
                        setattr(obj,k,v)
                db.session.add(obj)
                db.session.flush()
        except Exception as e:
            print(e)
        return obj

    def delete(self, data) -> bool:
        obj = None
        result = True
        try:
            id = data.get("id")
            if id:
                obj = self.model.__class__().query.filter_by(id=id).first()
                db.session.delete(obj)
                obj = None
        except Exception as e:
            print(e)
            result = False
        return result

class BaseColumn(object):
    id         = db.Column(db.Integer,  primary_key=True)
    status     = db.Column(db.Integer,  default=0)
    created_at = db.Column(db.DateTime, default=datetime.datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.datetime.now, onupdate=datetime.datetime.now)
    deleted_at = db.Column(db.DateTime, default=None)

    @classmethod
    def max_id(cls):
        id = db.session.query(func.max(cls.id)).scalar()
        return id if id is not None else 0

    @classmethod
    def to_dict_list(cls, model_list):
        return [obj.to_dict() for obj in model_list]

    def to_dict(
        self,
        include_relationships=False,
        backref=False,
        exclude_none=False,
    ):
        def serialize(value):
            """あらゆる型をJSON化可能な形に変換する"""

            if value is None:
                return None

            # datetime系
            if isinstance(value, (datetime.datetime, datetime.date, datetime.time)):
                return value.isoformat()

            # Decimal
            if isinstance(value, decimal.Decimal):
                return float(value)

            # UUID
            if isinstance(value, uuid.UUID):
                return str(value)

            # Enum
            if isinstance(value, enum.Enum):
                return value.value

            # list / tuple / set
            if isinstance(value, (list, tuple, set)):
                return [serialize(v) for v in value]

            # dict (JSONカラム含む)
            if isinstance(value, dict):
                return {k: serialize(v) for k, v in value.items()}

            # SQLAlchemyモデル（リレーション用）
            if isinstance(value.__class__, db.Model.__class__):
                return value.to_dict(include_relationships=backref)

            return value

        result = {}

        # カラム
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            serialized = serialize(value)

            if exclude_none and serialized is None:
                continue

            result[column.name] = serialized

        # リレーション
        if include_relationships:
            for relation in self.__mapper__.relationships:
                value = getattr(self, relation.key)

                if value is None:
                    result[relation.key] = None
                elif relation.uselist:
                    result[relation.key] = [
                        item.to_dict(backref=True)
                        for item in value
                    ]
                else:
                    result[relation.key] = value.to_dict(backref=True)

        return result

    def uuid(self):
        return str(uuid.uuid4())

class User(db.Model,UserMixin,BaseColumn):
    """ userテーブル
    """
    __tablename__ = "user"
    __bind_key__  = "server"
    name      = db.Column(db.String(64), nullable=True)
    email     = db.Column(db.String(64), nullable=False)
    password_ = db.Column("password", db.String(64), nullable=False ,default="")
    role      = db.Column(db.Integer, default=0)
    group     = db.Column(db.Integer, default=0)
    auth      = db.Column(db.Integer, default=0)
    icon      = db.Column(db.Text,    default="")

    @property
    def password(self):
        # raise AttributeError("読み取り不可")
        return "********"
    
    @password.setter
    def password(self,password):
        self.password_ = generate_password_hash(password)
        
    def verify_password(self, password):
        return check_password_hash(self.password_, password)
        
    def is_duplicate_name(self):
        return User.query.filter_by(name=self.name).first() is not None

    def is_duplicate_email(self):
        return User.query.filter_by(name=self.email).first() is not None

class Task(db.Model, BaseColumn):
    __tablename__ = "task"
    __bind_key__  = "server"

    id         = db.Column(db.String(120), default=BaseColumn.uuid, primary_key=True)
    user_id    = db.Column(db.Integer)
    messages   = db.Column(JsonText(), nullable=False)
    name       = db.Column(db.String(256), default="")

class Chat(db.Model, BaseColumn):
    __tablename__ = "chat"
    __bind_key__  = "server"

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer)
    messages   = db.Column(JsonText(), nullable=False)
    name       = db.Column(db.String(256), default="")


if __name__ =="__main__":
    print(CRUD.MODE.CREATE.value)
