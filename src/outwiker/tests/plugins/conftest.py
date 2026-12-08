"""Common fixtures for the plugin tests."""

from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


def _plugin_dir(request: pytest.FixtureRequest) -> str:
    """Directory of the plugin whose tests request the fixture."""
    return f"plugins/{request.node.path.parent.name}"


@pytest.fixture(scope="module")
def plugin_loader(
    request: pytest.FixtureRequest,
    application: Application,
    plugins_loader: Callable[..., PluginsLoader],
) -> PluginsLoader:
    """
    Plugin under test loaded into the application without the main window.

    The plugin directory is taken from the directory of the test module, so
    the tests do not need a conftest.py of their own. The plugins reacting to
    the wiki parser events and creating no wx objects while loading work
    without the main window; their GUI part is added when a page view is
    created.
    """
    return plugins_loader(_plugin_dir(request))


@pytest.fixture(scope="module")
def plugin_loader_gui(
    request: pytest.FixtureRequest,
    ow_application: OutWikerApplication,
    plugins_loader: Callable[..., PluginsLoader],
) -> PluginsLoader:
    """
    Plugin under test loaded into the application with the main window.

    The main window is required by the plugins that create wx objects or
    register GUI actions while loading (the Sessions plugin creates a
    wx.Menu in its GUI creator, for example).
    """
    return plugins_loader(_plugin_dir(request))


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


@pytest.fixture
def parser(
    application: Application,
    single_wiki_page: WikiPage,
) -> Parser:
    """Wiki parser of the single page used by the tests."""
    return ParserFactory().make(single_wiki_page, application)
