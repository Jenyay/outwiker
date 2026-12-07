"""Tests for the (:exec:) command of the External Tools plugin."""

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def parser(
    application: Application,
    plugin_loader: PluginsLoader,
    single_wiki_page: WikiPage,
) -> Parser:
    """Wiki parser with the commands added by the External Tools plugin."""
    return ParserFactory().make(single_wiki_page, application)


def test_plugin_load(plugin_loader: PluginsLoader):
    assert len(plugin_loader) == 1


def test_empty(parser: Parser):
    text = "(:exec:)(:execend:)"
    validResult = ""

    result = parser.toHtml(text)
    assert result == validResult


def test_link_simple_01(parser: Parser):
    text = """(:exec:)gvim(:execend:)"""

    # <a href="exec://exec/?com1=gvim&title=gvim">gvim</a>
    result = parser.toHtml(text)
    assert 'href="exec://exec/?' in result
    assert "com1=gvim" in result
    assert "title=gvim" in result
    assert ">gvim</a>" in result


def test_link_simple_02(parser: Parser):
    text = """(:exec:)

        gvim

(:execend:)"""

    # <a href="exec://exec/?com1=gvim&title=gvim">gvim</a>
    result = parser.toHtml(text)

    assert 'href="exec://exec/?' in result
    assert "com1=gvim" in result
    assert "title=gvim" in result
    assert ">gvim</a>" in result


def test_link_simple_03(parser: Parser):
    text = """(:exec:)
gvim -d "Первый файл.txt" "Второй файл.txt"
(:execend:)"""
    # <a href="exec://exec/?com1=gvim&com1=-d&com1=%D0%9F%D0%B5%D1%80%D0%B2%D1%8B%D0%B9+%D1%84%D0%B0%D0%B9%D0%BB.txt&com1=%D0%92%D1%82%D0%BE%D1%80%D0%BE%D0%B9+%D1%84%D0%B0%D0%B9%D0%BB.txt&title=gvim">gvim</a>

    result = parser.toHtml(text)

    assert 'href="exec://exec/?' in result
    assert (
        "com1=gvim&com1=-d&com1=%D0%9F%D0%B5%D1%80%D0%B2%D1%8B%D0%B9+%D1%84%D0%B0%D0%B9%D0%BB.txt&com1=%D0%92%D1%82%D0%BE%D1%80%D0%BE%D0%B9+%D1%84%D0%B0%D0%B9%D0%BB.txt"
        in result
    )
    assert "title=gvim" in result
    assert ">gvim</a>" in result


def test_link_title_01(parser: Parser):
    text = """(:exec title="Запуск gvim":)gvim(:execend:)"""

    # <a href="exec://exec/?com1=gvim&title=%D0%97%D0%B0%D0%BF%D1%83%D1%81%D0%BA">Запуск gvim</a>
    result = parser.toHtml(text)
    assert 'href="exec://exec/?' in result
    assert "com1=gvim" in result
    assert "title=%D0%97%D0%B0%D0%BF%D1%83%D1%81%D0%BA" in result
    assert ">Запуск gvim</a>" in result


def test_button_01(parser: Parser):
    text = """(:exec format="button":)gvim(:execend:)"""

    # exec://exec/?com1=gvim&title=gvim
    result = parser.toHtml(text)
    assert 'location.href="exec://exec/?' in result
    assert "com1=gvim" in result
    assert "title=gvim" in result
    assert "<button" in result
    assert ">gvim</button>" in result


def test_button_02(parser: Parser):
    text = """(:exec format="button" title="Запуск":)gvim(:execend:)"""

    result = parser.toHtml(text)
    assert 'location.href="exec://exec/?' in result
    assert "com1=gvim" in result
    assert "<button" in result
    assert ">Запуск</button>" in result
