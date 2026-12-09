
from pyparsing import Regex


class LineJoinFactory:
    @staticmethod
    def make(parser):
        return LineJoinToken().getToken()


class LineJoinToken:
    """
    Токен для горизонтальной линии
    """

    def getToken(self):
        token = Regex(r"\\\n")
        token = token.set_parse_action(lambda s, l, t: "")("linejoin")
        return token
