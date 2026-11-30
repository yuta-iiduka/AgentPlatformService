import pyfiglet

class Logo:

    @classmethod
    def figlet_format(cls,text="LOGO",font="big"):
        return pyfiglet.figlet_format(text, font)

    @classmethod
    def big(cls, text="LOGO"):
        print(cls.figlet_format(text, font="big"))

    @classmethod
    def standard(cls, text="LOGO"):
        print(cls.figlet_format(text, font="standard"))

    @classmethod
    def slant(cls, text="LOGO"):
        print(cls.figlet_format(text, font="slant"))

    @classmethod
    def banner(cls, text="LOGO"):
        print(cls.figlet_format(text, font="banner"))
