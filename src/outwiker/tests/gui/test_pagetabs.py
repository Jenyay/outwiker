"""Tests for the view tabs (Wiki / Preview)."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.defines import PAGE_MODE_PREVIEW, PAGE_MODE_TEXT
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wikiroot_with_pages(
    application: Application, wikiroot: WikiDocument
) -> Iterator[WikiDocument]:
    """Wiki with two pages, opened in the application. It is closed after the test."""
    WikiPageFactory().create(wikiroot, "Викистраница", [])
    HtmlPageFactory().create(wikiroot, "HTML-страница", [])
    application.wikiroot = wikiroot
    application.selectedPage = None
    Tester.dialogTester.clear()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


@pytest.fixture
def config(application: Application) -> Iterator[GeneralGuiConfig]:
    """Configuration without the page tab option (the default is used)."""
    config = GeneralGuiConfig(application.config)
    config.pageTab.remove_option()

    yield config

    config.pageTab.remove_option()


def _get_page_mode(main_window: MainWindow) -> int:
    return main_window.pagePanel.pageView.GetPageMode()


def _set_page_mode(main_window: MainWindow, index: int) -> None:
    main_window.pagePanel.pageView.SetPageMode(index)
    wx.GetApp().Yield()


def test_default_empty_content(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Empty pages open the code tab by default."""
    # Page contents are empty. Code tab is selected.
    wikiroot_with_pages["Викистраница"].content = ""
    wikiroot_with_pages["HTML-страница"].content = ""

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_recent_empty_content(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Empty pages open the code tab with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    # Page contents are empty. Code tab is selected.
    wikiroot_with_pages["Викистраница"].content = ""
    wikiroot_with_pages["HTML-страница"].content = ""

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_default_not_empty_content(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Non-empty pages open the preview tab by default."""
    # Page contents are not empty. Preview tab is selected.
    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_recent_not_empty_content(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Non-empty pages open the preview tab with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    # Page contents are not empty. Preview tab is selected.
    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_default_recent_used_tab_wiki_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The code tab used on a wiki page is kept after switching away by default."""
    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["Викистраница"]
    _set_page_mode(main_window, PAGE_MODE_TEXT)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_recent_recent_used_tab_wiki_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The code tab used on a wiki page is kept after switching away with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["Викистраница"]
    _set_page_mode(main_window, PAGE_MODE_TEXT)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_default_recent_used_tab_html_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The code tab used on an HTML page is kept after switching away by default."""
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    _set_page_mode(main_window, PAGE_MODE_TEXT)

    # Switch to wiki page and come back to HTML page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_recent_recent_used_tab_html_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The code tab used on an HTML page is kept after switching away with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    _set_page_mode(main_window, PAGE_MODE_TEXT)

    # Switch to wiki page and come back to HTML page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_default_recent_used_tab_wiki_02(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The preview tab used on an empty wiki page is kept after switching away by default."""
    wikiroot_with_pages["Викистраница"].content = ""

    application.selectedPage = wikiroot_with_pages["Викистраница"]
    _set_page_mode(main_window, PAGE_MODE_PREVIEW)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_recent_recent_used_tab_wiki_02(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The preview tab used on an empty wiki page is kept after switching away with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    wikiroot_with_pages["Викистраница"].content = ""

    application.selectedPage = wikiroot_with_pages["Викистраница"]
    _set_page_mode(main_window, PAGE_MODE_PREVIEW)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_default_recent_used_tab_html_02(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The preview tab used on an HTML page is kept after switching away by default."""
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    _set_page_mode(main_window, PAGE_MODE_PREVIEW)

    # Switch to wiki page and come back to HTML page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_recent_recent_used_tab_html_02(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The preview tab used on an HTML page is kept after switching away with the recent tab option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RECENT

    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    _set_page_mode(main_window, PAGE_MODE_PREVIEW)

    # Switch to wiki page and come back to HTML page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_tab_editor_always_code_empty_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Empty pages always open the code tab with the code option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_CODE

    wikiroot_with_pages["Викистраница"].content = ""
    wikiroot_with_pages["HTML-страница"].content = ""

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_tab_editor_always_code_not_empty_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Non-empty pages always open the code tab with the code option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_CODE

    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_tab_editor_always_preview_empty_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Empty pages always open the preview tab with the preview option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RESULT

    wikiroot_with_pages["Викистраница"].content = ""
    wikiroot_with_pages["HTML-страница"].content = ""

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_tab_editor_always_preview_not_empty_01(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """Non-empty pages always open the preview tab with the preview option."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RESULT

    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    wikiroot_with_pages["HTML-страница"].content = "Бла-бла-бла"

    # Select wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to wiki page
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    # Switch to HTML page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW


def test_recent_used_tab_code_wiki(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The code tab forced by the code option is kept after switching away."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_CODE
    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    application.selectedPage = wikiroot_with_pages["Викистраница"]

    assert _get_page_mode(main_window) == PAGE_MODE_TEXT

    _set_page_mode(main_window, PAGE_MODE_PREVIEW)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_TEXT


def test_recent_used_tab_preview_wiki(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: GeneralGuiConfig,
) -> None:
    """The preview tab forced by the preview option is kept after switching away."""
    config.pageTab.value = GeneralGuiConfig.PAGE_TAB_RESULT
    wikiroot_with_pages["Викистраница"].content = "Бла-бла-бла"
    application.selectedPage = wikiroot_with_pages["Викистраница"]

    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW

    _set_page_mode(main_window, PAGE_MODE_TEXT)

    # Switch to HTML page and come back to wiki page
    application.selectedPage = wikiroot_with_pages["HTML-страница"]
    application.selectedPage = wikiroot_with_pages["Викистраница"]
    assert _get_page_mode(main_window) == PAGE_MODE_PREVIEW
