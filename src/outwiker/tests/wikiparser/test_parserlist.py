"""Tests for the lists parsing of the wiki parser."""

import pytest

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.tokenlist import CSS_STYLE_UNORDER_LIST
from outwiker.pages.wiki.parser.wikiparser import Parser

from .utils import get_styles_count


def test_unorder_list_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n* Строка 2\n* Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


@pytest.mark.parametrize(
    ("prefix", "other_css"),
    [
        ("[]", css.CSS_LIST_ITEM_EMPTY),
        ("[ ]", css.CSS_LIST_ITEM_TODO),
        ("[/]", css.CSS_LIST_ITEM_INCOMPLETE),
        ("[\\]", css.CSS_LIST_ITEM_INCOMPLETE),
        ("[x]", css.CSS_LIST_ITEM_COMPLETE),
        ("[X]", css.CSS_LIST_ITEM_COMPLETE),
        ("[*]", css.CSS_LIST_ITEM_STAR),
        ("[+]", css.CSS_LIST_ITEM_PLUS),
        ("[-]", css.CSS_LIST_ITEM_MINUS),
        ("[o]", css.CSS_LIST_ITEM_CIRCLE),
        ("[O]", css.CSS_LIST_ITEM_CIRCLE),
        ("[v]", css.CSS_LIST_ITEM_CHECK),
        ("[V]", css.CSS_LIST_ITEM_CHECK),
        ("[<]", css.CSS_LIST_ITEM_LT),
        ("[>]", css.CSS_LIST_ITEM_GT),
    ],
)
def test_unorder_classes(wiki_parser: Parser, prefix: str, other_css: str) -> None:
    text = f"бла-бла-бла \n\n* {prefix} Строка 1\nбла-бла-бла"
    result_expected = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI} {other_css}">Строка 1</li></ul>бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == result_expected, result
    assert get_styles_count(wiki_parser, other_css) == 1, (
        f"Style {other_css} not found in {wiki_parser.styleItems}"
    )
    assert get_styles_count(wiki_parser, CSS_STYLE_UNORDER_LIST) == 1


