
from pyparsing import Regex


class TextFactory:
    @staticmethod
    def make(parser):
        return TextToken().getToken()


class TextToken:
    """
    Токен для обычного текста
    """

    def getToken(self):
        textRegex = r"(?:(?:\w-\w)|\w)+"
        token = Regex(textRegex)("text")
        # token.leave_whitespace()
        token.ignore_whitespace()
        return token
