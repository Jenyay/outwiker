"""Tests for the actions moving the selection over the page tree."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.app.actions.moving import (
    GoToFirstChildAction,
    GoToNextSiblingAction,
    GoToParentAction,
    GoToPrevSiblingAction,
)
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki_with_pages(tmp_path: Path) -> WikiDocument:
    """Wiki with the tree of pages used in the tests."""
    wikiroot = createNotesTree(tmp_path / "wiki")

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot, "Страница 3", [])

    factory.create(wikiroot["Страница 1"], "Страница 1 - 1", [])
    factory.create(wikiroot["Страница 1"], "Страница 1 - 2", [])
    factory.create(wikiroot["Страница 1"], "Страница 1 - 3", [])
    factory.create(wikiroot["Страница 1"], "Страница 1 - 4", [])

    factory.create(wikiroot["Страница 1/Страница 1 - 4"], "Страница 1 - 4 - 1", [])

    factory.create(wikiroot["Страница 2"], "Страница 2 - 1", [])
    factory.create(wikiroot["Страница 2"], "Страница 2 - 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 2 - 3", [])
    factory.create(wikiroot["Страница 2"], "Страница 2 - 4", [])

    return wikiroot


@pytest.fixture
def opened_wiki(
    application: Application, wiki_with_pages: WikiDocument
) -> Iterator[WikiDocument]:
    """
    Wiki with the pages opened in the application.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    application.wikiroot = wiki_with_pages
    application.selectedPage = None

    yield wiki_with_pages

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def opened_empty_wiki(
    application: Application, tmp_path: Path
) -> Iterator[WikiDocument]:
    """Empty wiki opened in the application. It is closed on teardown."""
    wikiroot = createNotesTree(tmp_path / "empty_wiki")
    application.wikiroot = wikiroot
    application.selectedPage = None

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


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


def test_go_to_parent_01(
    application: Application, action_controller: ActionController
) -> None:
    application.wikiroot = None
    action_controller.getAction(GoToParentAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_parent_02(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = None
    action_controller.getAction(GoToParentAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_parent_03(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = opened_wiki["Страница 1"]
    action_controller.getAction(GoToParentAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_parent_04(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = opened_wiki["Страница 1/Страница 1 - 1"]
    action_controller.getAction(GoToParentAction.stringId).run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]


def test_go_to_parent_05(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = opened_wiki["Страница 1/Страница 1 - 4"]
    action_controller.getAction(GoToParentAction.stringId).run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]


def test_go_to_parent_06(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToParentAction.stringId)
    application.selectedPage = opened_wiki[
        "Страница 1/Страница 1 - 4/Страница 1 - 4 - 1"
    ]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 4"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]

    action.run(None)
    assert application.selectedPage is None

    action.run(None)
    assert application.selectedPage is None


def test_go_to_first_child_01(
    application: Application, action_controller: ActionController
) -> None:
    application.wikiroot = None
    action_controller.getAction(GoToFirstChildAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_first_child_02(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = None

    action_controller.getAction(GoToFirstChildAction.stringId).run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]


def test_go_to_first_child_03(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToFirstChildAction.stringId)
    application.selectedPage = None

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 1"]


def test_go_to_first_child_04(
    application: Application,
    action_controller: ActionController,
    opened_empty_wiki: WikiDocument,
) -> None:
    application.selectedPage = None

    action_controller.getAction(GoToFirstChildAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_first_child_05(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToFirstChildAction.stringId)
    application.selectedPage = opened_wiki["Страница 1/Страница 1 - 4"]

    action.run(None)
    assert (
        application.selectedPage
        == opened_wiki["Страница 1/Страница 1 - 4/Страница 1 - 4 - 1"]
    )

    action.run(None)
    assert (
        application.selectedPage
        == opened_wiki["Страница 1/Страница 1 - 4/Страница 1 - 4 - 1"]
    )


def test_go_to_next_sibling_01(
    application: Application, action_controller: ActionController
) -> None:
    application.wikiroot = None
    action_controller.getAction(GoToNextSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_next_sibling_02(
    application: Application,
    action_controller: ActionController,
    opened_empty_wiki: WikiDocument,
) -> None:
    action_controller.getAction(GoToNextSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_next_sibling_03(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action_controller.getAction(GoToNextSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_next_sibling_04(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToNextSiblingAction.stringId)
    application.selectedPage = opened_wiki["Страница 1"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 2"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 3"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 3"]


def test_go_to_next_sibling_05(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToNextSiblingAction.stringId)
    application.selectedPage = opened_wiki["Страница 1/Страница 1 - 1"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 2"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 3"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 4"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 4"]


def test_go_to_next_sibling_06(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    page = opened_wiki["Страница 1/Страница 1 - 4/Страница 1 - 4 - 1"]
    application.selectedPage = page

    action_controller.getAction(GoToNextSiblingAction.stringId).run(None)
    assert application.selectedPage == page


def test_go_to_prev_sibling_01(
    application: Application, action_controller: ActionController
) -> None:
    application.wikiroot = None
    action_controller.getAction(GoToPrevSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_prev_sibling_02(
    application: Application,
    action_controller: ActionController,
    opened_empty_wiki: WikiDocument,
) -> None:
    action_controller.getAction(GoToPrevSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_prev_sibling_03(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    application.selectedPage = None

    action_controller.getAction(GoToPrevSiblingAction.stringId).run(None)
    assert application.selectedPage is None


def test_go_to_prev_sibling_04(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToPrevSiblingAction.stringId)
    application.selectedPage = opened_wiki["Страница 3"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 2"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1"]


def test_go_to_prev_sibling_05(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    action = action_controller.getAction(GoToPrevSiblingAction.stringId)
    application.selectedPage = opened_wiki["Страница 1/Страница 1 - 4"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 3"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 2"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 1"]

    action.run(None)
    assert application.selectedPage == opened_wiki["Страница 1/Страница 1 - 1"]


def test_go_to_prev_sibling_06(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    page = opened_wiki["Страница 1/Страница 1 - 4/Страница 1 - 4 - 1"]
    application.selectedPage = page

    action_controller.getAction(GoToPrevSiblingAction.stringId).run(None)
    assert application.selectedPage == page
