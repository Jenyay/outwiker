"""Tests for the web page type of the WebPage plugin."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage, createNotesTree, loadNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.factoryselector import FactorySelector
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.unknownpagetype import UnknownPageTypeFactory


@pytest.fixture(scope="module")
def ow_application(ow_application_factory) -> OutWikerApplication:
    """Main window with the page tree, the plugin adds its GUI to it."""
    return ow_application_factory(createTreePanel=True)


@pytest.fixture
def webpage_loader(ow_application: OutWikerApplication) -> Iterator[PluginsLoader]:
    """
    Webpage plugin loaded for a single test.

    Some tests unload the plugin, so the loader cannot be shared between the
    tests of the module.
    """
    application = ow_application.application
    assert application is not None

    loader = PluginsLoader(application)
    loader.load(["plugins/webpage"])

    yield loader

    loader.clear()


@pytest.fixture
def web_page(
    application: Application,
    webpage_loader: PluginsLoader,
    tmp_path: Path,
) -> Iterator[WikiPage]:
    """Wiki with a single page of the web page type created for the test."""
    from webpage.webnotepage import WebPageFactory

    wikiroot = createNotesTree(tmp_path)
    test_page = WebPageFactory().create(wikiroot, "Страница 1", [])

    yield test_page

    application.selectedPage = None
    application.wikiroot = None


def test_plugin_load(webpage_loader: PluginsLoader) -> None:
    assert len(webpage_loader) == 1


def test_create(web_page: WikiPage, webpage_loader: PluginsLoader) -> None:
    from webpage.webnotepage import WebPageFactory

    factory = WebPageFactory()

    assert web_page.getTypeString() == factory.getPageTypeString()

    assert type(FactorySelector.getFactory(web_page.getTypeString())) is WebPageFactory

    webpage_loader.clear()
    assert (
        type(FactorySelector.getFactory(web_page.getTypeString()))
        is UnknownPageTypeFactory
    )

    webpage_loader.load(["plugins/webpage"])

    assert type(FactorySelector.getFactory(web_page.getTypeString())) is WebPageFactory


def test_clear_01(
    application: Application, web_page: WikiPage, webpage_loader: PluginsLoader
) -> None:
    application.wikiroot = web_page.root
    application.selectedPage = web_page

    webpage_loader.clear()


def test_clear_02(
    application: Application, web_page: WikiPage, webpage_loader: PluginsLoader
) -> None:
    application.wikiroot = web_page.root
    application.selectedPage = web_page
    application.selectedPage = None

    webpage_loader.clear()


def test_page_view(
    application: Application, main_window: MainWindow, web_page: WikiPage
) -> None:
    from webpage.gui.webpageview import WebPageView

    application.wikiroot = web_page.root
    application.selectedPage = web_page

    pageview = main_window.pagePanel.pageView
    assert type(pageview) is WebPageView


def test_load_content(
    application: Application, main_window: MainWindow, web_page: WikiPage
) -> None:
    web_page.content = "Абырвалг"

    application.wikiroot = web_page.root
    application.selectedPage = web_page

    pageview = main_window.pagePanel.pageView
    page_content = pageview.codeEditor.GetText()

    assert page_content == "Абырвалг"


def test_change_content(
    application: Application, main_window: MainWindow, web_page: WikiPage
) -> None:
    web_page.content = "Абырвалг"

    application.wikiroot = web_page.root
    application.selectedPage = web_page

    pageview = main_window.pagePanel.pageView
    pageview.codeEditor.SetText("Бла-бла-бла")
    pageview.Save()

    application.selectedPage = None
    application.wikiroot = None

    wikiroot_other = loadNotesTree(web_page.root.path)
    application.wikiroot = wikiroot_other
    application.selectedPage = wikiroot_other["Страница 1"]

    pageview = main_window.pagePanel.pageView
    page_content = pageview.codeEditor.GetText()

    assert page_content == "Бла-бла-бла"
