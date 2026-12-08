"""Tests for the font markup of the wiki parser."""

import time

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_bold_01(wiki_parser: Parser) -> None:
    text = "'''Полужирный'''"
    result = "<b>Полужирный</b>"

    assert wiki_parser.toHtml(text) == result


def test_bold_02(wiki_parser: Parser) -> None:
    text = "'''\\t'''"
    result = "<b>\\t</b>"

    assert wiki_parser.toHtml(text) == result


def test_bold_03(wiki_parser: Parser) -> None:
    text = "'''Полужирный\n'''"
    result = "<b>Полужирный\n</b>"

    assert wiki_parser.toHtml(text) == result


def test_bold_04(wiki_parser: Parser) -> None:
    text = "bla-bla-bla '''Полужирный''' bla-bla-bla"
    result = "bla-bla-bla <b>Полужирный</b> bla-bla-bla"

    assert wiki_parser.toHtml(text) == result


def test_italic_01(wiki_parser: Parser) -> None:
    text = "''Курсив''"
    result = "<i>Курсив</i>"

    assert wiki_parser.toHtml(text) == result


def test_italic_02(wiki_parser: Parser) -> None:
    text = "''Курсив\n''"
    result = "<i>Курсив\n</i>"

    assert wiki_parser.toHtml(text) == result


def test_italic_03(wiki_parser: Parser) -> None:
    text = "''\\t''"
    result = "<i>\\t</i>"

    assert wiki_parser.toHtml(text) == result


def test_italic_04(wiki_parser: Parser) -> None:
    text = "bla-bla-bla ''Курсив'' bla-bla-bla"
    result = "bla-bla-bla <i>Курсив</i> bla-bla-bla"

    assert wiki_parser.toHtml(text) == result


def test_bold_italic_01(wiki_parser: Parser) -> None:
    text = "''''Полужирный курсив''''"
    result = "<b><i>Полужирный курсив</i></b>"

    assert wiki_parser.toHtml(text) == result


def test_bold_italic_02(wiki_parser: Parser) -> None:
    text = "''''\\t''''"
    result = "<b><i>\\t</i></b>"

    assert wiki_parser.toHtml(text) == result


def test_bold_italic_03(wiki_parser: Parser) -> None:
    text = "''''Полужирный курсив\n''''"
    result = "<b><i>Полужирный курсив\n</i></b>"

    assert wiki_parser.toHtml(text) == result


def test_combo_bold_italic(wiki_parser: Parser) -> None:
    text = "Обычный текст \n''курсив'' \n'''полужирный ''внутри \nкурсив'' ''' 111"
    result = (
        "Обычный текст \n<i>курсив</i> \n<b>полужирный <i>внутри \nкурсив</i> </b> 111"
    )

    assert wiki_parser.toHtml(text) == result


def test_underline_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм {+ это подчеркивание+} %% бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <u> это подчеркивание</u> %% бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_underline_02(wiki_parser: Parser) -> None:
    text = "{+\\t+}"
    result = "<u>\\t</u>"

    assert wiki_parser.toHtml(text) == result


def test_strike_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм {-это зачеркнутый текст-} %% бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <strike>это зачеркнутый текст</strike> %% бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_strike_02(wiki_parser: Parser) -> None:
    text = "{-\\t-}"
    result = "<strike>\\t</strike>"

    assert wiki_parser.toHtml(text) == result


def test_strike_underline(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм {-{+это зачеркнутый подчеркнутый текст+}-} %% бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <strike><u>это зачеркнутый подчеркнутый текст</u></strike> %% бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_superscript_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм '^ это верхний индекс^' бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <sup> это верхний индекс</sup> бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_superscript_02(wiki_parser: Parser) -> None:
    text = "'^\\t^'"
    result = "<sup>\\t</sup>"

    assert wiki_parser.toHtml(text) == result


def test_subscript_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм '_ это нижний индекс_' бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <sub> это нижний индекс</sub> бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_subscript_02(wiki_parser: Parser) -> None:
    text = "'_\\t_'"
    result = "<sub>\\t</sub>"

    assert wiki_parser.toHtml(text) == result


def test_small_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [-мелкий шрифт-] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:80%">мелкий шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [--мелкий шрифт--] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:60%">мелкий шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_3(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [---мелкий шрифт---] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:40%">мелкий шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_4(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [----мелкий шрифт----] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:20%">мелкий шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_5(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [-----мелкий шрифт-----] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:20%">-мелкий шрифт-</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_6(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [--мелкий шрифт-] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:80%">-мелкий шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_7(wiki_parser: Parser) -> None:
    text = "[-\\t-]"
    result = '<span style="font-size:80%">\\t</span>'

    assert wiki_parser.toHtml(text) == result


def test_small_link(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [-[[мелкий шрифт -> http://jenyay.net]]-] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \nкхм <span style="font-size:80%"><a class="{css.CSS_WIKI}" href="http://jenyay.net">мелкий шрифт</a></span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_small_heading(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!! Кхм [-мелкий шрифт-] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h1 class="{css.CSS_WIKI}">Кхм <span style="font-size:80%">мелкий шрифт</span> бла-бла-бла</h1>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [+ крупный шрифт+] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:120%"> крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [++крупный шрифт++] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:140%">крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_3(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [+++крупный шрифт+++] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:160%">крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_4(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [++++крупный шрифт++++] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:180%">крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_5(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [+++++крупный шрифт+++++] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:200%">крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_6(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [++++++крупный шрифт++++++] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:200%">+крупный шрифт+</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_7(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [++крупный шрифт+] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \nкхм <span style="font-size:120%">+крупный шрифт</span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_8(wiki_parser: Parser) -> None:
    text = "[+\\t+]"
    result = '<span style="font-size:120%">\\t</span>'

    assert wiki_parser.toHtml(text) == result


def test_big_link(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [+[[крупный шрифт -> http://jenyay.net]]+] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \nкхм <span style="font-size:120%"><a class="{css.CSS_WIKI}" href="http://jenyay.net">крупный шрифт</a></span> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_big_heading(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n!! Кхм [+крупный шрифт+] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<h1 class="{css.CSS_WIKI}">Кхм <span style="font-size:120%">крупный шрифт</span> бла-бла-бла</h1>\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_mark_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм [! это верхний индекс!] бла-бла-бла\nбла-бла-бла"
    result = (
        "бла-бла-бла \nкхм <mark> это верхний индекс</mark> бла-бла-бла\nбла-бла-бла"
    )

    assert wiki_parser.toHtml(text) == result


def test_mark_02(wiki_parser: Parser) -> None:
    text = "[!\\t!]"
    result = "<mark>\\t</mark>"

    assert wiki_parser.toHtml(text) == result


def test_many_bold(wiki_parser: Parser) -> None:
    text = "'''''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111'''"
    expected = "<b></b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b>"

    begin = time.perf_counter()
    result = wiki_parser.toHtml(text)
    end = time.perf_counter()

    assert end - begin < 1
    assert result == expected


def test_many_bold_italic(wiki_parser: Parser) -> None:
    text = "'''''''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111'''"
    expected = "<b><i></i></b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b>"

    begin = time.perf_counter()
    result = wiki_parser.toHtml(text)
    end = time.perf_counter()

    assert end - begin < 5
    assert result == expected


def test_invalid_bold_italic(wiki_parser: Parser) -> None:
    text = "''''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111''' '''111'''"
    expected = "<b>'111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b> <b>111</b>"

    begin = time.perf_counter()
    result = wiki_parser.toHtml(text)
    end = time.perf_counter()

    assert end - begin < 5
    assert result == expected
