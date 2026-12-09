"""Tests for the TestPage plugin adding a new page type."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import (
    WikiDocument,
    createNotesTree,
    loadNotesTree,
)
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.factoryselector import FactorySelector
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.unknownpagetype import UnknownPageTypeFactory


@pytest.fixture(autouse=True)
def close_wiki(application: Application, wikiroot: WikiDocument) -> Iterator[None]:
    """
    The wiki opened by a test is closed on teardown.

    The fixture depends on the wiki so that the pages are closed before the
    temporary directory with the wiki is removed.
    """
    yield

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def testpage_plugin(
    main_window: MainWindow, plugins_loader: Callable[..., PluginsLoader]
) -> PluginsLoader:
    """TestPage plugin loaded from the test data directory."""
    return plugins_loader("testdata/plugins/testpage")


def test_plugin_load(testpage_plugin: PluginsLoader) -> None:
    """The only plugin from the directory is loaded."""
    assert len(testpage_plugin) == 1


def test_add_remove_factory(
    testpage_plugin: PluginsLoader, wiki_copy: Callable[[str], Path]
) -> None:
    """The page factory is registered and unregistered together with the plugin."""
    plugin = testpage_plugin["TestPage"]

    wikiroot = loadNotesTree(wiki_copy("testdata/samplewiki"))

    test_page = wikiroot["Типы страниц/TestPage"]
    assert test_page.getTypeString() == plugin.TestPageFactory().getPageTypeString()

    assert (
        type(FactorySelector.getFactory(test_page.getTypeString()))
        is plugin.TestPageFactory
    )

    testpage_plugin.clear()
    assert (
        type(FactorySelector.getFactory(test_page.getTypeString()))
        is UnknownPageTypeFactory
    )

    testpage_plugin.load(["testdata/plugins/testpage"])

    assert (
        type(FactorySelector.getFactory(test_page.getTypeString()))
        is plugin.TestPageFactory
    )


def test_page_view(
    testpage_plugin: PluginsLoader, application: Application, wikiroot: WikiDocument
) -> None:
    """The plugin page type uses its own page view."""
    plugin = testpage_plugin["TestPage"]

    wikiroot = createNotesTree(wikiroot.path)
    test_page = plugin.TestPageFactory().create(wikiroot, "Страница 1", [])

    application.wikiroot = wikiroot
    application.selectedPage = test_page

    pageview = application.mainWindow.pagePanel.pageView

    assert type(pageview) is plugin.TestPageView


def test_load_content(
    testpage_plugin: PluginsLoader, application: Application, wikiroot: WikiDocument
) -> None:
    """The page content is loaded into the page view."""
    plugin = testpage_plugin["TestPage"]

    wikiroot = createNotesTree(wikiroot.path)
    test_page = plugin.TestPageFactory().create(wikiroot, "Страница 1", [])

    test_page.content = "Абырвалг"

    application.wikiroot = wikiroot
    application.selectedPage = test_page

    pageview = application.mainWindow.pagePanel.pageView
    pageContent = pageview.text.GetValue()

    assert pageContent == "Абырвалг"


def test_change_content(
    testpage_plugin: PluginsLoader, application: Application, wikiroot: WikiDocument
) -> None:
    """The page content changed in the page view is stored on the disk."""
    plugin = testpage_plugin["TestPage"]

    wikiroot = createNotesTree(wikiroot.path)
    test_page = plugin.TestPageFactory().create(wikiroot, "Страница 1", [])
    test_page.content = "Абырвалг"

    application.wikiroot = wikiroot
    application.selectedPage = test_page

    pageview = application.mainWindow.pagePanel.pageView
    pageview.text.SetValue("Бла-бла-бла")

    application.selectedPage = None
    application.wikiroot = None

    wikiroot_other = loadNotesTree(wikiroot.path)
    application.wikiroot = wikiroot_other
    application.selectedPage = wikiroot_other["Страница 1"]

    pageview = application.mainWindow.pagePanel.pageView
    pageContent = pageview.text.GetValue()

    assert pageContent == "Бла-бла-бла"
