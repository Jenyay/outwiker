"""Tests for the action setting the style of the list item."""

from collections.abc import Iterator
from dataclasses import dataclass

import pytest
import wx

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.actions.listitemstyle import ListItemStyleAction
from outwiker.pages.wiki.gui.listitemstyledialog import ListItemStyleDialog
from outwiker.pages.wiki.wikipage import WikiPageFactory


@dataclass(frozen=True)
class SingleTestParams:
    """Parameters of a single iteration of the test."""

    init_text: str
    init_position: int
    dialog_selection: int
    dialog_result: int
    expected_text: str
    expected_position: int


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

    The application state is reset on teardown.
    """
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
    """Action setting the list item style."""
    return application.actionController.getAction(ListItemStyleAction.stringId)


def test_all(application: Application, wiki: WikiDocument) -> None:
    """The style of the list item is set for the different initial positions."""
    params = [
        SingleTestParams(
            init_text="",
            init_position=0,
            dialog_selection=0,
            dialog_result=wx.ID_CANCEL,
            expected_text="",
            expected_position=0,
        ),
        SingleTestParams(
            init_text="",
            init_position=0,
            dialog_selection=0,
            dialog_result=wx.ID_OK,
            expected_text="* ",
            expected_position=2,
        ),
        SingleTestParams(
            init_text="",
            init_position=0,
            dialog_selection=1,
            dialog_result=wx.ID_OK,
            expected_text="* [ ] ",
            expected_position=6,
        ),
        SingleTestParams(
            init_text="bla-bla-bla",
            init_position=3,
            dialog_selection=1,
            dialog_result=wx.ID_OK,
            expected_text="* [ ] bla-bla-bla",
            expected_position=3 + 6,
        ),
        SingleTestParams(
            init_text="bla-bla-bla",
            init_position=11,
            dialog_selection=1,
            dialog_result=wx.ID_OK,
            expected_text="* [ ] bla-bla-bla",
            expected_position=11 + 6,
        ),
        SingleTestParams(
            init_text="* bla-bla-bla",
            init_position=2,
            dialog_selection=1,
            dialog_result=wx.ID_OK,
            expected_text="* [ ] bla-bla-bla",
            expected_position=6,
        ),
        SingleTestParams(
            init_text="** bla-bla-bla",
            init_position=3,
            dialog_selection=1,
            dialog_result=wx.ID_OK,
            expected_text="** [ ] bla-bla-bla",
            expected_position=7,
        ),
        SingleTestParams(
            init_text="** bla-bla-bla",
            init_position=3,
            dialog_selection=0,
            dialog_result=wx.ID_OK,
            expected_text="** bla-bla-bla",
            expected_position=3,
        ),
    ]

    for param in params:

        def dialog_func(dialog: ListItemStyleDialog, param=param):
            dialog.SetSelection(param.dialog_selection)
            return param.dialog_result

        Tester.dialogTester.append(dialog_func)

        editor = _get_code_editor(application)
        editor.SetText(param.init_text)
        editor.SetCurrentPosition(param.init_position)
        _get_action(application).run(None)

        result = editor.GetText()
        assert result == param.expected_text
