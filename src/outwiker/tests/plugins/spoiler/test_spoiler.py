"""Tests for the (:spoiler:) wiki command of the Spoiler plugin."""

from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator


@pytest.fixture
def make_html(
    application: Application,
    plugin_loader: PluginsLoader,
    single_wiki_page: WikiPage,
) -> Callable[[str], str]:
    """Function generating the page HTML for the given wiki notation."""

    def _make_html(text: str) -> str:
        single_wiki_page.content = text
        generator = HtmlGenerator(single_wiki_page, application)
        return generator.makeHtml(Style().getPageStyle(single_wiki_page))

    return _make_html


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    assert len(plugin_loader) == 1


def test_empty_command(make_html: Callable[[str], str]) -> None:
    text = """bla-bla-bla (:spoiler:) bla-bla-bla"""

    result = make_html(text)

    assert "bla-bla-bla" in result


def test_simple(make_html: Callable[[str], str]) -> None:
    text = "бла-бла-бла (:spoiler:)Текст(:spoilerend:)"

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" in result


def test_simple_numbers(make_html: Callable[[str], str]) -> None:
    for index in range(10):
        text = f"бла-бла-бла (:spoiler{index}:)Текст(:spoiler{index}end:)"

        result = make_html(text)

        assert "бла-бла-бла" in result
        assert "Текст</div></div></div>" in result


def test_wiki_bold_content(make_html: Callable[[str], str]) -> None:
    text = "бла-бла-бла (:spoiler:)'''Текст'''(:spoilerend:)"

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "<b>Текст</b></div></div></div>" in result


def test_expand_text(make_html: Callable[[str], str]) -> None:
    text = """бла-бла-бла (:spoiler expandtext="Раскукожить":)Текст(:spoilerend:)"""

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" in result
    assert "Раскукожить</a></span></div>" in result


def test_collapse_text(make_html: Callable[[str], str]) -> None:
    text = """бла-бла-бла (:spoiler collapsetext="Скукожить":)Текст(:spoilerend:)"""

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" in result
    assert "Скукожить</a>" in result


def test_expand_collapse_text(make_html: Callable[[str], str]) -> None:
    text = """бла-бла-бла (:spoiler expandtext="Раскукожить" collapsetext="Скукожить":)Текст(:spoilerend:)"""

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" in result
    assert "Раскукожить</a></span></div>" in result
    assert "Скукожить</a>" in result


def test_inline(make_html: Callable[[str], str]) -> None:
    text = "бла-бла-бла (:spoiler inline:)Текст(:spoilerend:)"

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" not in result
    assert "<span><span" in result


def test_inline_expand_text(make_html: Callable[[str], str]) -> None:
    text = (
        """бла-бла-бла (:spoiler expandtext="Раскукожить" inline:)Текст(:spoilerend:)"""
    )

    result = make_html(text)

    assert "бла-бла-бла" in result
    assert "Текст</div></div></div>" not in result
    assert "<span><span" in result
    assert """<a href="#">Раскукожить</a>""" in result
