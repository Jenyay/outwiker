"""Tests for the URL parsing of the wiki parser."""

from urllib.parse import quote

import pytest

import outwiker.core.cssclasses as css
from outwiker.api.core.tree import WikiPage
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.mark.parametrize(
    "text,result",
    [
        (
            "http://example.com/,",
            f'<a class="{css.CSS_WIKI}" href="http://example.com/">http://example.com/</a>,',
        ),
        (
            "http://example.com/.",
            f'<a class="{css.CSS_WIKI}" href="http://example.com/">http://example.com/</a>.',
        ),
        (
            "http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz),",
            f'<a class="{css.CSS_WIKI}" href="http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)">http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)</a>,',
        ),
        (
            "http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz).",
            f'<a class="{css.CSS_WIKI}" href="http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)">http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)</a>.',
        ),
        (
            "http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/,",
            f'<a class="{css.CSS_WIKI}" href="http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/">http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/</a>,',
        ),
        (
            "http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/.",
            f'<a class="{css.CSS_WIKI}" href="http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/">http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/</a>.',
        ),
        (
            "http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/",
            f'<a class="{css.CSS_WIKI}" href="http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/">http://ru.wikipedia.org/wiki/xxx,_yyy_(zzz)/</a>',
        ),
        (
            "www.jenyay.net",
            f'<a class="{css.CSS_WIKI}" href="http://www.jenyay.net">www.jenyay.net</a>',
        ),
        (
            "www.jenyay.net,",
            f'<a class="{css.CSS_WIKI}" href="http://www.jenyay.net">www.jenyay.net</a>,',
        ),
        (
            "www.jenyay.net.",
            f'<a class="{css.CSS_WIKI}" href="http://www.jenyay.net">www.jenyay.net</a>.',
        ),
        (
            "www.jenyay.net/",
            f'<a class="{css.CSS_WIKI}" href="http://www.jenyay.net/">www.jenyay.net/</a>',
        ),
        (
            "ftp.jenyay.net",
            f'<a class="{css.CSS_WIKI}" href="http://ftp.jenyay.net">ftp.jenyay.net</a>',
        ),
        (
            "http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431",
            f'<a class="{css.CSS_WIKI}" href="http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431">http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431</a>',
        ),
        (
            "бла-бла-бла http://IP-адрес-apt-proxy:9999/ubuntu/ бла-бла",
            f'бла-бла-бла <a class="{css.CSS_WIKI}" href="http://IP-адрес-apt-proxy:9999/ubuntu/">http://IP-адрес-apt-proxy:9999/ubuntu/</a> бла-бла',
        ),
        (
            "192.168.1.1",
            f'<a class="{css.CSS_WIKI}" href="http://192.168.1.1">192.168.1.1</a>',
        ),
        (
            "192.168.100.100",
            f'<a class="{css.CSS_WIKI}" href="http://192.168.100.100">192.168.100.100</a>',
        ),
        ("999.99.1.1", "999.99.1.1"),
        ("192.168.100.10010", "192.168.100.10010"),
        (
            "Бла бла 192.168.1.1 бла",
            f'Бла бла <a class="{css.CSS_WIKI}" href="http://192.168.1.1">192.168.1.1</a> бла',
        ),
        ("99.99.1.1.20", "99.99.1.1.20"),
        ("Бла бла 99.99.1.1.20 бла", "Бла бла 99.99.1.1.20 бла"),
        ("192.168.100.256", "192.168.100.256"),
        (
            "092.168.10.10",
            f'<a class="{css.CSS_WIKI}" href="http://092.168.10.10">092.168.10.10</a>',
        ),
        ("192.168.100.25абырвалг", "192.168.100.25абырвалг"),
        ("абырвалг192.168.100.25", "абырвалг192.168.100.25"),
        ("0.168.100.100", "0.168.100.100"),
    ],
)
def test_url_parse(wiki_parser: Parser, text: str, result: str) -> None:
    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_page_protocol(wiki_parser: Parser, single_wiki_page: WikiPage) -> None:
    uid = single_wiki_page.getUid()
    text = f"бла-бла-бла page://{uid} бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{uid}">{single_wiki_page.display_title}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected


def test_page_protocol_slash(wiki_parser: Parser, single_wiki_page: WikiPage) -> None:
    uid = single_wiki_page.getUid()
    text = f"бла-бла-бла page://{uid}/ бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{uid}">{single_wiki_page.display_title}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected


def test_page_protocol_anchor(wiki_parser: Parser, single_wiki_page: WikiPage) -> None:
    uid = single_wiki_page.getUid()
    text = f"бла-бла-бла page://{uid}/#anchor бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{uid}/#anchor">{single_wiki_page.display_title}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected


def test_page_protocol_invalid_uid(wiki_parser: Parser) -> None:
    uid = "invalid_uid"
    text = f"бла-бла-бла page://{uid} бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{uid}">page://{uid}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected


def test_page_protocol_slash_invalid_uid(wiki_parser: Parser) -> None:
    uid = "invalid_uid"
    text = f"бла-бла-бла page://{uid}/ бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{uid}">page://{uid}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected


def test_page_protocol_invalid_uid_cyr(wiki_parser: Parser) -> None:
    uid = "неправильный-uid"
    text = f"бла-бла-бла page://{uid} бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(uid)}">page://{uid}</a> бла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert result == expected
