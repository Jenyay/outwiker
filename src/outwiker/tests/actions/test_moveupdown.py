"""Tests for the actions moving the selected page up and down."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.actions.movepagedown import MovePageDownAction
from outwiker.app.actions.movepageup import MovePageUpAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def main_window(ow_application_factory) -> MainWindow:
    """Main window with the pages tree panel created."""
    ow_application = ow_application_factory(createTreePanel=True)
    window = ow_application.getMainWindow()
    assert window is not None
    return window


@pytest.fixture
def action_controller(
    application: Application, main_window: MainWindow
) -> ActionController:
    """
    Controller of the main window with all the actions registered.

    The main window is requested to create it with the pages tree panel before
    the actions are read.
    """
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


def _create_two_pages(wiki: WikiDocument) -> tuple[WikiPage, WikiPage]:
    """Create two root pages and return them."""
    WikiPageFactory().create(wiki, "Страница 1", [])
    WikiPageFactory().create(wiki, "Страница 2", [])
    return wiki["Страница 1"], wiki["Страница 2"]


def _run_action(action_controller: ActionController, action_str: str) -> None:
    """Run the action with the given identifier."""
    action_controller.getAction(action_str).run(None)


def test_none_wiki(
    application: Application,
    action_controller: ActionController,
    main_window: MainWindow,
) -> None:
    """The errors are shown when the wiki is not opened."""
    application.wikiroot = None

    _run_action(action_controller, MovePageUpAction.stringId)
    _run_action(action_controller, MovePageDownAction.stringId)

    assert main_window.toaster.counter.showErrorCount == 2


def test_empty(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """Moving the pages in an empty wiki does not fail."""
    _run_action(action_controller, MovePageUpAction.stringId)
    _run_action(action_controller, MovePageDownAction.stringId)


def test_move_01(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """Moving the pages without the selected page does not fail."""
    _create_two_pages(wiki)

    _run_action(action_controller, MovePageUpAction.stringId)
    _run_action(action_controller, MovePageDownAction.stringId)


def test_move_02(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The selected page is moved down and up."""
    page_1, page_2 = _create_two_pages(wiki)
    application.selectedPage = page_1

    _run_action(action_controller, MovePageDownAction.stringId)
    assert page_1.order > page_2.order

    _run_action(action_controller, MovePageUpAction.stringId)
    assert page_1.order < page_2.order


def test_move_03(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The page is not moved down below the last sibling."""
    page_1, page_2 = _create_two_pages(wiki)
    application.selectedPage = page_1

    _run_action(action_controller, MovePageDownAction.stringId)
    _run_action(action_controller, MovePageDownAction.stringId)
    _run_action(action_controller, MovePageDownAction.stringId)
    assert page_1.order > page_2.order

    _run_action(action_controller, MovePageUpAction.stringId)
    assert page_1.order < page_2.order


def test_move_04(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The page is not moved up above the first sibling."""
    page_1, page_2 = _create_two_pages(wiki)
    application.selectedPage = page_1

    _run_action(action_controller, MovePageDownAction.stringId)
    assert page_1.order > page_2.order

    _run_action(action_controller, MovePageUpAction.stringId)
    _run_action(action_controller, MovePageUpAction.stringId)
    _run_action(action_controller, MovePageUpAction.stringId)
    assert page_1.order < page_2.order

    _run_action(action_controller, MovePageDownAction.stringId)
    assert page_1.order > page_2.order


def test_move_readonly_01(
    application: Application,
    action_controller: ActionController,
    main_window: MainWindow,
    wiki: WikiDocument,
) -> None:
    """The errors are shown when a readonly page is moved."""
    page_1, _page_2 = _create_two_pages(wiki)
    application.selectedPage = page_1
    page_1.readonly = True

    main_window.toaster.counter.clear()
    _run_action(action_controller, MovePageDownAction.stringId)
    assert main_window.toaster.counter.showErrorCount == 1

    main_window.toaster.counter.clear()
    _run_action(action_controller, MovePageUpAction.stringId)
    assert main_window.toaster.counter.showErrorCount == 1
