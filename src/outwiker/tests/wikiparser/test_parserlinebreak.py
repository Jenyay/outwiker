"""Tests for the line breaks parsing of the wiki parser."""

import pytest

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.mark.parametrize(
    "text",
    [
        "Строка 1[[<<]]Строка 2",
        "Строка 1[[&lt;&lt;]]Строка 2",
    ],
)
def test_line_break_1_2(wiki_parser: Parser, text: str) -> None:
    result_right = "Строка 1<br/>Строка 2"
    result = wiki_parser.toHtml(text)

    assert result == result_right, result


def test_line_break_3(wiki_parser: Parser) -> None:
    text = "Строка 1\\\nСтрока 2"
    result_right = "Строка 1Строка 2"
    result = wiki_parser.toHtml(text)

    assert result == result_right, result


def test_line_break_4(wiki_parser: Parser) -> None:
    text = r"""# Первый элемент списка.
# Второй элемент списка [[<<]]Вторая строка второго элемента списка.
# Третий элемент списка [[<<]][[<<]] Вторая строка третьего элемента списка после двух отступов.
# Четвертый элемент списка."""

    result_right = f"""<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Первый элемент списка.</li><li class="{css.CSS_WIKI}">Второй элемент списка <br/>Вторая строка второго элемента списка.</li><li class="{css.CSS_WIKI}">Третий элемент списка <br/><br/> Вторая строка третьего элемента списка после двух отступов.</li><li class="{css.CSS_WIKI}">Четвертый элемент списка.</li></ol>"""
    result = wiki_parser.toHtml(text)

    assert result == result_right, result


def test_line_break_5(wiki_parser: Parser) -> None:
    text = r"""|| border=1
||Первая строка||
||Вторая строка [[<<]]продолжение второй строки||
||Третья строка [[<<]][[<<]] Продолжение третьей строки ||
||Четвертая \
строка ||"""

    result_right = r"""<table border=1><tr><td>Первая строка</td></tr><tr><td>Вторая строка <br/>продолжение второй строки</td></tr><tr><td align="left">Третья строка <br/><br/> Продолжение третьей строки</td></tr><tr><td align="left">Четвертая строка</td></tr></table>"""
    result = wiki_parser.toHtml(text)

    assert result == result_right, result


def test_line_break_6(wiki_parser: Parser) -> None:
    text = "Строка 1\\r\nСтрока 2"
    result_right = "Строка 1\\r\nСтрока 2"
    result = wiki_parser.toHtml(text)

    assert result == result_right, result
