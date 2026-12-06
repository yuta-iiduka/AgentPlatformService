import json
import ollama

class OllamaChat:

    def __init__(self, model:str="qwen3:8b"):
        self.model = model

    def emit(self,event:str, **kwargs):
        data = json.dumps({
            "type": event,
            **kwargs
        },ensure_ascii=False)
        return f"data: {data}\n\n"

    def chat_stream(self,messages:list):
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
        