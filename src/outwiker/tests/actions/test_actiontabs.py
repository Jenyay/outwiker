"""Tests for the actions managing the page tabs."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.actions.tabs import (
    AddTabAction,
    CloseTabAction,
    NextTabAction,
    PreviousTabAction,
)
from outwiker.app.gui.tabscontroller import TabsController
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with the tree of pages opened in the application without the selected
    page. The application state is reset on teardown.
    """
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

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


def test_clone_empty_2(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Adding a tab to an empty wiki creates an empty tab."""
    assert tabs_controller.getTabsCount() == 1

    action_controller.getAction(AddTabAction.stringId).run(None)

    assert tabs_controller.getTabsCount() == 2
    assert tabs_controller.getPage(0) is None
    assert tabs_controller.getPage(1) is None


def test_clone_tab_1(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Adding a tab clones the selected page into the new tab."""
    application.selectedPage = wiki["Страница 1"]

    action_controller.getAction(AddTabAction.stringId).run(None)
    assert tabs_controller.getTabsCount() == 2
    assert tabs_controller.getSelection() == 1
    assert tabs_controller.getPage(1) == wiki["Страница 1"]
    assert tabs_controller.getTabTitle(1) == "Страница 1"

    action_controller.getAction(AddTabAction.stringId).run(None)
    assert tabs_controller.getTabsCount() == 3
    assert tabs_controller.getSelection() == 2


def test_clone_tab_2(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Each added tab keeps the page that was selected on adding."""
    application.selectedPage = wiki["Страница 1"]

    action_controller.getAction(AddTabAction.stringId).run(None)
    application.selectedPage = wiki["Страница 2"]

    action_controller.getAction(AddTabAction.stringId).run(None)

    application.selectedPage = wiki["Страница 2/Страница 3/Страница 4"]

    assert tabs_controller.getPage(0) == wiki["Страница 1"]
    assert tabs_controller.getTabTitle(0) == "Страница 1"

    assert tabs_controller.getPage(1) == wiki["Страница 2"]
    assert tabs_controller.getTabTitle(1) == "Страница 2"

    assert tabs_controller.getPage(2) == wiki["Страница 2/Страница 3/Страница 4"]
    assert tabs_controller.getTabTitle(2) == "Страница 4"


def test_close_last_tab(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Test an attempt to close the only tab."""
    assert tabs_controller.getTabsCount() == 1

    action_controller.getAction(CloseTabAction.stringId).run(None)
    assert tabs_controller.getTabsCount() == 0


def test_close_tab(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Closing the current tab makes the previous tab current."""
    application.selectedPage = wiki["Страница 1"]
    tabs_controller.openInTab(wiki["Страница 2"], True)
    tabs_controller.openInTab(wiki["Страница 2/Страница 3"], True)

    assert tabs_controller.getTabsCount() == 3

    action_controller.getAction(CloseTabAction.stringId).run(None)

    assert tabs_controller.getTabsCount() == 2
    assert tabs_controller.getPage(0) == wiki["Страница 1"]
    assert tabs_controller.getPage(1) == wiki["Страница 2"]
    assert application.selectedPage == wiki["Страница 2"]

    action_controller.getAction(CloseTabAction.stringId).run(None)
    assert tabs_controller.getTabsCount() == 1
    assert tabs_controller.getPage(0) == wiki["Страница 1"]
    assert application.selectedPage == wiki["Страница 1"]

    action_controller.getAction(CloseTabAction.stringId).run(None)
    assert tabs_controller.getTabsCount() == 0


def test_next_tab_1(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Switching to the next tab in the circle order."""
    application.selectedPage = wiki["Страница 1"]
    tabs_controller.openInTab(wiki["Страница 2/Страница 3"], False)
    tabs_controller.openInTab(wiki["Страница 2"], False)

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0

    action_controller.getAction(NextTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 2"]
    assert tabs_controller.getSelection() == 1

    action_controller.getAction(NextTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 2/Страница 3"]
    assert tabs_controller.getSelection() == 2

    action_controller.getAction(NextTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0


def test_next_tab_2(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Switching to the next tab does nothing with a single tab."""
    application.selectedPage = wiki["Страница 1"]

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0

    action_controller.getAction(NextTabAction.stringId).run(None)

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0


def test_prev_tab_1(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Switching to the previous tab in the circle order."""
    application.selectedPage = wiki["Страница 1"]
    tabs_controller.openInTab(wiki["Страница 2/Страница 3"], False)
    tabs_controller.openInTab(wiki["Страница 2"], False)

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0

    action_controller.getAction(PreviousTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 2/Страница 3"]
    assert tabs_controller.getSelection() == 2

    action_controller.getAction(PreviousTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 2"]
    assert tabs_controller.getSelection() == 1

    action_controller.getAction(PreviousTabAction.stringId).run(None)
    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0


def test_prev_tab_2(
    application: Application,
    action_controller: ActionController,
    tabs_controller: TabsController,
    wiki: WikiDocument,
) -> None:
    """Switching to the previous tab does nothing with a single tab."""
    application.selectedPage = wiki["Страница 1"]

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0

    action_controller.getAction(PreviousTabAction.stringId).run(None)

    assert application.selectedPage == wiki["Страница 1"]
    assert tabs_controller.getSelection() == 0


def test_invalid_wiki(
    application: Application, tabs_controller: TabsController, wiki: WikiDocument
) -> None:
    """Opening a page in a tab without an open wiki fails."""
    application.wikiroot = None

    with pytest.raises(AssertionError):
        tabs_controller.openInTab(wiki["Страница 2/Страница 3"], False)
