"""Tests for the Lightbox plugin."""

import os.path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """Plugin under test loaded into the application before the tests."""
    return plugin_loader


def test_plugin_load(plugin_loader: PluginsLoader):
    assert len(plugin_loader) == 1


def test_content_parse_1(parser: Parser):
    text = """Бла-бла-бла (:lightbox:) бла-бла-бла"""

    validResult = """$("a[href$='.jpg']"""

    result = parser.toHtml(text)
    assert validResult in result


def test_headers(parser: Parser):
    text = """Бла-бла-бла (:lightbox:) бла-бла-бла"""

    parser.toHtml(text)

    assert (
        '<script type="text/javascript" src="./__attach/__thumb/jquery-1.7.2.min.js"></script>'
        in parser.head
    )

    assert (
        '<link rel="stylesheet" href="./__attach/__thumb/jquery.fancybox.css" type="text/css" media="screen" />'
        in parser.head
    )

    assert (
        '<script type="text/javascript" src="./__attach/__thumb/jquery.fancybox.pack.js"></script>'
        in parser.head
    )


def test_single_headers(parser: Parser):
    """Check that the headers are added only once."""
    text = """Бла-бла-бла (:lightbox:) бла-бла-бла (:lightbox:)"""

    parser.toHtml(text)

    header = '<script type="text/javascript" src="./__attach/__thumb/jquery-1.7.2.min.js"></script>'

    posfirst = parser.head.find(header)
    poslast = parser.head.rfind(header)

    assert posfirst == poslast


def test_files(parser: Parser, single_wiki_page: WikiPage):
    text = """Бла-бла-бла (:lightbox:) бла-бла-бла"""

    parser.toHtml(text)

    dirname = "__attach/__thumb"
    files = [
        "jquery.fancybox.css",
        "blank.gif",
        "fancybox_loading.gif",
        "jquery-1.7.2.min.js",
        "jquery.fancybox.pack.js",
        "fancybox_sprite.png",
    ]

    for fname in files:
        fullpath = os.path.join(single_wiki_page.path, dirname, fname)
        assert os.path.exists(fullpath)
