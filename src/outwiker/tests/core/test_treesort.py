"""Tests for sorting of the notes tree children."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.core.application import Application
from outwiker.pages.text.textpage import TextPageFactory


def _sort_by_title(page) -> str:
    """Sort key comparing pages by the lowercased display title."""
    return page.display_title.lower()


class _TreeUpdateRecorder:
    """Counts the onEndTreeUpdate events and keeps the last sender."""

    def __init__(self) -> None:
        self.count = 0
        self.sender = None

    def on_end_tree_update(self, sender) -> None:
        self.count += 1
        self.sender = sender


@pytest.fixture
def wikiroot(tmp_path) -> Iterator[WikiDocument]:
    """A wiki of eight text pages with the explicit order values."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 8", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot, "Страница 5", [])
    factory.create(wikiroot, "Страница 4", [])
    factory.create(wikiroot, "Страница 6", [])
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 3", [])
    factory.create(wikiroot, "Страница 7", [])

    wikiroot["Страница 8"].order = 0
    wikiroot["Страница 2"].order = 1
    wikiroot["Страница 5"].order = 2
    wikiroot["Страница 4"].order = 3
    wikiroot["Страница 6"].order = 4
    wikiroot["Страница 1"].order = 5
    wikiroot["Страница 3"].order = 6
    wikiroot["Страница 7"].order = 7

    yield wikiroot


@pytest.fixture
def recorder(application: Application) -> Iterator[_TreeUpdateRecorder]:
    """Recorder of the tree update events of the application."""
    recorder = _TreeUpdateRecorder()
    application.onEndTreeUpdate += recorder.on_end_tree_update

    yield recorder

    application.onEndTreeUpdate -= recorder.on_end_tree_update
    application.wikiroot = None


def test_sort_alphabetical_1(wikiroot: WikiDocument) -> None:
    """Sorting of the records by the title."""
    wikiroot.sortChildren(_sort_by_title)

    children = wikiroot.children

    assert children[0] == wikiroot["Страница 1"]
    assert children[1] == wikiroot["Страница 2"]
    assert children[2] == wikiroot["Страница 3"]
    assert children[3] == wikiroot["Страница 4"]
    assert children[4] == wikiroot["Страница 5"]
    assert children[5] == wikiroot["Страница 6"]
    assert children[6] == wikiroot["Страница 7"]
    assert children[7] == wikiroot["Страница 8"]


def test_sort_alphabetical_2(wikiroot: WikiDocument) -> None:
    """Sorting of the records by the title renumbers the order values."""
    wikiroot.sortChildren(_sort_by_title)

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 2"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 4"].order == 3
    assert wikiroot["Страница 5"].order == 4
    assert wikiroot["Страница 6"].order == 5
    assert wikiroot["Страница 7"].order == 6
    assert wikiroot["Страница 8"].order == 7


def test_sort_alphabetical_event(
    wikiroot: WikiDocument, application: Application, recorder: _TreeUpdateRecorder
) -> None:
    application.wikiroot = wikiroot

    wikiroot.sortChildren(_sort_by_title)

    assert recorder.count == 1
    assert recorder.sender == wikiroot


def test_sort_alphabetical_no_event(
    wikiroot: WikiDocument, application: Application, recorder: _TreeUpdateRecorder
) -> None:
    """
    The application.wikiroot property is not set, so the event
    must not fire.
    """
    wikiroot.sortChildren(_sort_by_title)

    assert recorder.count == 0
    assert recorder.sender is None


def _create_nested_pages(wikiroot: WikiDocument) -> None:
    """Creates eight nested pages under the first page with the order values."""
    factory = TextPageFactory()
    factory.create(wikiroot["Страница 1"], "Вложенная страница 8", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 2", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 5", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 4", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 6", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 1", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 3", [])
    factory.create(wikiroot["Страница 1"], "Вложенная страница 7", [])

    wikiroot["Страница 1/Вложенная страница 8"].order = 0
    wikiroot["Страница 1/Вложенная страница 2"].order = 1
    wikiroot["Страница 1/Вложенная страница 5"].order = 2
    wikiroot["Страница 1/Вложенная страница 4"].order = 3
    wikiroot["Страница 1/Вложенная страница 6"].order = 4
    wikiroot["Страница 1/Вложенная страница 1"].order = 5
    wikiroot["Страница 1/Вложенная страница 3"].order = 6
    wikiroot["Страница 1/Вложенная страница 7"].order = 7


def test_sort_children_event(
    wikiroot: WikiDocument, application: Application, recorder: _TreeUpdateRecorder
) -> None:
    """Sorting of the notes placed at a deeper level of nesting."""
    _create_nested_pages(wikiroot)

    application.wikiroot = wikiroot

    wikiroot["Страница 1"].sortChildren(_sort_by_title)

    assert recorder.count == 1
    assert recorder.sender == wikiroot


def test_sort_children_no_event(
    wikiroot: WikiDocument, application: Application, recorder: _TreeUpdateRecorder
) -> None:
    """Sorting of the notes placed at a deeper level of nesting."""
    _create_nested_pages(wikiroot)

    wikiroot["Страница 1"].sortChildren(_sort_by_title)

    assert recorder.count == 0
    assert recorder.sender is None
