"""Tests for the advanced style action of the wiki page."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.actions.wikistyle import WikiStyleAdvancedAction
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wiki(
    application: Application, main_window: MainWindow, tmp_path: Path
) -> Iterator[WikiDocument]:
    """
    Wiki with a single page opened in the application.

    The recent colors are reset to the default. The application state is
    reset on teardown.
    """
    wikiroot = createNotesTree(tmp_path)

    config = GeneralGuiConfig(application.config)
    config.recentTextColors.remove_option()
    config.recentBackgroundColors.remove_option()

    page = WikiPageFactory().create(wikiroot, "wiki", [])

    application.wikiroot = wikiroot
    application.selectedPage = page

    Tester.dialogTester.clear()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


def _get_code_editor(application: Application):
    return application.mainWindow.pagePanel.pageView.codeEditor


def _get_action(application: Application):
    return application.actionController.getAction(WikiStyleAdvancedAction.stringId)


def test_empty(application: Application, wiki: WikiDocument):
    """Apply an empty style to an empty editor."""
    Tester.dialogTester.appendOk()
    _get_action(application).run(None)

    result_right = """%%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_color_named(application: Application, wiki: WikiDocument):
    """Apply a named color to an empty editor."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.RED)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%red%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_color(application: Application, wiki: WikiDocument):
    """Apply a custom color to an empty editor."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.Colour(10, 20, 30))
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%color="#0a141e"%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_bgcolor_named(application: Application, wiki: WikiDocument):
    """Apply a named background color to an empty editor."""

    def dialog_func(dialog):
        dialog.setBackgroundColor(wx.RED)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%bg-red%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_bgcolor(application: Application, wiki: WikiDocument):
    """Apply a custom background color to an empty editor."""

    def dialog_func(dialog):
        dialog.setBackgroundColor(wx.Colour(10, 20, 30))
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%bgcolor="#0a141e"%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_custom_CSS(application: Application, wiki: WikiDocument):
    """Apply custom CSS to an empty editor."""

    def dialog_func(dialog):
        dialog.setCustomCSS("font-weight: bold;")
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%style="font-weight: bold;"%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_empty_editor_set_many_params(application: Application, wiki: WikiDocument):
    """Apply several parameters to an empty editor."""

    def dialog_func(dialog):
        dialog.setCustomCSS("font-weight: bold;")
        dialog.setBackgroundColor(wx.RED)
        dialog.setTextColor(wx.BLUE)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    result_right = """%blue bg-red style="font-weight: bold;"%

%%"""
    result = _get_code_editor(application).GetText()

    assert result == result_right


def test_incapsulate_block_01(application: Application, wiki: WikiDocument):
    """Wrap a block of text with a style."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.BLUE)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)

    text = "Блок текста"
    editor = _get_code_editor(application)
    editor.SetText(text)
    editor.SetSelection(0, len(text))
    _get_action(application).run(None)

    result_right = """%blue%
Блок текста
%%"""
    result = editor.GetText()

    assert result == result_right


def test_incapsulate_block_02(application: Application, wiki: WikiDocument):
    """Wrap a part of a block of text with a style."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.BLUE)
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
%blue%
Бла-бла-бла
%%

