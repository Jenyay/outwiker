"""Tests for the HTML page view."""

import os
from collections.abc import Iterator

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.defines import PAGE_MODE_PREVIEW, PAGE_MODE_TEXT, PAGE_RESULT_HTML
from outwiker.gui.rootpagepanel import RootPagePanel
from outwiker.gui.texteditor import TextEditor
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.html.htmlpageview import HtmlPageView
from outwiker.utilites.textfile import readTextFile


@pytest.fixture(autouse=True)
def _reset_events(application: Application, main_window: MainWindow) -> Iterator[None]:
    """
    Clear the page processing handlers before and after the test.

    The application is shared between the tests of the module, so the
    handlers added by a test should not leak into the next one.
    """
    application.onPostprocessing.clear()
    application.onPreprocessing.clear()

    yield

    application.onPostprocessing.clear()
    application.onPreprocessing.clear()


@pytest.fixture
def wiki(application: Application, wikiroot: WikiDocument) -> Iterator[WikiDocument]:
    """Wiki with two HTML pages. It is not opened in the application."""
    HtmlPageFactory().create(wikiroot, "HTML-страница", [])
    HtmlPageFactory().create(wikiroot, "HTML-страница 2", [])

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def _get_page_view(application: Application):
    return application.mainWindow.pagePanel.pageView


def _get_code_editor(application: Application) -> TextEditor:
    return _get_page_view(application).codeEditor


def _on_postprocessing(page, params) -> None:
    params.result += " 111"


def _on_preprocessing(page, params) -> None:
    params.result += " 000"


def test_type(application: Application, wiki: WikiDocument):
    """The page view depends on the selected page."""
    application.wikiroot = wiki
    assert isinstance(_get_page_view(application), RootPagePanel)

    application.selectedPage = wiki["HTML-страница"]
    assert isinstance(_get_page_view(application), HtmlPageView)

    application.selectedPage = wiki["HTML-страница 2"]
    assert isinstance(_get_page_view(application), HtmlPageView)

    application.selectedPage = None
    assert isinstance(_get_page_view(application), RootPagePanel)


def test_default_selected_page(application: Application, wiki: WikiDocument):
    """The default tab is selected depending on the page content."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]

    # The page is empty, so the code tab is selected by default
    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    wiki["HTML-страница 2"].content = "Бла-бла-бла"
    application.selectedPage = wiki["HTML-страница 2"]

    # The page is NOT empty, so the preview tab is selected by default
    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW


def test_selected_page(application: Application, wiki: WikiDocument):
    """The page mode can be switched between the code and the preview."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]

    # The page is empty, so the code tab is selected by default
    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    _get_page_view(application)._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW

    _get_page_view(application)._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT


