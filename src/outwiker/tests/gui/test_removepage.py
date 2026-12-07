"""Tests for removing the pages through the application interface."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.api.app.tree import removePage
from outwiker.api.core.tree import WikiDocument
from outwiker.app.actions.removepage import RemovePageAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages used in the removing tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])

    return wikiroot


@pytest.fixture(autouse=True)
def cleaner(application: Application, main_window: MainWindow) -> Iterator[None]:
    """The queued dialogs and the error counter are reset around each test."""
    Tester.dialogTester.clear()
    main_window.toaster.counter.clear()

    yield

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()
    main_window.toaster.counter.clear()


def test_command_remove_01(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The page is not removed when the user answers "No"."""
    Tester.dialogTester.appendNo()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    removePage(wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is not None


def test_command_remove_02(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The selected page is removed when the user answers "Yes"."""
    Tester.dialogTester.appendYes()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    removePage(wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is None


def test_command_remove_03(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The page is removed when no page is selected."""
    Tester.dialogTester.appendYes()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = None

    removePage(wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is None


def test_command_remove_04(wikiroot_with_pages: WikiDocument) -> None:
    """The page is removed when the wiki is not opened in the application."""
    Tester.dialogTester.appendYes()

    removePage(wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is None


def test_command_remove_05_readonly(wikiroot_with_pages: WikiDocument) -> None:
    """A read-only page is not removed."""
    Tester.dialogTester.appendOk()
    wikiroot_with_pages["Страница 1"].readonly = True

    removePage(wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is not None


def test_command_remove_06(wikiroot_with_pages: WikiDocument) -> None:
    """A nested page is removed and its parent is kept."""
    Tester.dialogTester.appendYes()

    removePage(wikiroot_with_pages["Страница 2/Страница 3"])

    assert wikiroot_with_pages["Страница 2/Страница 3"] is None
    assert wikiroot_with_pages["Страница 2"] is not None


def test_command_remove_08_root(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """Removing the wiki root shows an error."""
    # Tester.dialogTester.appendYes()

    removePage(wikiroot_with_pages)

    # assert Tester.dialogTester.count == 0
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_remove_07_ioerror(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """An error is shown when the page cannot be removed."""

    def remove_before_remove(dialog) -> int:
        wikiroot_with_pages["Страница 2/Страница 3"].remove()
        # Report about the removing error
        Tester.dialogTester.appendOk()
        return wx.YES

    Tester.dialogTester.append(remove_before_remove)

    removePage(wikiroot_with_pages["Страница 2/Страница 3"])

    # Make sure that all the messages were shown
    assert main_window.toaster.counter.showErrorCount == 1


def test_action_remove_page_01(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The action does nothing when no page is selected."""
    application.wikiroot = wikiroot_with_pages
    application.selectedPage = None

    application.actionController.getAction(RemovePageAction.stringId).run(None)

    assert wikiroot_with_pages["Страница 1"] is not None
    assert wikiroot_with_pages["Страница 2"] is not None


def test_action_remove_page_02(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The action removes the selected root page."""
    Tester.dialogTester.appendYes()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    application.actionController.getAction(RemovePageAction.stringId).run(None)

    assert wikiroot_with_pages["Страница 1"] is None
    assert wikiroot_with_pages["Страница 2"] is not None


def test_action_remove_page_03(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """The action removes the selected nested page."""
    Tester.dialogTester.appendYes()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 2/Страница 3"]

    application.actionController.getAction(RemovePageAction.stringId).run(None)

    assert wikiroot_with_pages["Страница 2/Страница 3"] is None
    assert wikiroot_with_pages["Страница 2"] is not None