Еще текст"""
    result = editor.GetText()

    assert result == result_right


def test_incapsulate_block_03(application: Application, wiki: WikiDocument):
    """Wrap a part of a block of text with a style, keeping the following line."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.BLUE)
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
%blue%
Бла-бла-бла
%%
Еще текст"""
    result = editor.GetText()

    assert result == result_right


def test_incapsulate_inline(application: Application, wiki: WikiDocument):
    """Wrap a part of a line with a style."""

    def dialog_func(dialog):
        dialog.setTextColor(wx.BLUE)
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)

    text = "Блок текста бла-бла-бла"
    editor = _get_code_editor(application)
    editor.SetText(text)
    editor.SetSelection(5, 11)
    _get_action(application).run(None)

    result_right = "Блок %blue%текста%% бла-бла-бла"
    result = editor.GetText()

    assert result == result_right


def test_custom_colors(application: Application, wiki: WikiDocument):
    """Check that the recent colors are passed to the dialog."""

    def dialog_func(dialog):
        dialog.setTextColor("#0000ff")
        dialog.setBackgroundColor("#ff0000")
        return wx.ID_OK

    def test_dialog_func(dialog):
        assert dialog.getCustomTextColors()[0] == "#0000ff"
        assert dialog.getCustomBackgroundColors()[0] == "#ff0000"
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func)
    _get_action(application).run(None)

    Tester.dialogTester.append(test_dialog_func)
    _get_action(application).run(None)


def test_custom_colors_several_01(application: Application, wiki: WikiDocument):
    """Check that the most recent colors are passed to the dialog."""

    def dialog_func_01(dialog):
        dialog.setTextColor("#0000ff")
        dialog.setBackgroundColor("#ff0000")
        return wx.ID_OK

    def dialog_func_02(dialog):
        dialog.setTextColor("#0011ff")
        dialog.setBackgroundColor("#ff1100")
        return wx.ID_OK

    def test_dialog_func(dialog):
        assert dialog.getCustomTextColors()[0] == "#0011ff"
        assert dialog.getCustomTextColors()[1] == "#0000ff"
        assert dialog.getCustomBackgroundColors()[0] == "#ff1100"
        assert dialog.getCustomBackgroundColors()[1] == "#ff0000"
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func_01)
    _get_action(application).run(None)

    Tester.dialogTester.append(dialog_func_02)
    _get_action(application).run(None)

    Tester.dialogTester.append(test_dialog_func)
    _get_action(application).run(None)


def test_custom_colors_several_02(application: Application, wiki: WikiDocument):
    """Check that a repeated color stays at the beginning of the list."""

    def dialog_func_01(dialog):
        dialog.setTextColor("#0000ff")
        dialog.setBackgroundColor("#ff0000")
        return wx.ID_OK

    def dialog_func_02(dialog):
        dialog.setTextColor("#0011ff")
        dialog.setBackgroundColor("#ff1100")
        return wx.ID_OK

    def test_dialog_func(dialog):
        assert dialog.getCustomTextColors()[0] == "#0011ff"
        assert dialog.getCustomTextColors()[1] == "#0000ff"
        assert dialog.getCustomBackgroundColors()[0] == "#ff1100"
        assert dialog.getCustomBackgroundColors()[1] == "#ff0000"
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func_01)
    _get_action(application).run(None)

    Tester.dialogTester.append(dialog_func_02)
    _get_action(application).run(None)

    Tester.dialogTester.append(dialog_func_02)
    _get_action(application).run(None)

    Tester.dialogTester.append(test_dialog_func)
    _get_action(application).run(None)


def test_custom_colors_several_03(application: Application, wiki: WikiDocument):
    """Check that the order of recent colors is maintained."""

    def dialog_func_01(dialog):
        dialog.setTextColor("#0000ff")
        dialog.setBackgroundColor("#ff0000")
        return wx.ID_OK

    def dialog_func_02(dialog):
        dialog.setTextColor("#0011ff")
        dialog.setBackgroundColor("#ff1100")
        return wx.ID_OK

    def test_dialog_func(dialog):
        assert dialog.getCustomTextColors()[0] == "#0000ff"
        assert dialog.getCustomTextColors()[1] == "#0011ff"
        assert dialog.getCustomBackgroundColors()[0] == "#ff0000"
        assert dialog.getCustomBackgroundColors()[1] == "#ff1100"
        return wx.ID_OK

    Tester.dialogTester.append(dialog_func_01)
    _get_action(application).run(None)

    Tester.dialogTester.append(dialog_func_02)
    _get_action(application).run(None)

    Tester.dialogTester.append(dialog_func_01)
    _get_action(application).run(None)

    Tester.dialogTester.append(test_dialog_func)
    _get_action(application).run(None)
