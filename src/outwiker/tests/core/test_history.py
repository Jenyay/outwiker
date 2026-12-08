"""Tests for the History class."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.core.application import Application
from outwiker.core.history import History, HistoryEmptyException
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki(tmp_path: Path) -> Iterator[WikiDocument]:
    """
    A fresh application and a wiki with a tree of nested text pages.

    The application is created per test to keep the tests isolated.
    """
    application = Application()
    application.wikiroot = None

    # Here the wiki will be created
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    yield wikiroot

    application.wikiroot = None


def test_empty() -> None:
    history = History()

    assert history.backLength == 0
    assert history.forwardLength == 0

    with pytest.raises(HistoryEmptyException):
        history.back()
    with pytest.raises(HistoryEmptyException):
        history.forward()

    assert history.currentPage is None


def test_goto_01(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])

    assert history.backLength == 0
    assert history.forwardLength == 0
    assert history.currentPage == wiki["Страница 1"]

    history.goto(wiki["Страница 2"])

    assert history.backLength == 1
    assert history.forwardLength == 0
    assert history.currentPage == wiki["Страница 2"]

    history.goto(wiki["Страница 2"])

    assert history.backLength == 1
    assert history.forwardLength == 0
    assert history.currentPage == wiki["Страница 2"]


def test_goto_02(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])

    assert history.backLength == 0
    assert history.forwardLength == 0

    # If we try to add the same page that was already there, do nothing
    history.goto(wiki["Страница 1"])
    assert history.backLength == 0
    assert history.forwardLength == 0


def test_back_forward_01(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])

    oldpage = history.back()

    assert history.backLength == 0
    assert history.forwardLength == 1
    assert oldpage == wiki["Страница 1"]
    assert history.currentPage == wiki["Страница 1"]

    oldpage = history.forward()

    assert history.backLength == 1
    assert history.forwardLength == 0
    assert oldpage == wiki["Страница 2"]
    assert history.currentPage == wiki["Страница 2"]


def test_back_forward_02(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    assert history.backLength == 3
    assert history.forwardLength == 0

    page = history.back()

    assert history.backLength == 2
    assert history.forwardLength == 1
    assert page == wiki["Страница 2/Страница 3"]
    assert history.currentPage == wiki["Страница 2/Страница 3"]

    page = history.back()

    assert history.backLength == 1
    assert history.forwardLength == 2
    assert page == wiki["Страница 2"]
    assert history.currentPage == wiki["Страница 2"]

    page = history.back()

    assert history.backLength == 0
    assert history.forwardLength == 3
    assert page == wiki["Страница 1"]
    assert history.currentPage == wiki["Страница 1"]

    page = history.forward()

    assert history.backLength == 1
    assert history.forwardLength == 2
    assert page == wiki["Страница 2"]
    assert history.currentPage == wiki["Страница 2"]

    page = history.forward()

    assert history.backLength == 2
    assert history.forwardLength == 1
    assert page == wiki["Страница 2/Страница 3"]
    assert history.currentPage == wiki["Страница 2/Страница 3"]

    page = history.forward()

    assert history.backLength == 3
    assert history.forwardLength == 0
    assert page == wiki["Страница 2/Страница 3/Страница 4"]
    assert history.currentPage == wiki["Страница 2/Страница 3/Страница 4"]


def test_back_forward_03(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    history.back()
    page = history.back()

    assert history.backLength == 1
    assert history.forwardLength == 2
    assert page == wiki["Страница 2"]

    history.goto(wiki["Страница 1/Страница 5"])

    assert history.backLength == 2
    assert history.forwardLength == 0

    page = history.back()
    assert page == wiki["Страница 2"]


def test_back_forward_04(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(None)
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])
    history.goto(wiki["Страница 2/Страница 3"])

    page = history.back()
    assert page == wiki["Страница 2/Страница 3/Страница 4"]

    page = history.back()
    assert page is None

    page = history.back()
    assert page == wiki["Страница 2"]

    page = history.back()
    assert page == wiki["Страница 1"]


def test_rename_01(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3"].title = "Новый заголовок"

    page = history.back()
    assert page == wiki["Страница 2/Новый заголовок"]


def test_rename_02(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3/Страница 4"].title = "Новый заголовок"

    history.goto(None)
    page = history.back()

    assert page == wiki["Страница 2/Страница 3/Новый заголовок"]


def test_remove_01(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3"].remove()
    page = history.back()

    assert page is None


def test_remove_02(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    history.back()
    wiki["Страница 2/Страница 3/Страница 4"].remove()

    page = history.forward()

    assert page is None


def test_remove_03(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3/Страница 4"].remove()

    history.back()
    page = history.forward()

    assert page is None


def test_move_01(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3"].moveTo(wiki["Страница 1"])

    page = history.back()
    assert page == wiki["Страница 1/Страница 3"]


def test_move_02(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2"].moveTo(wiki["Страница 1"])

    page = history.back()
    assert page == wiki["Страница 1/Страница 2/Страница 3"]


def test_move_03(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    history.back()

    wiki["Страница 2/Страница 3/Страница 4"].moveTo(wiki["Страница 1"])

    page = history.forward()
    assert page == wiki["Страница 1/Страница 4"]


def test_move_04(wiki: WikiDocument) -> None:
    history = History()
    history.goto(wiki["Страница 1"])
    history.goto(wiki["Страница 2"])
    history.goto(wiki["Страница 2/Страница 3"])
    history.goto(wiki["Страница 2/Страница 3/Страница 4"])

    wiki["Страница 2/Страница 3/Страница 4"].moveTo(wiki["Страница 1"])

    history.back()
    page = history.forward()
    assert page == wiki["Страница 1/Страница 4"]
