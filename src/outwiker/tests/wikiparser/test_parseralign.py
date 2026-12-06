"""Tests for the text alignment of the wiki parser."""

import re
from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.fixture
def page(page_with_attachments: Callable[[list[str]], WikiPage]) -> WikiPage:
    """Wiki page with the attached files used by the alignment tests."""
    return page_with_attachments(["accept.png"])


def test_center_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n%center%кхм бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<div align="center">кхм бла-бла-бла\nбла-бла-бла</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_center_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n%center%кхм бла-бла-бла\n\nбла-бла-бла"
    result = 'бла-бла-бла \n<div align="center">кхм бла-бла-бла</div>\n\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_center_3(wiki_parser: Parser) -> None:
    text = "%center%бла-бла-бла \nкхм бла-бла-бла\n\nбла-бла-бла"
    result = '<div align="center">бла-бла-бла \nкхм бла-бла-бла</div>\n\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_center_4(wiki_parser: Parser) -> None:
    text = "%center%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = (
        '<div align="center">бла-бла-бла \n<b>кхм</b> бла-бла-бла</div>\n\nбла-бла-бла'
    )

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_center_5(wiki_parser: Parser, page: WikiPage) -> None:
    text = "бла-бла-бла \n\n% center %Attach:accept.png\n\nбла-бла-бла\nбла-бла-бла"
    expected_regex = re.compile(
        'бла-бла-бла \n\n<div align="center"><img class="ow-image" src="__attach/accept\\.png\\?rnd=\\d+"/></div>\n\nбла-бла-бла\nбла-бла-бла'
    )

    result = wiki_parser.toHtml(text)

    assert expected_regex.match(result) is not None, result


def test_right_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %кхм бла-бла-бла\nбла-бла-бла"
    result = 'бла-бла-бла \n<div align="right">кхм бла-бла-бла\nбла-бла-бла</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_1(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %(:command:)"
    result = 'бла-бла-бла \n<div align="right">(:command:)</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_2(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %(:command:)\nАбырвалг"
    result = 'бла-бла-бла \n<div align="right">(:command:)\nАбырвалг</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_3(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %Абырвалг (:command:)\nАбырвалг"
    result = 'бла-бла-бла \n<div align="right">Абырвалг (:command:)\nАбырвалг</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_4(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %(:command:) Абырвалг"
    result = 'бла-бла-бла \n<div align="right">(:command:) Абырвалг</div>'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_5(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %(:command:) Абырвалг\n\n111"
    result = 'бла-бла-бла \n<div align="right">(:command:) Абырвалг</div>\n\n111'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_6(wiki_parser: Parser) -> None:
    text = (
        "бла-бла-бла \n% right %(:command:)qqq\n\nwww\n(:commandend:) Абырвалг\n\n111"
    )
    result = 'бла-бла-бла \n<div align="right">(:command:)qqq\n\nwww\n(:commandend:) Абырвалг</div>\n\n111'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_7(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n% right %1111 (:command:)qqq\n\nwww\n(:commandend:) Абырвалг\n\n111"
    result = 'бла-бла-бла \n<div align="right">1111 (:command:)qqq\n\nwww\n(:commandend:) Абырвалг</div>\n\n111'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_command_8(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \n%right%1111 (:command:)111\n\n222(:commandend:) Абырвалг (:command2:)333\n\n\n444(:command2end:)\n\n777"
    result = 'бла-бла-бла \n<div align="right">1111 (:command:)111\n\n222(:commandend:) Абырвалг (:command2:)333\n\n\n444(:command2end:)</div>\n\n777'

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_left_1(wiki_parser: Parser) -> None:
    text = "%left%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = (
        '<div align="left">бла-бла-бла \n<b>кхм</b> бла-бла-бла</div>\n\nбла-бла-бла'
    )

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_justify_1(wiki_parser: Parser) -> None:
    text = "%justify%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = (
        '<div align="justify">бла-бла-бла \n<b>кхм</b> бла-бла-бла</div>\n\nбла-бла-бла'
    )

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_invalid_align_1(wiki_parser: Parser) -> None:
    text = "%invalid%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = "%invalid%бла-бла-бла \n<b>кхм</b> бла-бла-бла\n\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_invalid_align_2(wiki_parser: Parser) -> None:
    text = "%invalid center%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = "%invalid center%бла-бла-бла \n<b>кхм</b> бла-бла-бла\n\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_invalid_align_3(wiki_parser: Parser) -> None:
    text = "%center invalid%бла-бла-бла \n'''кхм''' бла-бла-бла\n\nбла-бла-бла"
    result = "%center invalid%бла-бла-бла \n<b>кхм</b> бла-бла-бла\n\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)