def test_invalid_page_index(application: Application, wiki: WikiDocument):
    """An invalid tab index does not change the page mode."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]

    # The page is empty, so the code tab is selected by default
    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    _get_page_view(application)._selectedPageIndex = 100

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    _get_page_view(application)._selectedPageIndex = -1

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    _get_page_view(application)._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW

    _get_page_view(application)._selectedPageIndex = 1000

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW

    _get_page_view(application)._selectedPageIndex = -1

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW


def test_save_page_index(application: Application, wiki: WikiDocument):
    """The selected tab is saved for each page."""
    wiki["HTML-страница"].content = "Бла-бла-бла"
    wiki["HTML-страница 2"].content = "Бла-бла-бла 2"

    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]

    # The preview tab is selected by default at first
    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW

    # Switch to the code tab
    _get_page_view(application)._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX

    application.selectedPage = wiki["HTML-страница"]
    wx.GetApp().Yield()

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    # Switch to another page. The preview tab should be selected again
    application.selectedPage = wiki["HTML-страница 2"]
    wx.GetApp().Yield()

    assert _get_page_view(application).GetPageMode() == HtmlPageView.RESULT_PAGE_INDEX

    # On the return to the previous page the code tab should be selected
    application.selectedPage = wiki["HTML-страница"]
    wx.GetApp().Yield()

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_TEXT

    # When switching to another page, the result HTML tab is selected
    application.selectedPage = wiki["HTML-страница 2"]
    wx.GetApp().Yield()

    assert _get_page_view(application).GetPageMode() == PAGE_MODE_PREVIEW


def test_cursor_position_01(application: Application, wiki: WikiDocument):
    """The cursor position is restored when the page is selected again."""
    application.wikiroot = wiki
    application.selectedPage = None

    wiki["HTML-страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["HTML-страница"]
    _get_code_editor(application).SetSelection(3, 3)

    application.selectedPage = None
    application.selectedPage = wiki["HTML-страница"]
    assert _get_code_editor(application).GetCurrentPosition() == 3


def test_cursor_position_02(application: Application, wiki: WikiDocument):
    """The cursor position at the beginning of the page is restored."""
    application.wikiroot = wiki
    application.selectedPage = None

    wiki["HTML-страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["HTML-страница"]
    _get_code_editor(application).SetSelection(0, 0)

    application.selectedPage = None
    application.selectedPage = wiki["HTML-страница"]
    assert _get_code_editor(application).GetCurrentPosition() == 0


def test_cursor_position_readonly_01(application: Application, wiki: WikiDocument):
    """The cursor position is not changed for a read-only wiki."""
    application.wikiroot = wiki
    application.selectedPage = None

    # Set the cursor to the third position in the source file
    wiki["HTML-страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["HTML-страница"]
    _get_code_editor(application).SetSelection(3, 3)
    application.selectedPage = None

    # Load the wiki in the read-only mode and change the cursor position
    wikiroot_ro = loadNotesTree(wiki.path, readonly=True)
    application.wikiroot = wikiroot_ro
    application.selectedPage = wikiroot_ro["HTML-страница"]
    assert _get_code_editor(application).GetCurrentPosition() == 3
    _get_code_editor(application).SetSelection(0, 0)

    # The cursor position must not change after the return to the page
    application.selectedPage = None
    application.selectedPage = wikiroot_ro["HTML-страница"]
    assert _get_code_editor(application).GetCurrentPosition() == 3


def test_postprocessing_01(application: Application, wiki: WikiDocument):
    """The postprocessing handlers are applied to the result HTML."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]
    application.onPostprocessing += _on_postprocessing

    page_view = _get_page_view(application)

    # The preview tab is selected by default at first
    wx.GetApp().Yield()

    # Switch to the code tab
    page_view._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX
    wx.GetApp().Yield()

    page_view.codeEditor.SetText("Абырвалг")

    # Switch to the result HTML
    page_view._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX
    wx.GetApp().Yield()

    application.onPostprocessing -= _on_postprocessing

    result = readTextFile(os.path.join(wiki["HTML-страница"].path, PAGE_RESULT_HTML))

    assert result.endswith(" 111")


def test_postprocessing_02(application: Application, wiki: WikiDocument):
    """The postprocessing is applied only once per HTML result."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]
    application.onPostprocessing += _on_postprocessing

    page_view = _get_page_view(application)

    # The preview tab is selected by default at first
    wx.GetApp().Yield()

    # Switch to the code tab
    page_view._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX
    wx.GetApp().Yield()

    page_view.codeEditor.SetText("Абырвалг")

    # Switch between the tabs several times
    page_view._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX
    wx.GetApp().Yield()

    page_view._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX
    wx.GetApp().Yield()

    page_view._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX
    wx.GetApp().Yield()

    page_view._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX
    wx.GetApp().Yield()

    application.onPostprocessing -= _on_postprocessing

    result = readTextFile(os.path.join(wiki["HTML-страница"].path, PAGE_RESULT_HTML))

    assert result.endswith(" 111")
    assert not result.endswith(" 111 111")


def test_preprocessing_01(application: Application, wiki: WikiDocument):
    """The preprocessing handlers are applied to the page content."""
    application.wikiroot = wiki
    application.selectedPage = wiki["HTML-страница"]
    application.onPreprocessing += _on_preprocessing

    page_view = _get_page_view(application)

    # The preview tab is selected by default at first
    wx.GetApp().Yield()

    # Switch to the code tab
    page_view._selectedPageIndex = HtmlPageView.CODE_PAGE_INDEX
    wx.GetApp().Yield()

    page_view.codeEditor.SetText("Абырвалг")

    # Switch to the result HTML
    page_view._selectedPageIndex = HtmlPageView.RESULT_PAGE_INDEX
    wx.GetApp().Yield()

    application.onPreprocessing -= _on_preprocessing

    result = readTextFile(os.path.join(wiki["HTML-страница"].path, PAGE_RESULT_HTML))

    assert "Абырвалг 000" in result
