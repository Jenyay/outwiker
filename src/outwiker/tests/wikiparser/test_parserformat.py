"""Tests for the preformatted, noformat and comment markup of the wiki parser."""

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_monospaced_01(wiki_parser: Parser) -> None:
    text = "бла-бла-бла @@моноширинный текст@@ бла-бла-бла"
    result = "бла-бла-бла <code>моноширинный текст</code> бла-бла-бла"

    assert wiki_parser.toHtml(text) == result


def test_monospaced_02(wiki_parser: Parser) -> None:
    text = "@@\\t@@"
    result = "<code>\\t</code>"

    assert wiki_parser.toHtml(text) == result


def test_preformat_01(wiki_parser: Parser) -> None:
    text = "[@ '''Полужирный''' \n''Курсив'' @]"
    result = "<pre> '''Полужирный''' \n''Курсив'' </pre>"

    assert wiki_parser.toHtml(text) == result


def test_preformat_02(wiki_parser: Parser) -> None:
    text = 'бла-бла-бла [@ <a href="http://jenyay.net/&param">jenyay.net</a> @] foo bar'
    result = 'бла-бла-бла <pre> &lt;a href="http://jenyay.net/&amp;param"&gt;jenyay.net&lt;/a&gt; </pre> foo bar'

    assert wiki_parser.toHtml(text) == result


def test_preformat_03(wiki_parser: Parser) -> None:
    text = "[@\\t@]"
    result = "<pre>\\t</pre>"

    assert wiki_parser.toHtml(text) == result


def test_noformat_01(wiki_parser: Parser) -> None:
    text = "[= '''Полужирный''' \n''Курсив'' =]"
    result = " '''Полужирный''' \n''Курсив'' "

    assert wiki_parser.toHtml(text) == result


def test_noformat_02(wiki_parser: Parser) -> None:
    text = "[=\\t=]"
    result = "\\t"

    assert wiki_parser.toHtml(text) == result


def test_comments_01(wiki_parser: Parser) -> None:
    text = "<!-- Комментарий -->"
    result = ""

    assert wiki_parser.toHtml(text) == result


def test_comments_02(wiki_parser: Parser) -> None:
    text = "[=<!-- Комментарий -->=]"
    result = "<!-- Комментарий -->"

    assert wiki_parser.toHtml(text) == result


def test_comments_03(wiki_parser: Parser) -> None:
    text = """<!-- Комментарий 
Бла-бла-бла
-->"""
    result = ""

    assert wiki_parser.toHtml(text) == result


def test_comments_04(wiki_parser: Parser) -> None:
    text = """Текст 1 <!-- Комментарий 
Бла-бла-бла
-->Текст 2"""
    result = "Текст 1 Текст 2"

    assert wiki_parser.toHtml(text) == result


def test_comments_05(wiki_parser: Parser) -> None:
    text = "* Текст<!-- Комментарий -->"
    result = f'<ul class="{css.CSS_WIKI}"><li class="{css.CSS_WIKI}">Текст</li></ul>'

    assert wiki_parser.toHtml(text) == result


def test_comments_06(wiki_parser: Parser) -> None:
    text = "!! Текст<!-- Комментарий -->"
    result = f'<h1 class="{css.CSS_WIKI}">Текст</h1>'

    assert wiki_parser.toHtml(text) == result