def test_unorder_list_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*'''Строка 1'''\n* ''Строка 2''\n* Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><b>Строка 1</b></li><li class="{css.CSS_WIKI}"><i>Строка 2</i></li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_unorder_list_multiline_no_spaces(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

*[{Строка 1}]
*[{Строка 2}]
*[{Строка 3}]
бла-бла-бла"""

    result = f"""бла-бла-бла

<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_unorder_list_multiline_spaces(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
* [{Строка 1}]
* [{Строка 2}]
* [{Строка 3}]
бла-бла-бла"""

    result = f"""бла-бла-бла
<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_unorder_multiline_list_4(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

* [{Строка 1


тест
}]
* [{блабла


''Строка 2''}]
* Строка 3
бла-бла-бла"""

    result = f"""бла-бла-бла

<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1


тест</li><li class="{css.CSS_WIKI}">блабла


<i>Строка 2</i></li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_unorder_list_multiline_format_01(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
* [{''Строка 1''}]
* [{[[https://jenyay.net]]

{-Строка 2-}
}]
* [{Строка 3}]
бла-бла-бла"""

    result = f"""бла-бла-бла
<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><i>Строка 1</i></li><li class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="https://jenyay.net">https://jenyay.net</a>

<strike>Строка 2</strike></li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_order_list_multiline_spaces(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
# [{Строка 1}]
# [{Строка 2}]
# [{Строка 3}]
бла-бла-бла"""

    result = f"""бла-бла-бла
<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_order_multiline_list_4(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

# [{Строка 1


тест
}]
# [{блабла


''Строка 2''}]
# Строка 3
бла-бла-бла"""

    result = f"""бла-бла-бла

<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1


тест</li><li class="{css.CSS_WIKI}">блабла


<i>Строка 2</i></li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_order_list_multiline_format_01(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
# [{''Строка 1''}]
# [{[[https://jenyay.net]]

{-Строка 2-}
}]
# [{Строка 3}]
бла-бла-бла"""

    result = f"""бла-бла-бла
<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><i>Строка 1</i></li><li class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="https://jenyay.net">https://jenyay.net</a>

<strike>Строка 2</strike></li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result


def test_unorder_list_strike(wiki_parser: Parser) -> None:
    text = """бла-бла-бла
*{-Строка 1-}
* {-Строка 2-}
* Строка 3
бла-бла-бла"""
    result = f"""бла-бла-бла
<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><strike>Строка 1</strike></li><li class="{css.CSS_WIKI}"><strike>Строка 2</strike></li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_order_list_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#Строка 1\n# Строка 2\n# Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_order_list_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#'''Строка 1'''\n# ''Строка 2''\n# Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><b>Строка 1</b></li><li class="{css.CSS_WIKI}"><i>Строка 2</i></li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_order_list_strike(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#{-Строка 1-}\n# {-Строка 2-}\n# Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}"><strike>Строка 1</strike></li><li class="{css.CSS_WIKI}"><strike>Строка 2</strike></li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_enclosure_unorder_list_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n* Строка 2\n** Вложенная строка 1\n**Вложенная строка 2\n* Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенная строка 1</li><li class="{css.CSS_WIKI}">Вложенная строка 2</li></ul><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_enclosure_order_list_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#Строка 1\n# Строка 2\n## Вложенная строка 1\n##Вложенная строка 2\n# Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенная строка 1</li><li class="{css.CSS_WIKI}">Вложенная строка 2</li></ol><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_enclosure_list_1(wiki_parser: Parser) -> None:
    text = """* Несортированный список. Элемент 1
* Несортированный список. Элемент 2
* Несортированный список. Элемент 3
## Вложенный сортированный список. Элемент 1
## Вложенный сортированный список. Элемент 2
## Вложенный сортированный список. Элемент 3
## Вложенный сортированный список. Элемент 4
*** Совсем вложенный сортированный список. Элемент 1
*** Совсем вложенный сортированный список. Элемент 2
## Вложенный сортированный список. Элемент 5
** Вложенный несортированный список. Элемент 1"""

    result = f'<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Несортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 3</li><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 3</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 4</li><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 2</li></ul><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 5</li></ol><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный несортированный список. Элемент 1</li></ul></ul>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_enclosure_list_2(wiki_parser: Parser) -> None:
    text = """* Строка 1
* Строка 2
** Строка 3
# Строка 4
# Строка 5
# Строка 6
# Строка 7"""

    result = f'<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ul></ul><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 4</li><li class="{css.CSS_WIKI}">Строка 5</li><li class="{css.CSS_WIKI}">Строка 6</li><li class="{css.CSS_WIKI}">Строка 7</li></ol>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_many_unorder_list_1(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

*Строка 1
* Строка 2


* Строка 3

бла-бла-бла"""
    result = f"""бла-бла-бла

<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li></ul>\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_many_order_list_1(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

#Строка 1
# Строка 2


# Строка 3

бла-бла-бла"""
    result = f"""бла-бла-бла

<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li></ol>\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_many_unorder_list_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n\n* Строка 2\n\n\n** Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li></ul>\n<ul class="{css.CSS_WIKI}"><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ul></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_many_order_list_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#Строка 1\n\n# Строка 2\n\n\n## Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li></ol>\n<ol class="{css.CSS_WIKI}"><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ol></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_many_list_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n#Строка 1\n\n# Строка 2\n\n\n** Строка 3\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li></ol>\n<ul class="{css.CSS_WIKI}"><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 3</li></ul></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_spaces_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n* Строка 2\n* Строка 3\n\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_spaces_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n* Строка 2\n* Строка 3\n\n\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_spaces_3(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n\n*Строка 1\n* Строка 2\n* Строка 3\n\n\n\nбла-бла-бла"
    result = f'бла-бла-бла \n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>\n\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_line_join_1(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

* Строка 1 \\
вторая строка
* Строка 2
* Строка 3
бла-бла-бла"""
    result = f'бла-бла-бла\n\n<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1 вторая строка</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ul>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_line_join_2(wiki_parser: Parser) -> None:
    text = """бла-бла-бла

# Строка 1 \\
вторая строка
# Строка 2
# Строка 3
бла-бла-бла"""
    result = f'бла-бла-бла\n\n<ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Строка 1 вторая строка</li><li class="{css.CSS_WIKI}">Строка 2</li><li class="{css.CSS_WIKI}">Строка 3</li></ol>бла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_line_join_3(wiki_parser: Parser) -> None:
    text = """* Несортированный список. Элемент 1
* Несортированный список. \\
Элемент 2
* Несортированный список. Элемент 3
## Вложенный сортированный список. \\
Элемент 1
## Вложенный сортированный список. Элемент 2
## Вложенный сортированный список. \\
Элемент 3
## Вложенный сортированный список. Элемент 4
*** Совсем вложенный сортированный список. \\
Элемент 1
*** Совсем вложенный сортированный список. \\
Элемент 2
## Вложенный сортированный список. Элемент 5
** Вложенный несортированный список. Элемент 1"""

    result = f'<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Несортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 3</li><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 3</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 4</li><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 2</li></ul><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 5</li></ol><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный несортированный список. Элемент 1</li></ul></ul>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_line_join_4(wiki_parser: Parser) -> None:
    text = """* Несортированный список. Элемент 1
* Несортированный список. \\
Элемент 2
* Несортированный список. Элемент 3
## Вложенный сортированный список. \\
\\
Элемент 1
## Вложенный сортированный список. Элемент 2
## Вложенный сортированный список. \\
\\
Элемент 3
## Вложенный сортированный список. Элемент 4
*** Совсем вложенный сортированный список. \\
Элемент 1
*** Совсем вложенный сортированный список. \\
\\
\\
\\
Элемент 2
## Вложенный сортированный список. Элемент 5
** Вложенный несортированный список. Элемент 1"""

    result = f'<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Несортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Несортированный список. Элемент 3</li><ol class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 2</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 3</li><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 4</li><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 1</li><li class="{css.CSS_WIKI}">Совсем вложенный сортированный список. Элемент 2</li></ul><li class="{css.CSS_WIKI}">Вложенный сортированный список. Элемент 5</li></ol><ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Вложенный несортированный список. Элемент 1</li></ul></ul>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)
