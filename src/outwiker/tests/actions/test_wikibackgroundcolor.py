"""Tests for the action setting the text background color of the wiki page."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.actions.polyactionsid import TEXT_BACKGROUND_COLOR_STR_ID
from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def action_controller(
    application: Application, main_window: MainWindow
) -> ActionController:
    """Controller of the application actions."""
    controller = application.actionController
    assert controller is not None
    return controller


@pytest.fixture
def wiki(
    application: Application,
    main_window: MainWindow,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with a single page opened in the application.

    The recent colors are reset to the default. The application state is
    reset on teardown.
    """
    config = GeneralGuiConfig(application.config)
    config.recentBackgroundColors.remove_option()

    WikiPageFactory().create(wikiroot, "wiki", [])
    application.wikiroot = wikiroot
    application.selectedPage = wikiroot["wiki"]

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def _get_code_editor(application: Application):
    """Code editor of the opened page."""
    return application.mainWindow.pagePanel.pageView.codeEditor


def _get_action(application: Application):
    """Action setting the text background color."""
    return application.actionController.getAction(TEXT_BACKGROUND_COLOR_STR_ID)


def test_empty_editor_set_color_named(
    application: Application, wiki: WikiDocument
) -> None:
    """Apply a named background color to an empty editor."""

    def dialog_func(dialog):
        colordata = wx.ColourData()
        colordata.SetColour(wx.RED)
        dialog.SetDataForTest(colordata)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%bg-red%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_color(application: Application, wiki: WikiDocument) -> None:
    """Apply a custom background color to an empty editor."""

    def dialog_func(dialog):
        colordata = wx.ColourData()
        colordata.SetColour(wx.Colour(10, 20, 30))
        dialog.SetDataForTest(colordata)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%bgcolor=#0a141e%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_incapsulate_inline(application: Application, wiki: WikiDocument) -> None:
    """Wrap a part of a line with a background color."""

    def dialog_func(dialog):
        colordata = wx.ColourData()
        colordata.SetColour(wx.BLUE)
        dialog.SetDataForTest(colordata)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)

    text = "Блок текста бла-бла-бла"
    editor = _get_code_editor(application)
    editor.SetText(text)
    editor.SetSelection(5, 11)
    _get_action(application).run(None)

    result_right = "Блок %bg-blue%текста%% бла-бла-бла"
    result = editor.GetText()

    assert result == result_right


def test_incapsulate_block_01(application: Application, wiki: WikiDocument) -> None:
    """Wrap a part of a block of text with a background color."""

    def dialog_func(dialog):
        colordata = wx.ColourData()
        colordata.SetColour(wx.BLUE)
        dialog.SetDataForTest(colordata)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)

    text = """Блок текста
Бла-бла-бла

Еще текст"""
    editor = _get_code_editor(application)
    editor.SetText(text)
    editor.SetSelection(12, 23)
    _get_action(application).run(None)

    result_right = """Блок текста
%bg-blue%
Бла-бла-бла
%%

Еще текст"""
    result = editor.GetText()

    assert result == result_right


def test_incapsulate_block_02(application: Application, wiki: WikiDocument) -> None:
    """Wrap a part of a block of text, keeping the following line."""

    def dialog_func(dialog):
        colordata = wx.ColourData()
        colordata.SetColour(wx.BLUE)
        dialog.SetDataForTest(colordata)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)

    text = """Блок текста
Бла-бла-бла
Еще текст"""
    editor = _get_code_editor(application)
    editor.SetText(text)
    editor.SetSelection(12, 23)
    _get_action(application).run(None)

    result_right = """Блок текста
%bg-blue%
Бла-бла-бла
%%
Еще текст"""
    result = editor.GetText()

    assert result == result_right
