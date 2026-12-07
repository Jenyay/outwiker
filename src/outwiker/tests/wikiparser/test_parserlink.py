"""Tests for the links in the wiki notation."""

import html
import re
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import quote

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.defines import PAGE_ATTACH_DIR
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def page(
    wikiroot: WikiDocument,
    application: Application,
    samplefiles_path: Path,
) -> Iterator[WikiPage]:
    """Page "Страница 2" with subpages and attachments used by the link tests."""
    factory = WikiPageFactory()
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2"], "Страница 4", [])

    page = wikiroot["Страница 2"]

    filenames = [
        "accept.png",
        "filename.tmp",
        "файл с пробелами.tmp",
        "картинка с пробелами.png",
        "dir",
    ]
    Attachment(page).attach(
        [str(samplefiles_path / filename) for filename in filenames]
    )
    application.wikiroot = wikiroot

    yield page

    application.wikiroot = None


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Parser:
    """Wiki parser of the page used by the link tests."""
    return ParserFactory().make(page, application)


@pytest.fixture
def url1() -> str:
    """URL used by the tests."""
    return "http://example.com"


@pytest.fixture
def url2() -> str:
    """URL with parameters used by the tests."""
    return "http://jenyay.net/Photo/Nature?action=imgtpl&G=1&upname=tsaritsyno_01.jpg"


@pytest.fixture
def urlimage() -> str:
    """URL of the image used by the tests."""
    return "http://example.com/image.png"


@pytest.fixture
def invalid_page_links() -> list[str]:
    """Links to the not existing pages."""
    return [
        "Отсутствующая страница 1",
        "/Отсутствующая страница 1",
        "/Страница 2/Отсутствующая страница 3",
    ]


@pytest.fixture
def page_links() -> list[str]:
    """Links to the existing pages."""
    return [
        "Страница 2",
        "/Страница 2",
        "Страница 2/Страница 3",
        "/Страница 2/Страница 3",
    ]


@pytest.fixture
def page_comments() -> list[str]:
    """Comments of the links used by the tests."""
    return ["Комментарий 1", "Комментарий 2", "Комментарий 3"]


def test_url1(parser: Parser, url1: str) -> None:
    text = f"бла-бла-бла \n{url1} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url1}">{url1}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_url2(parser: Parser, url2: str) -> None:
    text = f"бла-бла-бла \ntest {url2} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \ntest <a class="ow-wiki" href="{url2}">{url2}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link1(parser: Parser, url1: str) -> None:
    text = f"бла-бла-бла \n[[{url1}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url1}">{url1}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link2(parser: Parser, url2: str) -> None:
    text = f"бла-бла-бла \n[[{url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{html.escape(url2)}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link3(parser: Parser) -> None:
    url = "http://jenyay.net/social/feed.png"

    text = f"бла-бла-бла \n[[{url}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{url}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link4(parser: Parser) -> None:
    text = "[[http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431 | Ссылко]]"
    result = '<a class="ow-wiki" href="http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431">Ссылко</a>'

    assert parser.toHtml(text) == result


def test_link5(parser: Parser) -> None:
    text = "[[Ссылко -> http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431]]"
    result = '<a class="ow-wiki" href="http://rapidshare.com/#!download|514l34|373912473|ansys_hfss_12.1_with_fix.part1.rar|100431">Ссылко</a>'

    assert parser.toHtml(text) == result


def test_link6(parser: Parser) -> None:
    text = "[[\\t -> http://www.example.com]]"
    result = '<a class="ow-wiki" href="http://www.example.com">\\t</a>'

    assert parser.toHtml(text) == result


def test_link7(parser: Parser) -> None:
    text = "[[http://www.example.com | \\t]]"
    result = '<a class="ow-wiki" href="http://www.example.com">\\t</a>'

    assert parser.toHtml(text) == result


def test_link8(parser: Parser) -> None:
    text = "[[\\t]]"
    result = '<a class="ow-wiki ow-link-page ow-link-page-error" href="page://{link}">\\t</a>'.format(
        link=quote("\\t")
    )

    assert parser.toHtml(text) == result


