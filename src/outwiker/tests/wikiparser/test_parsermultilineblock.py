"""Tests for the multiline blocks parsing of the wiki parser."""

import pytest

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.mark.parametrize(
    "text,result",
    [
        ("[{}]", ""),
        ("Блаблабла [{Блок}] блабла", "Блаблабла Блок блабла"),
        ("[{\\t}]", "\\t"),
        (
            "Блаблабла [{Цитата '''полужирный шрифт''' [[Ссылка -> http://jenyay.net]] }] блабла",
            f'Блаблабла Цитата <b>полужирный шрифт</b> <a class="{css.CSS_WIKI}" href="http://jenyay.net">Ссылка</a>  блабла',
        ),
        (
            "[{[[Ссылка -> http://jenyay.net]]}]",
            f'<a class="{css.CSS_WIKI}" href="http://jenyay.net">Ссылка</a>',
        ),
        ("[{'''test'''}]", "<b>test</b>"),
        ("[{Проверка[[<<]]Проверка}]", "Проверка<br/>Проверка"),
    ],
)
def test_multiline_block(wiki_parser: Parser, text: str, result: str) -> None:
    assert wiki_parser.toHtml(text) == result


def test_multiline_block_multiline_1(wiki_parser: Parser) -> None:
    text = """Блаблабла [{это длинная
мнотострочная
цитата}] блабла"""

    result = """Блаблабла это длинная
мнотострочная
цитата блабла"""

    assert wiki_parser.toHtml(text) == result


def test_multiline_block_multiline_2(wiki_parser: Parser) -> None:
    text = """Блаблабла
[{
это длинная
мнотострочная
цитата
}]
блабла"""

    result = """Блаблабла

это длинная
мнотострочная
цитата

блабла"""

    assert wiki_parser.toHtml(text) == result
