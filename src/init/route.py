from src.common.file     import *
from src.common.util     import *
from src.common.template import TemplateFile

TEMP_PATH   = "assets/templates"
BP_TEMPLATE = "bp.txt"

def pathway(route:str="route", mode:str="create"):
    # JS, CSS, HTML, PYTHON の操作
    result = True
    try:
        folder(f"web/{route}", mode)
        folder(f"static/js/{route}", mode)
        folder(f"static/css/{route}", mode)
        folder(f"static/img/{route}", mode)
        folder(f"templates/{route}", mode)
        touch(f"web/{route}/bp.py", mode)
    except Exception as e:
        print(e)
        result = False

    return result

def touch(route:str, mode:str="create") -> bool:
    tf = TemplateFile(TEMP_PATH)
    if mode == "create":
        tf.draw(BP_TEMPLATE)
        return tf.create(route)
    elif mode == "delete":
        return tf.delete(route)

def folder(route:str, mode:str="create") -> bool:
    dd = DirData(route)
    if mode == "create":
        return dd.create()
    elif mode == "delete":
        return dd.delete()

if __name__ == "__main__":
    """ 
    py -m src.init.route name create
    py -m src.init.route name delete
    """

    sysargs = SysArgs("ROUTING")
    sysargs.add_argument("route_name", help="route_name")
    sysargs.add_argument("mode", help="mode")
    result = sysargs.parse()
    if pathway(result.route_name, result.mode):
        print(f"Success {result.mode} [{result.route_name}].")
    else:
        print(f"Failed {result.mode} [{result.route_name}].")