def test_comment_link1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | {comment}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_link2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{comment} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_link3(parser: Parser, url2: str) -> None:
    comment = "Ссылко с '''полужирным''' текстом"
    text = f"бла-бла-бла \n[[{url2} | {comment}]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="{}">{}</a> бла-бла-бла\nбла-бла-бла'.format(
        url2, "Ссылко с <b>полужирным</b> текстом"
    )

    assert parser.toHtml(text) == result


def test_comment_link4(parser: Parser, url2: str) -> None:
    comment = "Ссылко с '''полужирным''' текстом"
    text = f"бла-бла-бла \n[[{comment} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="{}">{}</a> бла-бла-бла\nбла-бла-бла'.format(
        url2, "Ссылко с <b>полужирным</b> текстом"
    )

    assert parser.toHtml(text) == result


def test_comment_link5(parser: Parser, url1: str) -> None:
    text = f"бла-бла-бла \n[[{url1} -> {url1}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url1}">{url1}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_link6(parser: Parser, url1: str) -> None:
    text = (
        f"бла-бла-бла \n[[Комментарий с <, > и & -> {url1}]] бла-бла-бла\nбла-бла-бла"
    )
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url1}">Комментарий с &lt;, &gt; и &amp;</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_link7(parser: Parser, url1: str) -> None:
    text = f"бла-бла-бла \n[[{url1} | Комментарий с <, > и &]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url1}">Комментарий с &lt;, &gt; и &amp;</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_strike_link1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{{-{comment}-}} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><strike>{comment}</strike></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_strike_link2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | {{-{comment}-}}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><strike>{comment}</strike></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_empty_page_links(parser: Parser, page_links: list[str]) -> None:
    for link in page_links:
        text = f"бла-бла-бла \n[[{link}]] бла-бла-бла\nбла-бла-бла"
        expected = f'бла-бла-бла \n<a class="ow-wiki ow-link-page" href="page://{quote(link)}">{link}</a> бла-бла-бла\nбла-бла-бла'

        result = parser.toHtml(text)

        assert result == expected


def test_empty_invalid_page_links(
    parser: Parser, invalid_page_links: list[str]
) -> None:
    for link in invalid_page_links:
        text = f"бла-бла-бла \n[[{link}]] бла-бла-бла\nбла-бла-бла"
        expected = f'бла-бла-бла \n<a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(link)}">{link}</a> бла-бла-бла\nбла-бла-бла'

        result = parser.toHtml(text)

        assert result == expected


def test_anchor1(parser: Parser) -> None:
    """
    Проверка создания якорей
    """
    text = "бла-бла-бла \n[[#anchor]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a id="anchor"></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_anchor2(parser: Parser) -> None:
    """
    Проверка создания якорей
    """
    text = "бла-бла-бла \n[[#якорь]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a id="якорь"></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_no_format_links1(parser: Parser, invalid_page_links: list[str]) -> None:
    for link in invalid_page_links:
        text = (
            f"бла-бла-бла \n[[{link} | [='''ля-ля-ля'''=] ]] бла-бла-бла\nбла-бла-бла"
        )
        result = f"бла-бла-бла \n<a class=\"ow-wiki ow-link-page ow-link-page-error\" href=\"page://{quote(link)}\">'''ля-ля-ля'''</a> бла-бла-бла\nбла-бла-бла"

        assert parser.toHtml(text) == result


def test_no_format_links2(parser: Parser, invalid_page_links: list[str]) -> None:
    for link in invalid_page_links:
        text = (
            f"бла-бла-бла \n[[[='''ля-ля-ля'''=] -> {link}]] бла-бла-бла\nбла-бла-бла"
        )
        result = f"бла-бла-бла \n<a class=\"ow-wiki ow-link-page ow-link-page-error\" href=\"page://{quote(link)}\">'''ля-ля-ля'''</a> бла-бла-бла\nбла-бла-бла"

        assert parser.toHtml(text) == result


