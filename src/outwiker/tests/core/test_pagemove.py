"""Tests for moving the wiki pages in the tree."""

import os.path
from collections.abc import Callable, Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.exceptions import DuplicateTitle, TreeException
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the tree of pages used in the move tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot, "страница 4", [])
    factory.create(wikiroot, "страница 444", [])
    return wikiroot


@pytest.fixture
def opened_wiki(application: Application, wiki: WikiDocument) -> Iterator[WikiDocument]:
    """
    Wiki opened in the application.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    application.wikiroot = wiki

    yield wiki

    application.wikiroot = None


@pytest.fixture
def tree_update_events() -> Iterator[Callable[[Any], SimpleNamespace]]:
    """
    Factory of the recorders of the onTreeUpdate events.

    All the subscribed handlers are unsubscribed on teardown.
    """
    subscribed: list[tuple[Any, Any]] = []

    def _make(events: Any) -> SimpleNamespace:
        recorder = SimpleNamespace(count=0, sender=None)

        def _on_tree_update(sender: Any) -> None:
            recorder.count += 1
            recorder.sender = sender

        events += _on_tree_update
        subscribed.append((events, _on_tree_update))
        return recorder

    yield _make

    for events, handler in subscribed:
        events -= handler


def _assert_moved_to_root(wiki: WikiDocument) -> None:
    """Check that the page Страница 5 is moved to the root of the wiki."""
    assert len(wiki["Страница 1"]) == 0
    assert len(wiki) == 5
    assert wiki["Страница 5"].title == "Страница 5"
    assert wiki["Страница 5"].parent == wiki
    assert wiki["Страница 5"].parent == wiki
    assert wiki["Страница 5"].subpath == "Страница 5"


def test_1(
    opened_wiki: WikiDocument,
    application: Application,
    tree_update_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = tree_update_events(application.onTreeUpdate)

    opened_wiki["Страница 1/Страница 5"].moveTo(opened_wiki)

    assert recorder.count == 1

    _assert_moved_to_root(opened_wiki)


def test_no_event(
    wiki: WikiDocument,
    application: Application,
    tree_update_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = tree_update_events(application.onTreeUpdate)

    wiki["Страница 1/Страница 5"].moveTo(wiki)

    assert recorder.count == 0

    _assert_moved_to_root(wiki)


def test_2(wiki: WikiDocument) -> None:
    wiki["Страница 1"].moveTo(wiki["Страница 2/Страница 3"])

    assert wiki["Страница 1"] is None
    assert os.path.exists(
        os.path.join(wiki["Страница 2/Страница 3"].path, "Страница 1")
    )

    assert len(wiki["Страница 2/Страница 3"]) == 2
    assert len(wiki) == 3
    assert wiki["Страница 2/Страница 3/Страница 1"].title == "Страница 1"
    assert (
        wiki["Страница 2/Страница 3/Страница 1/Страница 5"].title == "Страница 5"
    )
    assert (
        wiki["Страница 2/Страница 3/Страница 1"].subpath
        == "Страница 2/Страница 3/Страница 1"
    )

    assert (
        wiki["Страница 2/Страница 3/Страница 1/Страница 5"].subpath
        == "Страница 2/Страница 3/Страница 1/Страница 5"
    )


def test_3(wiki: WikiDocument) -> None:
    with pytest.raises(DuplicateTitle):
        wiki["Страница 2/Страница 3/Страница 4"].moveTo(wiki)


def test_4(wiki: WikiDocument) -> None:
    wiki["страница 4"].moveTo(wiki["страница 444"])

    assert wiki["страница 4"] is None
    assert os.path.exists(os.path.join(wiki["страница 444"].path, "страница 4"))
    assert len(wiki["страница 444"]) == 1
    assert wiki["страница 444/страница 4"].title == "страница 4"


def test_move_to_self(wiki: WikiDocument) -> None:
    with pytest.raises(TreeException):
        wiki["Страница 1"].moveTo(wiki["Страница 1"])

    assert wiki["Страница 1"] is not None
    assert len(wiki) == 4


def test_move_to_child_1(wiki: WikiDocument) -> None:
    with pytest.raises(TreeException):
        wiki["Страница 2"].moveTo(wiki["Страница 2/Страница 3"])

    assert wiki["Страница 2"] is not None
    assert len(wiki) == 4


def test_move_to_child_2(wiki: WikiDocument) -> None:
    with pytest.raises(TreeException):
        wiki["Страница 2"].moveTo(wiki["Страница 2/Страница 3/Страница 4"])

    assert wiki["Страница 2"] is not None
    assert len(wiki) == 4


def test_move_invalid(wiki: WikiDocument, samplefiles_path: Path) -> None:
    """What if somebody locks the folder with the page?"""
    page = wiki["Страница 1"]
    attachname = "add.png"

    attach = Attachment(page)
    attach.attach([str(samplefiles_path / attachname)])

    # Open a file for writing in the attachments folder
    # to make it impossible to move the folder
    with open(attach.getFullPath("lock.tmp", True), "w"):
        try:
            page.moveTo(wiki["Страница 2/Страница 3"])
        except TreeException:
            # If the page could not be moved
            assert wiki["Страница 2/Страница 3/Страница 1"] is None
            assert wiki["Страница 1"] is not None
            assert len(wiki["Страница 2/Страница 3"]) == 1

            assert os.path.exists(page.path)
            assert not os.path.exists(
                os.path.join(wiki["Страница 2/Страница 3"].path, "Страница 1")
            )

            assert os.path.exists(attach.getFullPath(attachname))
        else:
            # If the page was moved, check that it really moved
            assert wiki["Страница 1"] is None
            assert os.path.exists(
                os.path.join(wiki["Страница 2/Страница 3"].path, "Страница 1")
            )

            assert len(wiki["Страница 2/Страница 3"]) == 2
            assert len(wiki) == 3
            assert wiki["Страница 2/Страница 3/Страница 1"].title == "Страница 1"
            assert (
                wiki["Страница 2/Страница 3/Страница 1/Страница 5"].title
                == "Страница 5"
            )
            assert (
                wiki["Страница 2/Страница 3/Страница 1"].subpath
                == "Страница 2/Страница 3/Страница 1"
            )
            assert (
                wiki["Страница 2/Страница 3/Страница 1/Страница 5"].subpath
                == "Страница 2/Страница 3/Страница 1/Страница 5"
            )
