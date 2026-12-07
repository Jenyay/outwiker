"""Tests for the tables parsing of the wiki parser."""

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_table_1(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
|| border=1
|| Ячейка 1 ||Ячейка 2 || Ячейка 3||
||Ячейка 4||Ячейка 5||Ячейка 6||
"""

    result = """бла-бла-бла
<table border=1><tr><td align="center">Ячейка 1</td><td align="left">Ячейка 2</td><td align="right">Ячейка 3</td></tr><tr><td>Ячейка 4</td><td>Ячейка 5</td><td>Ячейка 6</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_2(wiki_parser: Parser) -> None:
    text = """|| border=1
|| '''Синтаксис''' || '''Результат''' || '''Комментарий''' ||
||[@http://example.com@]||http://example.com||Ссылка на адрес в интернете||
||[@[[http://example.com]]@]||[[http://example.com]]||Ссылка на адрес в интернете||
||[@[[Пример ссылки -> http://example.com]]@]||[[Пример ссылки -> http://example.com]]||Ссылка на адрес в интернете с заданным текстом||
||[@[[http://example.com | Пример ссылки]]@]||[[http://example.com | Пример ссылки]]||Ссылка на адрес в интернете с заданным текстом||
"""

    result = f'''<table border=1><tr><td align="center"><b>Синтаксис</b></td><td align="center"><b>Результат</b></td><td align="center"><b>Комментарий</b></td></tr><tr><td><pre>http://example.com</pre></td><td><a class="{css.CSS_WIKI}" href="http://example.com">http://example.com</a></td><td>Ссылка на адрес в интернете</td></tr><tr><td><pre>[[http://example.com]]</pre></td><td><a class="{css.CSS_WIKI}" href="http://example.com">http://example.com</a></td><td>Ссылка на адрес в интернете</td></tr><tr><td><pre>[[Пример ссылки -&gt; http://example.com]]</pre></td><td><a class="{css.CSS_WIKI}" href="http://example.com">Пример ссылки</a></td><td>Ссылка на адрес в интернете с заданным текстом</td></tr><tr><td><pre>[[http://example.com | Пример ссылки]]</pre></td><td><a class="{css.CSS_WIKI}" href="http://example.com">Пример ссылки</a></td><td>Ссылка на адрес в интернете с заданным текстом</td></tr></table>'''

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_3(wiki_parser: Parser) -> None:
    text = """||border=1 width=350
||left aligned \\
sdfsdf || centered || right aligned||
||left aligned [[<<]] dsfsdf || centered || right aligned||
||left aligned [[&lt;&lt;]] dsfsdf || centered || right aligned||
||left aligned [[<<]][[<<]] sdfsdfsdf || centered || right aligned||
"""

    result = """<table border=1 width=350><tr><td align="left">left aligned sdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/><br/> sdfsdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_4(wiki_parser: Parser) -> None:
    text = """||border=1 width=350
||left aligned \\
sdfsdf || centered || right aligned||
||left aligned [[<<]] dsfsdf || centered || right aligned||
||left aligned [[&lt;&lt;]] dsfsdf || centered || right aligned||
||left aligned [[<<]][[<<]] sdfsdfsdf || centered || right aligned||

Бла-бла-бла

||border=1 width=350
||left aligned \\
sdfsdf || centered || right aligned||
||left aligned [[<<]] dsfsdf || centered || right aligned||
||left aligned [[&lt;&lt;]] dsfsdf || centered || right aligned||
||left aligned [[<<]][[<<]] sdfsdfsdf || centered || right aligned||
"""

    result = """<table border=1 width=350><tr><td align="left">left aligned sdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/><br/> sdfsdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr></table>
Бла-бла-бла

<table border=1 width=350><tr><td align="left">left aligned sdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/> dsfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr><tr><td align="left">left aligned <br/><br/> sdfsdfsdf</td><td align="center">centered</td><td align="right">right aligned</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_5(wiki_parser: Parser) -> None:
    text = """||border=1
||x01\\
||"""

    result = """<table border=1><tr><td>x01</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result


def test_table_6(wiki_parser: Parser) -> None:
    text = """||border=1
||x01\\
    ||"""

    result = """<table border=1><tr><td align="left">x01</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_7(wiki_parser: Parser) -> None:
    """
    This example differs from the previous one by the tricky unicode spaces
    in the table.
    """
    text = """||border=1
||x01\\
    ||"""

    result = """<table border=1><tr><td>x01</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_8(wiki_parser: Parser) -> None:
    text = """||border=1
||x01\\
    \\
    \\
    ||"""

    result = """<table border=1><tr><td align="left">x01</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_tab(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
|| border=1
|| Ячейка 1 ||Ячейка 2 || Ячейка 3||
||Ячейка 4||\\t||Ячейка 6||
"""

    result = """бла-бла-бла
<table border=1><tr><td align="center">Ячейка 1</td><td align="left">Ячейка 2</td><td align="right">Ячейка 3</td></tr><tr><td>Ячейка 4</td><td>\\t</td><td>Ячейка 6</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_space_01(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
|| border=1
|| Ячейка 1 ||Ячейка 2 || Ячейка 3||
||Ячейка 4|| ||Ячейка 6||
"""

    result = """бла-бла-бла
<table border=1><tr><td align="center">Ячейка 1</td><td align="left">Ячейка 2</td><td align="right">Ячейка 3</td></tr><tr><td>Ячейка 4</td><td></td><td>Ячейка 6</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result


def test_table_space_02(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
|| border=1
|| Ячейка 1 ||Ячейка 2 || Ячейка 3||
||Ячейка 4||     ||Ячейка 6||
"""

    result = """бла-бла-бла
<table border=1><tr><td align="center">Ячейка 1</td><td align="left">Ячейка 2</td><td align="right">Ячейка 3</td></tr><tr><td>Ячейка 4</td><td></td><td>Ячейка 6</td></tr></table>"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_table_quote(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
|| border=1
|| Ячейка 1 ||Ячейка 2 || Ячейка 3||
||Ячейка 4||[>Ячейка 5<]||Ячейка 6||
"""

    result = f'''бла-бла-бла
<table border=1><tr><td align="center">Ячейка 1</td><td align="left">Ячейка 2</td><td align="right">Ячейка 3</td></tr><tr><td>Ячейка 4</td><td><blockquote class="{css.CSS_WIKI}">Ячейка 5</blockquote></td><td>Ячейка 6</td></tr></table>'''

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)
