"""Tests for the action searching all the pages of the wiki."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.actions.globalsearch import GlobalSearchAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController


@pytest.fixture
def action_controller(ow_application: OutWikerApplication) -> ActionController:
    """
    Controller of the main window with all the actions registered.

    The tests take the actions from the registry, so the main window has to be
    created before the controller is read.
    """
    controller = ow_application.application.actionController
    assert controller is not None
    return controller


@pytest.fixture
def wiki(
    application: Application,
    main_window: MainWindow,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Empty wiki opened in the application without the selected page.

    The errors counter is reset before the test and the application state is
    reset on teardown.
    """
    main_window.toaster.counter.clear()

    application.wikiroot = wikiroot
    application.selectedPage = None

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def test_none_wiki(
    application: Application, action_controller: ActionController
) -> None:
    """The action does not fail when the wiki is not opened."""
    application.wikiroot = None
    action_controller.getAction(GlobalSearchAction.stringId).run(None)


def test_empty_wiki(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The search page is created in an empty wiki and becomes selected."""
    assert len(application.wikiroot.children) == 0

    action_controller.getAction(GlobalSearchAction.stringId).run(None)

    assert len(application.wikiroot.children) == 1
    assert application.selectedPage == application.wikiroot.children[0]


def test_read_only(
    application: Application,
    action_controller: ActionController,
    main_window: MainWindow,
    wiki: WikiDocument,
) -> None:
    """The search page is not created in a readonly wiki."""
    application.wikiroot.readonly = True

    main_window.toaster.counter.clear()

    action_controller.getAction(GlobalSearchAction.stringId).run(None)

    assert len(application.wikiroot.children) == 0
    assert main_window.toaster.counter.showErrorCount == 1


def test_exec_several_times(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The repeated runs do not create several search pages."""
    action_controller.getAction(GlobalSearchAction.stringId).run(None)
    action_controller.getAction(GlobalSearchAction.stringId).run(None)
    action_controller.getAction(GlobalSearchAction.stringId).run(None)

    assert len(application.wikiroot.children) == 1
