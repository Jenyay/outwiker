
import re

from pyparsing import Regex


class AlignFactory:
    @staticmethod
    def make(parser):
        return AlignToken(parser).getToken()


class AlignToken:
    """
    Токен для выравнивания
    """

    def __init__(self, parser):
        self.parser = parser

    def _alignText(self, s, l, t):
        return '<div align="{align}">{text}</div>{end}'.format(
            align=t["align"].lower(),
            text=self.parser.parseWikiMarkup(t["text"]),
            end=t["end"],
        )

    def getToken(self):
        start = Regex("%\\s*(?P<align>left|right|center|justify)\\s*%", re.IGNORECASE | re.UNICODE)

        text = Regex(
            r"""(?P<text>
        .*?
        (\(:\s*(?P<name>\w+).*?:\)
        (.*?                           # Контент между (:name:) и (:nameend:)
        \(:\s*(?P=name)end\s*:\))?.*?)*?)
        (?P<end>(\n\n)|\Z)""",
            re.MULTILINE | re.DOTALL | re.IGNORECASE | re.UNICODE | re.VERBOSE,
        )

        alignText = start + text
        alignText.set_parse_action(self._alignText)
        alignText = alignText("alignment")

        return alignText
