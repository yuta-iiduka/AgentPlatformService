# MCP作成時のプロンプト
# 

# 標準ライブラリ
import time
# 外部ライブラリ
import pyautogui
from PIL import ImageGrab
import numpy as np

# 自製モジュール
from src.common.util import *
from src.common.file import *
from src.init.mcp import *

# MCP Server （FastMCPベースのオブジェクト）
mcp = MCPServer("Windows GUI操作を代行するMCPサーバーの実装")
mcp.genre = "GUI-Automation"

# MCP Value (特に必要なければ何も定義しなくてよい)


# MCP Server Tools

@mcp.instance.tool
def move_mouse(x, y):
    """
    マウスを指定座標に移動
    """
    pyautogui.moveTo(x, y)

@mcp.instance.tool
def click_mouse(x, y):
    """
    指定座標をクリック
    """
    pyautogui.click(x, y)

@mcp.instance.tool
def type_text(text):
    """
    指定テキストを入力
    """
    pyautogui.typewrite(text)

@mcp.instance.tool
def find_on_screen(template):
    """
    スクリーンショットからテンプレートを検出
    """
    try:
        screenshot = ImageGrab.grab()
        template_img = Image.open(template)
        result = screenshot.convert('L').point(lambda x: 0 if x < 200 else 255, mode='1')
        template_img = template_img.convert('L').point(lambda x: 0 if x < 200 else 255, mode='1')
        result = np.array(result)
        template_img = np.array(template_img)
        
        # テンプレートマッチング
        result = np.sum(result * template_img, axis=2)
        result = np.max(result, axis=1)
        
        # マッチ位置取得
        for i in range(result.shape[0]-template_img.shape[0]):
            for j in range(result.shape[1]-template_img.shape[1]):
                if result[i:i+template_img.shape[0], j:j+template_img.shape[1]].sum() > 10000:
                    return (j, i)
        return None
    except:
        return None


if __name__ == "__main__":
    mcp.run()