def test_page_links_with_pipe_comment(
    parser: Parser, page_links: list[str], page_comments: list[str]
) -> None:
    for link, comment in zip(page_links, page_comments):
        text = f"бла-бла-бла \n[[{link} | {comment}]] бла-бла-бла\nбла-бла-бла"
        result = f'бла-бла-бла \n<a class="ow-wiki ow-link-page" href="page://{quote(link)}">{comment}</a> бла-бла-бла\nбла-бла-бла'

        assert parser.toHtml(text) == result


def test_invalid_page_links_with_pipe_comment(
    parser: Parser, invalid_page_links: list[str], page_comments: list[str]
) -> None:
    for link, comment in zip(invalid_page_links, page_comments):
        text = f"бла-бла-бла \n[[{link} | {comment}]] бла-бла-бла\nбла-бла-бла"
        result = f'бла-бла-бла \n<a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(link)}">{comment}</a> бла-бла-бла\nбла-бла-бла'

        assert parser.toHtml(text) == result


def test_page_links_with_arrow_comment(
    parser: Parser, page_links: list[str], page_comments: list[str]
) -> None:
    for link, comment in zip(page_links, page_comments):
        text = f"бла-бла-бла \n[[{comment} -> {link}]] бла-бла-бла\nбла-бла-бла"
        result = f'бла-бла-бла \n<a class="ow-wiki ow-link-page" href="page://{quote(link)}">{comment}</a> бла-бла-бла\nбла-бла-бла'

        assert parser.toHtml(text) == result


def test_invalid_page_links_with_arrow_comment(
    parser: Parser, invalid_page_links: list[str], page_comments: list[str]
) -> None:
    for link, comment in zip(invalid_page_links, page_comments):
        text = f"бла-бла-бла \n[[{comment} -> {link}]] бла-бла-бла\nбла-бла-бла"
        result = f'бла-бла-бла \n<a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(link)}">{comment}</a> бла-бла-бла\nбла-бла-бла'

        assert parser.toHtml(text) == result


