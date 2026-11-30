
from src.common.file import *
from src.common.util import *

class Config:

    def __init__(self, dir_path:str=None, extend:str=".json"):
        """
        ### Outlines:
            設定ファイル読み込みクラス
        ### Args:
            dir_path (str): config directory path
            extend   (str): config file extend
        ```
            conf = Config("etc/config")
        ```
        """
        self.file     = ddd()
        self.dir_path = dir_path
        self.extend   = extend
        if dir_path and extend:
            self.load(dir_path=dir_path)

    def load(self, dir_path:str="ect/config", extend:str=".json"):
        dd = DirData(dir_path)
        for fp, fn in dd.files.items():
            if extend in fn:
                self.file[fn.replace(extend,"")] = JsonData(fp)

