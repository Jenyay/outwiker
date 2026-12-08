"""Tests for the header markup of the wiki parser."""

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_header_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h1 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h1>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_3(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h3 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h3>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_4(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h4 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h4>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_5(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h5 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h5>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_6(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!!!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h6 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h6>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_7(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_8(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !!! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_9(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !!!! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_10(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !!!!! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_11(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !!!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !!!!!! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_12(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм !!!!!!! Заголовок бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм !!!!!!! Заголовок бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_header_italic_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!! Заголовок ''бла-бла-бла''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h1 class="{css.CSS_WIKI}">Заголовок <i>бла-бла-бла</i></h1>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_italic_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок ''бла-бла-бла''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <i>бла-бла-бла</i></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!! Заголовок '''бла-бла-бла'''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h1 class="{css.CSS_WIKI}">Заголовок <b>бла-бла-бла</b></h1>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '''бла-бла-бла'''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <b>бла-бла-бла</b></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_subscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок ''''_бла-бла-бла_''''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <b><sub>бла-бла-бла</sub></b></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_superscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок ''''^бла-бла-бла^''''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <b><sup>бла-бла-бла</sup></b></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_italic_subscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '''_бла-бла-бла_'''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <i><sub>бла-бла-бла</sub></i></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_italic_superscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '''^бла-бла-бла^'''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <i><sup>бла-бла-бла</sup></i></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_italic_subscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '''''_бла-бла-бла_'''''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <b><i><sub>бла-бла-бла</sub></i></b></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_bold_italic_superscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '''''^бла-бла-бла^'''''\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <b><i><sup>бла-бла-бла</sup></i></b></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_subscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '_бла-бла-бла_'\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <sub>бла-бла-бла</sub></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_superscript(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок '^бла-бла-бла^'\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <sup>бла-бла-бла</sup></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_underline(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок {+бла-бла-бла+}\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <u>бла-бла-бла</u></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_strike(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок {-бла-бла-бла-}\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <strike>бла-бла-бла</strike></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_no_format(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок [={+бла-бла-бла+}=]\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок {{+бла-бла-бла+}}</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_link_1(wiki_parser: Parser) -> None:
    text = (
        "бла-бла-бла \n!!! Заголовок [[бла-бла-бла -> http://jenyay.net]]\nбла-бла-бла"
    )
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <a class="{css.CSS_WIKI}" href="http://jenyay.net">бла-бла-бла</a></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_link_2(wiki_parser: Parser) -> None:
    text = (
        "бла-бла-бла \n!!! Заголовок [[http://jenyay.net | бла-бла-бла]]\nбла-бла-бла"
    )
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок <a class="{css.CSS_WIKI}" href="http://jenyay.net">бла-бла-бла</a></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_link_3(wiki_parser: Parser) -> None:
    text = (
        "бла-бла-бла \n!!! [[Заголовок бла-бла-бла -> http://jenyay.net]]\nбла-бла-бла"
    )
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="http://jenyay.net">Заголовок бла-бла-бла</a></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_link_4(wiki_parser: Parser) -> None:
    text = (
        "бла-бла-бла \n!!! [[http://jenyay.net | Заголовок бла-бла-бла]]\nбла-бла-бла"
    )
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="http://jenyay.net">Заголовок бла-бла-бла</a></h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_anchor(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! [[#anchor]] Заголовок бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}"><a id="anchor"></a> Заголовок бла-бла-бла</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_header_linebreak(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!!! Заголовок[[<<]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок<br/> бла-бла-бла</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_line_join_1(wiki_parser: Parser) -> None:
    text = """бла-бла-бла \n!!! Заголовок \\
бла-бла-бла бла-бла-бла"""
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок бла-бла-бла бла-бла-бла</h2>'

    assert wiki_parser.toHtml(text) == result


def test_line_join_2(wiki_parser: Parser) -> None:
    text = """бла-бла-бла \n!!! Заголовок \\
бла-бла-бла
бла-бла-бла"""
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_line_join_3(wiki_parser: Parser) -> None:
    text = """бла-бла-бла \n!!! Заголовок \\
\\
\\
бла-бла-бла
бла-бла-бла"""
    result = f'бла-бла-бла \n<h2 class="{css.CSS_WIKI}">Заголовок бла-бла-бла</h2>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result
