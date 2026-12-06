# 標準ライブラリ
import json

# 外部ライブラリ
import ollama

# 自製ライブラリ
from ap import *

class OllamaChat:

    def __init__(self, model:str="qwen3:8b"):
        self.model  = model
        self.finish = None
        self.messages = []

    def emit(self,event:str, **kwargs):
        data = json.dumps({
            "type": event,
            **kwargs
        },ensure_ascii=False)
        return f"data: {data}\n\n"

    def chat_stream(self,messages:list,id:int=None):
        self.messages = messages
        try:
            content = ""
            stream = ollama.chat(
                model=self.model,
                messages=messages,
                stream=True,
            )

            # 逐次結果
            for chunk in stream:
                text = chunk.message.content
                if text:
                    content += text
                    yield self.emit("content",content=text)

            self.messages.append({"role":"agent","content":content})
            if callable(self.finish):
                self.finish(self.messages,id)
            # 最終結果
            yield self.emit("done",content=content)
        except Exception as e:
            print(e)
            yield self.emit("error",message=str(e))

    # 通常のチャット
    def chat_normarl(self, messages: list) -> dict:
        try:
            response = ollama.chat(
                model=self.model,
                messages=messages,
                stream=False
            )
            return {"type": "done","content": response.message.content}

        except Exception as e:
            print(e)
            return {"type": "error","message": str(e)}

    @web.context
    @transaction
    def save(self, messages:list=None, id:int=None):
        c = Chat.query.filter_by(id=id).first() if id else Chat()
        c.messages = messages
        c.user_id  = current_user.id
        db.session.add(c)

        # コミット前にオブジェクトにIDを反映
        db.session.flush()
        print("c.id",c.id)
        web.socketio.emit("info",{"current_chat_id":c.id},to=f"private-{current_user.id}")
        

