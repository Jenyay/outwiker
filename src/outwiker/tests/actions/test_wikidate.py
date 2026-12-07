"""Tests for the actions inserting the (:crdate:) and (:eddate:) commands."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.actions.dates import (
    WikiDateCreationAction,
    WikiDateEditionAction,
)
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
def wiki_page(
    application: Application, main_window: MainWindow, wikiroot: WikiDocument
) -> Iterator[WikiPage]:
    """
    Wiki with the empty wiki page opened in the application.

    The application state is reset on teardown.
    """
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    page.content = ""

    application.wikiroot = wikiroot

    yield page

    application.selectedPage = None
    application.wikiroot = None


def _save_page(application: Application, page: WikiPage) -> None:
    """Switch the page away and back to save its content."""
    application.selectedPage = None
    application.selectedPage = page


def _set_format(dialog) -> int:
    """Set the date format in the dialog."""
    dialog.Value = "%d - %m - %Y"
    return wx.ID_OK


def test_cancel_crdate(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:crdate:) command is not inserted when the dialog is cancelled."""
    Tester.dialogTester.appendCancel()
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateCreationAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == ""


def test_cancel_eddate(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:eddate:) command is not inserted when the dialog is cancelled."""
    Tester.dialogTester.appendCancel()
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateEditionAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == ""


def test_empty_crdate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:crdate:) command without the format is inserted."""
    Tester.dialogTester.appendOk()
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateCreationAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "(:crdate:)"


def test_empty_eddate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:eddate:) command without the format is inserted."""
    Tester.dialogTester.appendOk()
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateEditionAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "(:eddate:)"


def test_set_format_crdate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:crdate:) command with the format from the dialog is inserted."""
    Tester.dialogTester.append(_set_format)
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateCreationAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == '(:crdate format="%d - %m - %Y":)'


def test_set_format_eddate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:eddate:) command with the format from the dialog is inserted."""
    Tester.dialogTester.append(_set_format)
    application.selectedPage = wiki_page
    action_controller.getAction(WikiDateEditionAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == '(:eddate format="%d - %m - %Y":)'


def test_append_crdate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:crdate:) command is appended to the end of the text."""
    Tester.dialogTester.appendOk()
    text = "Абырвалг "
    wiki_page.content = text

    application.selectedPage = wiki_page
    application.mainWindow.pagePanel.pageView.codeEditor.SetSelection(
        len(text), len(text)
    )

    action_controller.getAction(WikiDateCreationAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "Абырвалг (:crdate:)"


def test_append_eddate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:eddate:) command is appended to the end of the text."""
    Tester.dialogTester.appendOk()
    text = "Абырвалг "
    wiki_page.content = text

    application.selectedPage = wiki_page
    application.mainWindow.pagePanel.pageView.codeEditor.SetSelection(
        len(text), len(text)
    )

    action_controller.getAction(WikiDateEditionAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "Абырвалг (:eddate:)"


def test_replace_crdate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:crdate:) command replaces the selected text."""
    Tester.dialogTester.appendOk()
    text = "ЫЫЫ Абырвалг"
    wiki_page.content = text

    application.selectedPage = wiki_page
    application.mainWindow.pagePanel.pageView.codeEditor.SetSelection(0, 3)

    action_controller.getAction(WikiDateCreationAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "(:crdate:) Абырвалг"


def test_replace_eddate_01(
    application: Application,
    action_controller: ActionController,
    wiki_page: WikiPage,
) -> None:
    """The (:eddate:) command replaces the selected text."""
    Tester.dialogTester.appendOk()
    text = "ЫЫЫ Абырвалг"
    wiki_page.content = text

    application.selectedPage = wiki_page
    application.mainWindow.pagePanel.pageView.codeEditor.SetSelection(0, 3)

    action_controller.getAction(WikiDateEditionAction.stringId).run(None)

    _save_page(application, wiki_page)

    assert Tester.dialogTester.count == 0
    assert wiki_page.content == "(:eddate:) Абырвалг"
