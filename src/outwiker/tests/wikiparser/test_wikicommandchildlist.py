"""Tests for the (:childlist:) wiki command."""

import time

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.application import Application
from outwiker.pages.wiki.parser.commands.childlist import CSS_STYLES, ChildListCommand
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory

from .utils import get_styles_count


def _check_items_order(result: str, items: list[str]) -> None:
    """Check that the items follow each other in the result in the given order."""
    pos = -1
    for item in items:
        next_pos = result.find(item)
        assert next_pos != -1, item
        assert next_pos > pos, item
        pos = next_pos


@pytest.fixture
def child_wiki(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the hierarchy of pages used by the childlist tests."""
    factory = WikiPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    time.sleep(0.1)

    factory.create(wikiroot["Страница 1"], "Страница 2", [])
    time.sleep(0.1)

    factory.create(wikiroot["Страница 1"], "Страница 4", [])
    time.sleep(0.1)

    factory.create(wikiroot["Страница 1"], "СТРАНИЦА 3", [])

    return wikiroot


@pytest.fixture
def page(child_wiki: WikiDocument) -> WikiPage:
    """Parent page used by the childlist tests."""
    return child_wiki["Страница 1"]


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Parser:
    """Wiki parser of the parent page used by the childlist tests."""
    return ParserFactory().make(page, application)


def test_1(parser: Parser) -> None:
    command = ChildListCommand(parser)
    result = command.execute("", "")

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
        ],
    )


def test_2(parser: Parser) -> None:
    text = "(:childlist:)"
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
        ],
    )


def test_styles(parser: Parser) -> None:
    text = "(:childlist:)(:childlistend:) (:childlist:)(:childlistend:)"
    parser.toHtml(text)
    assert get_styles_count(parser, CSS_STYLES) == 1


def test_3(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist:)"
    wikiroot["Страница 1/Страница 4"].order = 0
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
        ],
    )


def test_4(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=name:)"
    wikiroot["Страница 1/Страница 4"].order = 0
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
        ],
    )


def test_5(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=descendname:)"
    wikiroot["Страница 1/Страница 4"].order = 0
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
        ],
    )


def test_6(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=descendorder:)"
    wikiroot["Страница 1/Страница 4"].order = 0
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
        ],
    )


def test_sort_creation_01(parser: Parser) -> None:
    text = "(:childlist sort=creation:)"
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
        ],
    )


def test_sort_creation_02(parser: Parser) -> None:
    text = "(:childlist sort=descendcreation:)"
    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
        ],
    )


def test_sort_edit_01(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=edit:)"

    wikiroot["Страница 1/Страница 2"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/СТРАНИЦА 3"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/Страница 4"].content = "111"

    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
        ],
    )


def test_sort_edit_02(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=descendedit:)"

    wikiroot["Страница 1/Страница 2"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/СТРАНИЦА 3"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/Страница 4"].content = "111"

    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
        ],
    )


def test_sort_edit_03(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=edit:)"

    wikiroot["Страница 1/Страница 2"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/Страница 4"].content = "111"
    time.sleep(0.1)
    wikiroot["Страница 1/СТРАНИЦА 3"].content = "111"

    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Страница 4</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
        ],
    )


def test_alias_01(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist:)"

    wikiroot["Страница 1/Страница 2"].order = 0
    wikiroot["Страница 1/СТРАНИЦА 3"].order = 1
    wikiroot["Страница 1/Страница 4"].order = 2

    wikiroot["Страница 1/Страница 4"].alias = "Абырвалг"

    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">Страница 2</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">СТРАНИЦА 3</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">Абырвалг</a>',
        ],
    )


def test_alias_sort(parser: Parser, wikiroot: WikiDocument) -> None:
    text = "(:childlist sort=name:)"

    wikiroot["Страница 1/Страница 2"].order = 0
    wikiroot["Страница 1/СТРАНИЦА 3"].order = 1
    wikiroot["Страница 1/Страница 4"].order = 2

    wikiroot["Страница 1/Страница 4"].alias = "AAAA"
    wikiroot["Страница 1/Страница 2"].alias = "BBBB"
    wikiroot["Страница 1/СТРАНИЦА 3"].alias = "CCCC"

    result = parser.toHtml(text)

    _check_items_order(
        result,
        [
            '<a class="ow-wiki ow-link-page" href="page://Страница 4">AAAA</a>',
            '<a class="ow-wiki ow-link-page" href="page://Страница 2">BBBB</a>',
            '<a class="ow-wiki ow-link-page" href="page://СТРАНИЦА 3">CCCC</a>',
        ],
    )
