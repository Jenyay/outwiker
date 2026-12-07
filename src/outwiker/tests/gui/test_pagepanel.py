"""Tests for the panel with the main content of a page."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.emptypageview import ClosedTreePanel
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.rootpagepanel import RootPagePanel
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.html.htmlpageview import HtmlPageView
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.search.searchpanel import SearchPanel
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.text.textpanel import TextPanel
from outwiker.pages.wiki.wikipage import WikiPageFactory
from outwiker.pages.wiki.wikipageview import WikiPageView


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with two pages of each page type."""
    TextPageFactory().create(wikiroot, "Текстовая страница", [])
    TextPageFactory().create(wikiroot, "Текстовая страница 2", [])

    HtmlPageFactory().create(wikiroot, "HTML-страница", [])
    HtmlPageFactory().create(wikiroot, "HTML-страница 2", [])

    WikiPageFactory().create(wikiroot, "Викистраница", [])
    WikiPageFactory().create(wikiroot, "Викистраница 2", [])

    SearchPageFactory().create(wikiroot, "Поисковая страница", [])
    SearchPageFactory().create(wikiroot, "Поисковая страница 2", [])

    return wikiroot


@pytest.fixture(autouse=True)
def cleaner(application: Application) -> Iterator[None]:
    """The wiki is closed after each test."""
    yield

    application.selectedPage = None
    application.wikiroot = None


def _page_view(main_window: MainWindow):
    """View of the page panel."""
    return main_window.pagePanel.pageView


def test_empty(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The page panel shows the root page of the opened wiki."""
    assert type(_page_view(main_window)) is ClosedTreePanel

    application.wikiroot = wikiroot_with_pages
    assert main_window.pagePanel.panel is not None
    assert type(_page_view(main_window)) is RootPagePanel


def test_select(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The view of the page panel depends on the type of the selected page."""
    application.wikiroot = wikiroot_with_pages
    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Текстовая страница"]
    assert type(_page_view(main_window)) is TextPanel

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert type(_page_view(main_window)) is HtmlPageView

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Викистраница"]
    assert type(_page_view(main_window)) is WikiPageView

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Поисковая страница"]
    assert type(_page_view(main_window)) is SearchPanel

    wikiroot_with_pages.selectedPage = None
    assert type(_page_view(main_window)) is RootPagePanel


def test_select_text_types(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """
    When a page of the same type is selected, the control is not recreated,
    but the data is loaded into the old one.
    """
    application.wikiroot = wikiroot_with_pages

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Текстовая страница"]
    currentView = _page_view(main_window)

    assert currentView is not None
    assert type(currentView) is TextPanel

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Текстовая страница 2"]
    assert currentView == _page_view(main_window)


def test_select_html_types(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """
    When a page of the same type is selected, the control is not recreated,
    but the data is loaded into the old one.
    """
    application.wikiroot = wikiroot_with_pages

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["HTML-страница"]
    currentView = _page_view(main_window)

    assert currentView is not None
    assert type(currentView) is HtmlPageView

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["HTML-страница 2"]
    assert currentView == _page_view(main_window)


def test_select_wiki_types(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """
    When a page of the same type is selected, the control is not recreated,
    but the data is loaded into the old one.
    """
    application.wikiroot = wikiroot_with_pages

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Викистраница"]
    currentView = _page_view(main_window)

    assert currentView is not None
    assert type(currentView) is WikiPageView

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Викистраница 2"]
    assert currentView == _page_view(main_window)


def test_select_search_types(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """
    When a page of the same type is selected, the control is not recreated,
    but the data is loaded into the old one.
    """
    application.wikiroot = wikiroot_with_pages

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Поисковая страница"]
    currentView = _page_view(main_window)

    assert currentView is not None
    assert type(currentView) is SearchPanel

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Поисковая страница 2"]
    assert currentView == _page_view(main_window)


def test_load_selected(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Opening a wiki with an already selected page shows the page."""
    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Текстовая страница"]

    application.wikiroot = wikiroot_with_pages
    assert type(_page_view(main_window)) is TextPanel


def test_reload(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The page panel is restored when the wiki is opened again."""
    application.wikiroot = wikiroot_with_pages
    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Текстовая страница"]
    assert type(_page_view(main_window)) is TextPanel

    # "Close" the wiki
    application.wikiroot = None
    assert type(_page_view(main_window)) is ClosedTreePanel

    # Open it again
    application.wikiroot = wikiroot_with_pages
    assert type(_page_view(main_window)) is TextPanel
