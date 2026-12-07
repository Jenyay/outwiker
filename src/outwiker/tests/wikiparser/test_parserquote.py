"""Tests for the quotes parsing of the wiki parser."""

import pytest

import outwiker.core.cssclasses as css
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.mark.parametrize(
    "text,result",
    [
        ("[><]", f'<blockquote class="{css.CSS_WIKI}"></blockquote>'),
        (
            "Блаблабла [>Цитата<] блабла",
            f'Блаблабла <blockquote class="{css.CSS_WIKI}">Цитата</blockquote> блабла',
        ),
        (
            "[>\\t<]",
            f'<blockquote class="{css.CSS_WIKI}">\\t</blockquote>',
        ),
        (
            "Блаблабла [>Цитата '''полужирный шрифт''' [[Ссылка -> http://jenyay.net]] <] блабла",
            f'Блаблабла <blockquote class="{css.CSS_WIKI}">Цитата <b>полужирный шрифт</b> <a class="{css.CSS_WIKI}" href="http://jenyay.net">Ссылка</a> </blockquote> блабла',
        ),
        (
            "[>[[Ссылка -> http://jenyay.net]]<]",
            f'<blockquote class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="http://jenyay.net">Ссылка</a></blockquote>',
        ),
        (
            "[>'''test'''<]",
            f'<blockquote class="{css.CSS_WIKI}"><b>test</b></blockquote>',
        ),
        (
            "[>[>Абырвалг<]<]",
            f'<blockquote class="{css.CSS_WIKI}"><blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote></blockquote>',
        ),
        (
            "[>[>[>Абырвалг<]<]<]",
            f'<blockquote class="{css.CSS_WIKI}"><blockquote class="{css.CSS_WIKI}"><blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote></blockquote></blockquote>',
        ),
        (
            "[>Проверка [>Абырвалг<] 1-2-3<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote> 1-2-3</blockquote>',
        ),
        (
            "[>Проверка [>http://jenyay.net<] 1-2-3<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="http://jenyay.net">http://jenyay.net</a></blockquote> 1-2-3</blockquote>',
        ),
        (
            "[>Проверка [>[[http://jenyay.net | Ссылка]]<] 1-2-3<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}"><a class="{css.CSS_WIKI}" href="http://jenyay.net">Ссылка</a></blockquote> 1-2-3</blockquote>',
        ),
        (
            "[>Проверка [>http://jenyay.net/image.png<] 1-2-3<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}"><img class="ow-image" src="http://jenyay.net/image.png"/></blockquote> 1-2-3</blockquote>',
        ),
        (
            "[>Проверка [>Абырвалг<] 1-2-3 [>Абырвалг2<] 111<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote> 1-2-3 <blockquote class="{css.CSS_WIKI}">Абырвалг2</blockquote> 111</blockquote>',
        ),
        (
            "[>Проверка [>Абырвалг<] '''1-2-3''' [>Абырвалг<]<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote> <b>1-2-3</b> <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote></blockquote>',
        ),
        (
            "[>Проверка [>Абырвалг<] [[http://example.com]] [>Абырвалг<]<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote> <a class="{css.CSS_WIKI}" href="http://example.com">http://example.com</a> <blockquote class="{css.CSS_WIKI}">Абырвалг</blockquote></blockquote>',
        ),
        (
            "[>[>[>Проверка<]<]<]",
            f'<blockquote class="{css.CSS_WIKI}"><blockquote class="{css.CSS_WIKI}"><blockquote class="{css.CSS_WIKI}">Проверка</blockquote></blockquote></blockquote>',
        ),
        (
            "[>Проверка[[<<]]Проверка<]",
            f'<blockquote class="{css.CSS_WIKI}">Проверка<br/>Проверка</blockquote>',
        ),
    ],
)
def test_quote(wiki_parser: Parser, text: str, result: str) -> None:
    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_quote_multiline_1(wiki_parser: Parser) -> None:
    text = """Блаблабла [>это длинная
мнотострочная
цитата<] блабла"""

    result = f"""Блаблабла <blockquote class="{css.CSS_WIKI}">это длинная
мнотострочная
цитата</blockquote> блабла"""

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_quote_multiline_2(wiki_parser: Parser) -> None:
    text = """Блаблабла
[>
это длинная
мнотострочная
цитата
<]
блабла"""

    result = f"""Блаблабла
<blockquote class="{css.CSS_WIKI}">
это длинная
мнотострочная
цитата
</blockquote>
блабла"""

    assert wiki_parser.toHtml(text) == result
