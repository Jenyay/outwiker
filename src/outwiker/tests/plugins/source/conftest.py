"""Shared fixtures for the Source plugin tests."""

from collections.abc import Callable, Iterator
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator


@pytest.fixture
def config(plugin_loader: PluginsLoader, application: Application) -> Iterator[Any]:
    """Source plugin configuration with an empty config section."""
    plugin_config = plugin_loader["Source"].config

    application.config.remove_section(plugin_config.section)

    yield plugin_config

    application.config.remove_section(plugin_config.section)


@pytest.fixture
def make_html(
    application: Application,
    single_wiki_page: WikiPage,
) -> Callable[[str], str]:
    """Function generating the page HTML for the given wiki notation."""

    def _make_html(text: str) -> str:
        single_wiki_page.content = text
        generator = HtmlGenerator(single_wiki_page, application)
        return generator.makeHtml(Style().getPageStyle(single_wiki_page))

    return _make_html