def test_link_subscript1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | '_{comment}_']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><sub>{comment}</sub></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_subscript2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[['_{comment}_' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><sub>{comment}</sub></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_superscript1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | '^{comment}^']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><sup>{comment}</sup></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_superscript2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[['^{comment}^' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><sup>{comment}</sup></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_bold_italic1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''''{comment}'''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_bold_italic2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[''''{comment}'''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_bold1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | '''{comment}''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b>{comment}</b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_bold2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[['''{comment}''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b>{comment}</b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_italic1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''{comment}'']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i>{comment}</i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_italic2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[''{comment}'' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i>{comment}</i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_url_image1(parser: Parser, urlimage: str) -> None:
    text = f"бла-бла-бла \n[[{urlimage}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{urlimage}">{urlimage}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_url_image2(parser: Parser, urlimage: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{comment} -> {urlimage}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{urlimage}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_url_image3(parser: Parser, url2: str, urlimage: str) -> None:
    text = f"бла-бла-бла \n[[{urlimage} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><img class="ow-image" src="{urlimage}"/></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_url_image4(parser: Parser, url2: str, urlimage: str) -> None:
    text = f"бла-бла-бла \n[[{url2} | {urlimage}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><img class="ow-image" src="{urlimage}"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)

    assert result == expected, result


def test_link_underline1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | {{+{comment}+}}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><u>{comment}</u></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_link_underline2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{{+{comment}+}} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><u>{comment}</u></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc1(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''''_{comment}_'''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><sub>{comment}</sub></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc2(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ ''''_{comment}_'''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><sub>{comment}</sub></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc3(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''''^{comment}^'''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><sup>{comment}</sup></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc4(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ ''''^{comment}^'''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><sup>{comment}</sup></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc5(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | '''_{comment}_''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i><sub>{comment}</sub></i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc6(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ '''_{comment}_''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i><sub>{comment}</sub></i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc7(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | '''^{comment}^''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i><sup>{comment}</sup></i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc8(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ '''^{comment}^''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><i><sup>{comment}</sup></i></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc9(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''''{comment}'''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc10(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ ''''{comment}'''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc11(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[{url2} | ''''{comment}'''']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_ad_hoc12(parser: Parser, url2: str) -> None:
    comment = "Ссылко"
    text = f"бла-бла-бла \n[[ ''''{comment}'''' -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}"><b><i>{comment}</i></b></a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_arrow(parser: Parser, url2: str) -> None:
    comment = "Attach:filename.tmp"
    text = f"бла-бла-бла \n[[{comment} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_arrow_single_quotes(parser: Parser, url2: str) -> None:
    comment = "Attach:'filename.tmp'"
    text = f"бла-бла-бла \n[[{comment} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_arrow_double_quotes(parser: Parser, url2: str) -> None:
    comment = 'Attach:"filename.tmp"'
    text = f"бла-бла-бла \n[[{comment} -> {url2}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_pipe(parser: Parser, url2: str) -> None:
    comment = "Attach:filename.tmp"
    text = f"бла-бла-бла \n[[{url2} | {comment}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_pipe_single_quotes(parser: Parser, url2: str) -> None:
    comment = "Attach:'filename.tmp'"
    text = f"бла-бла-бла \n[[{url2} | {comment}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_comment_file_attach_pipe_double_quotes(parser: Parser, url2: str) -> None:
    comment = '"Attach:"filename.tmp"'
    text = f"бла-бла-бла \n[[{url2} | {comment}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki" href="{url2}">{comment}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_many_arrows(parser: Parser) -> None:
    text = "бла-бла-бла \n[[Бла-бла-бла -> Бла-бла-бла -> http://jenyay.net]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="http://jenyay.net">Бла-бла-бла -&gt; Бла-бла-бла</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_many_pipes1(parser: Parser) -> None:
    text = "бла-бла-бла \n[[http://jenyay.net | Бла-бла-бла | Бла-бла-бла]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="http://jenyay.net">Бла-бла-бла | Бла-бла-бла</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_many_pipes2(parser: Parser) -> None:
    text = "бла-бла-бла \n[[http://jenyay.net/|blablabla | Бла-бла-бла]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="http://jenyay.net/|blablabla">Бла-бла-бла</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


def test_many_pipes3(parser: Parser) -> None:
    text = "бла-бла-бла \n[[http://jenyay.net/|blablabla|Бла-бла-бла]] бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<a class="ow-wiki" href="http://jenyay.net/|blablabla">Бла-бла-бла</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == result


@pytest.mark.parametrize(
    "text,result",
    [
        (
            "[[mailto:example@example.com | example@example.com]]",
            '<a class="ow-wiki" href="mailto:example@example.com">example@example.com</a>',
        ),
        (
            "[[example@example.com -> mailto:example@example.com]]",
            '<a class="ow-wiki" href="mailto:example@example.com">example@example.com</a>',
        ),
        (
            "[[mailto:example@example.com]]",
            '<a class="ow-wiki" href="mailto:example@example.com">mailto:example@example.com</a>',
        ),
    ],
)
def test_mailto(parser: Parser, text: str, result: str) -> None:
    assert parser.toHtml(text) == result


def test_link_attach_simple(parser: Parser) -> None:
    filename = "filename.tmp"
    text = f"[[Attach:{filename}]]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{filename}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_simple_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    text = f"[[Attach:{filename}]]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_simple_double_quotes(parser: Parser) -> None:
    filename = "filename.tmp"
    text = f'[[Attach:"{filename}"]]'
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{filename}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_simple_double_quotes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    text = f'[[Attach:"{filename}"]]'
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_simple_single_quotes(parser: Parser) -> None:
    filename = "filename.tmp"
    text = f"[[Attach:'{filename}']]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{filename}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_simple_single_quotes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    text = f"[[Attach:'{filename}']]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f"[[{comment} -> Attach:{filename}]]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f"[[{comment} -> Attach:{filename}]]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow_double_qoutes(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f'[[{comment} -> Attach:"{filename}"]]'
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow_double_qoutes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f'[[{comment} -> Attach:"{filename}"]]'
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow_single_qoutes(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f"[[{comment} -> Attach:'{filename}']]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_arrow_single_qoutes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f"[[{comment} -> Attach:'{filename}']]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_with_spaces_comment_arrow_single_qoutes(parser: Parser) -> None:
    filename = "файл с пробелами.tmp"
    comment = "bla bla bla"
    text = f"[[{comment} -> Attach:'{filename}']]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_with_spaces_comment_arrow_double_qoutes(parser: Parser) -> None:
    filename = "файл с пробелами.tmp"
    comment = "bla bla bla"
    text = f'[[{comment} -> Attach:"{filename}"]]'
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f"[[Attach:{filename} | {comment}]]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f"[[Attach:{filename} | {comment}]]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe_double_quotes(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f'[[Attach:"{filename}" | {comment}]]'
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe_double_quotes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f'[[Attach:"{filename}" | {comment}]]'
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe_single_quotes(parser: Parser) -> None:
    filename = "filename.tmp"
    comment = "bla bla bla"
    text = f"[[Attach:'{filename}' | {comment}]]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_comment_pipe_single_quotes_not_exists(parser: Parser) -> None:
    filename = "filename_invalid.tmp"
    comment = "bla bla bla"
    text = f"[[Attach:'{filename}' | {comment}]]"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{comment}</span>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_with_spaces_comment_pipe_single_quotes(parser: Parser) -> None:
    filename = "файл с пробелами.tmp"
    comment = "bla bla bla"
    text = f"[[Attach:'{filename}' | {comment}]]"
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_with_spaces_comment_pipe_double_quotes(parser: Parser) -> None:
    filename = "файл с пробелами.tmp"
    comment = "bla bla bla"
    text = f'[[Attach:"{filename}" | {comment}]]'
    expected = f'<a class="ow-wiki ow-link-attach ow-attach-file" href="{PAGE_ATTACH_DIR}/{filename}">{comment}</a>'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_image_simple(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="{attach_path}">{filename}</a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_image_simple_not_exists(parser: Parser) -> None:
    filename = "invalid.png"
    text = f"бла-бла-бла \n[[Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_image_simple_doublle_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f'бла-бла-бла \n[[Attach:"{filename}"]] бла-бла-бла\nбла-бла-бла'
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="{attach_path}">{filename}</a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_image_simple_single_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:'{filename}']] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="{attach_path}">{filename}</a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_link_attach_image_arrow(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:{filename} -> Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_link_attach_image_arrow_not_exists(parser: Parser) -> None:
    filename = "invalid.png"
    text = f"бла-бла-бла \n[[Attach:{filename} -> Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span>'

    result = parser.toHtml(text)
    assert expected in result


def test_link_attach_image_arrow_single_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:'{filename}' -> Attach:'{filename}']] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_link_attach_image_arrow_double_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f'бла-бла-бла \n[[Attach:"{filename}" -> Attach:"{filename}"]] бла-бла-бла\nбла-бла-бла'
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_link_attach_image_pipe(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:{filename} | Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_link_attach_image_pipe_not_exists(parser: Parser) -> None:
    filename = "invalid.png"
    text = f"бла-бла-бла \n[[Attach:{filename} | Attach:{filename}]] бла-бла-бла\nбла-бла-бла"
    expected = f'<span class="ow-wiki ow-link-attach ow-attach-error">{filename}</span>'

    result = parser.toHtml(text)
    assert expected in result


def test_link_attach_image_pipe_single_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f"бла-бла-бла \n[[Attach:'{filename}' | Attach:'{filename}']] бла-бла-бла\nбла-бла-бла"
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_link_attach_image_pipe_double_quotes(parser: Parser) -> None:
    filename = "accept.png"
    text = f'бла-бла-бла \n[[Attach:"{filename}" | Attach:"{filename}"]] бла-бла-бла\nбла-бла-бла'
    attach_path = f"{PAGE_ATTACH_DIR}/{filename}"
    expected_regex = f'бла-бла-бла \n<a class="ow-wiki" href="{attach_path}"><img class="ow-image" src="{attach_path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'

    result = parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_page_protocol_link(page: WikiPage, parser: Parser) -> None:
    uid = page.getUid()
    text = f"бла-бла-бла [[page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{uid}">{page.display_title}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_quotes(page: WikiPage, parser: Parser) -> None:
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}">{page.display_title}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_anchor(page: WikiPage, parser: Parser) -> None:
    uid = page.getUid()
    text = f"бла-бла-бла [[page://{uid}/#anchor]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{uid}/#anchor">{page.display_title}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_with_anchor_quoted(page: WikiPage, parser: Parser) -> None:
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[page://{uid}/#anchor]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}/#anchor">{page.display_title}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_invalid_uid(parser: Parser) -> None:
    uid = "invalid_uid"
    text = f"бла-бла-бла [[page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{uid}">page://{uid}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_invalid_uid_quotes(parser: Parser) -> None:
    uid = "неправильный-uid"
    text = f"бла-бла-бла [[page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(uid)}">page://{uid}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_quotes_arrow_comment(
    page: WikiPage, parser: Parser
) -> None:
    comment = "Комментарий к ссылке"
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[{comment} -> page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_invalid_link_quotes_arrow_comment(parser: Parser) -> None:
    comment = "Комментарий к ссылке"
    uid = "неправильный-uid"
    text = f"бла-бла-бла [[{comment} -> page://{uid}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(uid)}">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_with_anchor_quotes_arrow_comment(
    page: WikiPage, parser: Parser
) -> None:
    comment = "Комментарий к ссылке"
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[{comment} -> page://{uid}/#anchor]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}/#anchor">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_quotes_pipe_comment(page: WikiPage, parser: Parser) -> None:
    comment = "Комментарий к ссылке"
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[page://{uid} | {comment}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_invalid_link_quotes_pipe_comment(parser: Parser) -> None:
    comment = "Комментарий к ссылке"
    uid = "неправильный-uid"
    text = f"бла-бла-бла [[page://{uid} | {comment}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page ow-link-page-error" href="page://{quote(uid)}">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_page_protocol_link_with_anchor_quotes_pipe_comment(
    page: WikiPage, parser: Parser
) -> None:
    comment = "Комментарий к ссылке"
    uid = "пример-страницы"
    page.setUid(uid)
    text = f"бла-бла-бла [[page://{uid}/#anchor | {comment}]] бла-бла-бла"
    expected = f'бла-бла-бла <a class="ow-wiki ow-link-page" href="page://{quote(uid)}/#anchor">{comment}</a> бла-бла-бла'

    result = parser.toHtml(text)
    assert result == expected


def test_non_latin_url(parser: Parser) -> None:
    url = "https://пример.рф"
    text = f"бла-бла-бла \n[[{url}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{url}</a> бла-бла-бла\nбла-бла-бла'

    assert parser.toHtml(text) == expected


def test_non_latin_url_arrow_spaces(parser: Parser) -> None:
    url = "https://пример.рф"
    comment = "Комментарий"
    text = f"бла-бла-бла \n[[{comment} -> {url}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{comment}</a> бла-бла-бла\nбла-бла-бла'
    assert parser.toHtml(text) == expected


def test_non_latin_url_arrow_no_spaces(parser: Parser) -> None:
    url = "https://пример.рф"
    comment = "Комментарий"
    text = f"бла-бла-бла \n[[{comment}->{url}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{comment}</a> бла-бла-бла\nбла-бла-бла'
    assert parser.toHtml(text) == expected


def test_non_latin_url_pipe_spaces(parser: Parser) -> None:
    url = "https://пример.рф"
    comment = "Комментарий"
    text = f"бла-бла-бла \n[[{url} | {comment}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{comment}</a> бла-бла-бла\nбла-бла-бла'
    assert parser.toHtml(text) == expected


def test_non_latin_url_pipe_no_spaces(parser: Parser) -> None:
    url = "https://пример.рф"
    comment = "Комментарий"
    text = f"бла-бла-бла \n[[{url}|{comment}]] бла-бла-бла\nбла-бла-бла"
    expected = f'бла-бла-бла \n<a class="ow-wiki" href="{url}">{comment}</a> бла-бла-бла\nбла-бла-бла'
    assert parser.toHtml(text) == expected
