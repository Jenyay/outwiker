"""Tests for renaming the wiki pages."""

import os.path
from collections.abc import Callable, Iterator
from datetime import datetime
from types import SimpleNamespace
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage, loadNotesTree
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.exceptions import DuplicateTitle
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the tree of pages used in the rename tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot, "Страница 6", [])
    return wikiroot


@pytest.fixture
def opened_application(
    application: Application, wiki_with_pages: WikiDocument
) -> Iterator[Application]:
    """
    Application with the wiki opened.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    application.wikiroot = wiki_with_pages

    yield application

    application.wikiroot = None


@pytest.fixture
def rename_events() -> Iterator[Callable[[Any], SimpleNamespace]]:
    """
    Factory of the recorders of the onPageRename events.

    All the subscribed handlers are unsubscribed on teardown.
    """
    subscribed: list[tuple[Any, Any]] = []

    def _make(events: Any) -> SimpleNamespace:
        recorder = SimpleNamespace(count=0, sender=None)

        def _on_page_rename(page: WikiPage, oldSubpath: str) -> None:
            recorder.count += 1
            recorder.sender = page

        events += _on_page_rename
        subscribed.append((events, _on_page_rename))
        return recorder

    yield _make

    for events, handler in subscribed:
        events -= handler


def test_rename(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 1"]
    page.title = "Страница 1 new"

    assert page.title == "Страница 1 new"
    assert wiki_with_pages["Страница 1 new"] == page
    assert page.subpath == "Страница 1 new"
    assert wiki_with_pages["Страница 1"] is None
    assert os.path.exists(wiki_with_pages["Страница 1 new"].path)


def test_date_time(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 1"]
    page.datetime = datetime(2020, 1, 1)
    page.title = "Страница 1 new"

    delta = datetime.now() - page.datetime
    assert abs(delta.seconds) < 30


def test_event(
    opened_application: Application,
    wiki_with_pages: WikiDocument,
    rename_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = rename_events(opened_application.onPageRename)

    page = wiki_with_pages["Страница 1"]
    page.title = "Страница 1 new"

    assert recorder.count == 1
    assert recorder.sender == wiki_with_pages["Страница 1 new"]
    assert recorder.sender == page


def test_no_event(
    application: Application,
    wiki_with_pages: WikiDocument,
    rename_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = rename_events(application.onPageRename)

    page = wiki_with_pages["Страница 1"]
    page.title = "Страница 1 new"

    assert recorder.count == 0
    assert recorder.sender is None


def test_invalid_rename(wiki_with_pages: WikiDocument) -> None:
    def rename(page: WikiPage, newtitle: str) -> None:
        page.title = newtitle

    with pytest.raises(DuplicateTitle):
        rename(wiki_with_pages["Страница 1"], "СтраНица 6")


def test_rename_2(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 2/Страница 3"]
    page.title = "Страница 3 new"

    assert page.title == "Страница 3 new"
    assert wiki_with_pages["Страница 2/Страница 3 new"] == page
    assert page.subpath == "Страница 2/Страница 3 new"
    assert wiki_with_pages["Страница 2/Страница 3"] is None


def test_rename_3(wiki_with_pages: WikiDocument) -> None:
    page3 = wiki_with_pages["Страница 2/Страница 3"]
    page4 = page3["Страница 4"]

    page3.title = "Страница 3 new"

    assert page3["Страница 4"] == page4
    assert wiki_with_pages["Страница 2/Страница 3 new/Страница 4"] == page4


def test_rename_4(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 1"]
    page.title = "СтрАницА 1"

    assert page.title == "СтрАницА 1"
    assert wiki_with_pages["СтрАницА 1"] == page
    assert page.subpath == "СтрАницА 1"


def test_load(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 1"]
    page.title = "Страница 1 new"

    wiki = loadNotesTree(wiki_with_pages.path)
    assert wiki["Страница 1 new"] is not None
    assert wiki["Страница 1"] is None


def test_path(wiki_with_pages: WikiDocument) -> None:
    page2 = wiki_with_pages["Страница 2"]
    page3 = wiki_with_pages["Страница 2/Страница 3"]
    page4 = wiki_with_pages["Страница 2/Страница 3/Страница 4"]

    page2.title = "Страница 2 new"

    assert page2.path == os.path.join(wiki_with_pages.path, "Страница 2 new")
    assert page3.path == os.path.join(
        wiki_with_pages.path, "Страница 2 new", "Страница 3"
    )
    assert page4.path == os.path.join(
        wiki_with_pages.path, "Страница 2 new", "Страница 3", "Страница 4"
    )


def test_config(wiki_with_pages: WikiDocument) -> None:
    page2 = wiki_with_pages["Страница 2"]
    page3 = wiki_with_pages["Страница 2/Страница 3"]
    page4 = wiki_with_pages["Страница 2/Страница 3/Страница 4"]

    page2.title = "Страница 2 new"

    page2.tags = ["тег 1"]
    page3.tags = ["тег 2"]
    page4.tags = ["тег 3"]

    assert page2.tags[0] == "тег 1"
    assert page3.tags[0] == "тег 2"
    assert page4.tags[0] == "тег 3"


def test_rename_error(wiki_with_pages: WikiDocument) -> None:
    page = wiki_with_pages["Страница 2"]
    attach = Attachment(page)

    with open(attach.getFullPath("111.txt", True), "w"):
        try:
            page.title = "Новое имя"
        except OSError:
            pass
        else:
            assert os.path.exists(wiki_with_pages["Новое имя"].path)
            assert wiki_with_pages["Страница 2"] is None
