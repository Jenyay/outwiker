"""Tests for the actions sorting the pages of the tree."""

from collections.abc import Iterator
from datetime import datetime

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.actions.sortchild import (
    SortChildAlphabeticalAction,
    SortChildByCreationDateAscAction,
    SortChildByCreationDateDescAction,
    SortChildByModifiedDateAscAction,
    SortChildByModifiedDateDescAction,
)
from outwiker.app.actions.sortsiblings import (
    SortSiblingsAlphabeticalAction,
    SortSiblingsByCreationDateAscAction,
    SortSiblingsByCreationDateDescAction,
    SortSiblingsByModifiedDateAscAction,
    SortSiblingsByModifiedDateDescAction,
)
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.pages.text.textpage import TextPageFactory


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
def opened_wiki(
    application: Application, wikiroot: WikiDocument
) -> Iterator[WikiDocument]:
    """
    Wiki opened in the application without the selected page.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    application.wikiroot = wikiroot
    application.selectedPage = None

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def _titles(parent: WikiPage | WikiDocument) -> list[str]:
    """Titles of the child pages in the order they are stored in the tree."""
    return [page.title for page in parent.children]


def _create_shuffled_pages(parent: WikiPage | WikiDocument) -> None:
    """Create six child pages and shuffle them to the mixed order."""
    factory = TextPageFactory()
    for index in range(1, 7):
        factory.create(parent, f"Страница {index}", [])

    new_orders = {1: 0, 5: 1, 2: 2, 6: 3, 4: 4, 3: 5}
    for number, order in new_orders.items():
        parent[f"Страница {number}"].order = order


def _create_dated_pages(wikiroot: WikiDocument, date_property: str) -> WikiDocument:
    """Create three pages with different values of the date property."""
    factory = TextPageFactory()
    dates = [datetime(2026, 7, 15), datetime(2026, 7, 13), datetime(2026, 7, 14)]

    for index, date in enumerate(dates, start=1):
        page = factory.create(wikiroot, f"Страница {index}", [])
        setattr(page, date_property, date)

    return wikiroot


@pytest.fixture
def root_pages(opened_wiki: WikiDocument) -> WikiDocument:
    """Wiki with six root pages in the mixed order."""
    _create_shuffled_pages(opened_wiki)
    return opened_wiki


@pytest.fixture
def parent(opened_wiki: WikiDocument) -> WikiPage:
    """Page with six child pages in the mixed order."""
    parent_page = TextPageFactory().create(opened_wiki, "Родитель", [])
    _create_shuffled_pages(parent_page)
    return parent_page


@pytest.fixture
def dated_by_creation(opened_wiki: WikiDocument) -> WikiDocument:
    """Wiki with three root pages of different creation dates."""
    return _create_dated_pages(opened_wiki, "creationdatetime")


@pytest.fixture
def dated_by_modified(opened_wiki: WikiDocument) -> WikiDocument:
    """Wiki with three root pages of different modification dates."""
    return _create_dated_pages(opened_wiki, "datetime")


def test_alphabetical_children_root(
    action_controller: ActionController, root_pages: WikiDocument
) -> None:
    """The root pages are sorted alphabetically as the child pages."""
    assert _titles(root_pages) == [
        "Страница 1",
        "Страница 5",
        "Страница 2",
        "Страница 6",
        "Страница 4",
        "Страница 3",
    ]

    action_controller.getAction(SortChildAlphabeticalAction.stringId).run(None)

    assert _titles(root_pages) == [
        "Страница 1",
        "Страница 2",
        "Страница 3",
        "Страница 4",
        "Страница 5",
        "Страница 6",
    ]


def test_alphabetical_children_root_empty(
    action_controller: ActionController, opened_wiki: WikiDocument
) -> None:
    """Sorting the child pages of an empty wiki does not fail."""
    action_controller.getAction(SortChildAlphabeticalAction.stringId).run(None)

    assert opened_wiki.children == []


def test_alphabetical_children_sort(
    application: Application,
    action_controller: ActionController,
    parent: WikiPage,
) -> None:
    """The child pages of the selected page are sorted alphabetically."""
    application.selectedPage = parent

    assert _titles(parent) == [
        "Страница 1",
        "Страница 5",
        "Страница 2",
        "Страница 6",
        "Страница 4",
        "Страница 3",
    ]

    action_controller.getAction(SortChildAlphabeticalAction.stringId).run(None)

    assert _titles(parent) == [
        "Страница 1",
        "Страница 2",
        "Страница 3",
        "Страница 4",
        "Страница 5",
        "Страница 6",
    ]


def test_alphabetical_children_empty(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    """Sorting the child pages of a page without children does not fail."""
    parent = TextPageFactory().create(opened_wiki, "Родитель", [])
    application.selectedPage = parent

    action_controller.getAction(SortChildAlphabeticalAction.stringId).run(None)

    assert parent.children == []


def test_alphabetical_siblings_root(
    action_controller: ActionController, root_pages: WikiDocument
) -> None:
    """The sibling pages are not sorted when no page is selected."""
    action_controller.getAction(SortSiblingsAlphabeticalAction.stringId).run(None)

    assert _titles(root_pages) == [
        "Страница 1",
        "Страница 5",
        "Страница 2",
        "Страница 6",
        "Страница 4",
        "Страница 3",
    ]


def test_alphabetical_siblings_children(
    application: Application,
    action_controller: ActionController,
    parent: WikiPage,
) -> None:
    """The siblings of the selected page are sorted alphabetically."""
    application.selectedPage = parent["Страница 2"]

    action_controller.getAction(SortSiblingsAlphabeticalAction.stringId).run(None)

    assert _titles(parent) == [
        "Страница 1",
        "Страница 2",
        "Страница 3",
        "Страница 4",
        "Страница 5",
        "Страница 6",
    ]


def test_alphabetical_siblings_empty_01(
    application: Application,
    action_controller: ActionController,
    opened_wiki: WikiDocument,
) -> None:
    """Sorting the siblings of a page without siblings does not fail."""
    parent = TextPageFactory().create(opened_wiki, "Родитель", [])
    application.selectedPage = parent

    action_controller.getAction(SortSiblingsAlphabeticalAction.stringId).run(None)

    assert opened_wiki.children == [parent]


def test_alphabetical_siblings_empty_02(
    action_controller: ActionController, opened_wiki: WikiDocument
) -> None:
    """Sorting the siblings in an empty wiki does not fail."""
    action_controller.getAction(SortSiblingsAlphabeticalAction.stringId).run(None)

    assert opened_wiki.children == []


def test_creation_date_asc_children(
    action_controller: ActionController, dated_by_creation: WikiDocument
) -> None:
    """The child pages are sorted by the creation date in the ascending order."""
    action_controller.getAction(SortChildByCreationDateAscAction.stringId).run(None)

    assert _titles(dated_by_creation) == [
        "Страница 2",
        "Страница 3",
        "Страница 1",
    ]


def test_creation_date_desc_children(
    action_controller: ActionController, dated_by_creation: WikiDocument
) -> None:
    """The child pages are sorted by the creation date in the descending order."""
    action_controller.getAction(SortChildByCreationDateDescAction.stringId).run(None)

    assert _titles(dated_by_creation) == [
        "Страница 1",
        "Страница 3",
        "Страница 2",
    ]


def test_modified_date_asc_children(
    action_controller: ActionController, dated_by_modified: WikiDocument
) -> None:
    """The child pages are sorted by the modification date ascending."""
    action_controller.getAction(SortChildByModifiedDateAscAction.stringId).run(None)

    assert _titles(dated_by_modified) == [
        "Страница 2",
        "Страница 3",
        "Страница 1",
    ]


def test_modified_date_desc_children(
    action_controller: ActionController, dated_by_modified: WikiDocument
) -> None:
    """The child pages are sorted by the modification date descending."""
    action_controller.getAction(SortChildByModifiedDateDescAction.stringId).run(None)

    assert _titles(dated_by_modified) == [
        "Страница 1",
        "Страница 3",
        "Страница 2",
    ]


def test_creation_date_asc_siblings(
    application: Application,
    action_controller: ActionController,
    dated_by_creation: WikiDocument,
) -> None:
    """The siblings are sorted by the creation date in the ascending order."""
    application.selectedPage = dated_by_creation["Страница 1"]

    action_controller.getAction(SortSiblingsByCreationDateAscAction.stringId).run(None)

    assert _titles(dated_by_creation) == [
        "Страница 2",
        "Страница 3",
        "Страница 1",
    ]


def test_creation_date_desc_siblings(
    application: Application,
    action_controller: ActionController,
    dated_by_creation: WikiDocument,
) -> None:
    """The siblings are sorted by the creation date in the descending order."""
    application.selectedPage = dated_by_creation["Страница 1"]

    action_controller.getAction(SortSiblingsByCreationDateDescAction.stringId).run(None)

    assert _titles(dated_by_creation) == [
        "Страница 1",
        "Страница 3",
        "Страница 2",
    ]


def test_modified_date_asc_siblings(
    application: Application,
    action_controller: ActionController,
    dated_by_modified: WikiDocument,
) -> None:
    """The siblings are sorted by the modification date in the ascending order."""
    application.selectedPage = dated_by_modified["Страница 1"]

    action_controller.getAction(SortSiblingsByModifiedDateAscAction.stringId).run(None)

    assert _titles(dated_by_modified) == [
        "Страница 2",
        "Страница 3",
        "Страница 1",
    ]


def test_modified_date_desc_siblings(
    application: Application,
    action_controller: ActionController,
    dated_by_modified: WikiDocument,
) -> None:
    """The siblings are sorted by the modification date in the descending order."""
    application.selectedPage = dated_by_modified["Страница 1"]

    action_controller.getAction(SortSiblingsByModifiedDateDescAction.stringId).run(None)

    assert _titles(dated_by_modified) == [
        "Страница 1",
        "Страница 3",
        "Страница 2",
    ]
