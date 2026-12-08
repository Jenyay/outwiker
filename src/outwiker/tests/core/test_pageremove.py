"""Tests for removing the wiki pages."""

import os.path
from collections.abc import Callable, Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the tree of pages used in the remove tests."""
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
    closed and the selected page is reset on teardown.
    """
    application.wikiroot = wiki_with_pages

    yield application

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def page_remove_events() -> Iterator[Callable[[Any], SimpleNamespace]]:
    """
    Factory of the recorders of the onPageRemove events.

    All the subscribed handlers are unsubscribed on teardown.
    """
    subscribed: list[tuple[Any, Any]] = []

    def _make(events: Any) -> SimpleNamespace:
        recorder = SimpleNamespace(count=0)

        def _on_page_remove(bookmarks: Any) -> None:
            """Handle the event of removing a page."""
            recorder.count += 1

        events += _on_page_remove
        subscribed.append((events, _on_page_remove))
        return recorder

    yield _make

    for events, handler in subscribed:
        events -= handler


def test_remove_1(
    opened_application: Application,
    wiki_with_pages: WikiDocument,
    page_remove_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = page_remove_events(opened_application.onPageRemove)

    # Remove a page from the root
    page6 = wiki_with_pages["Страница 6"]
    page6.remove()
    assert len(wiki_with_pages) == 2
    assert wiki_with_pages["Страница 6"] is None
    assert page6.isRemoved
    assert recorder.count == 1

    # Remove a subpage
    page3 = wiki_with_pages["Страница 2/Страница 3"]
    page4 = wiki_with_pages["Страница 2/Страница 3/Страница 4"]
    page3.remove()

    assert len(wiki_with_pages["Страница 2"]) == 0
    assert wiki_with_pages["Страница 2/Страница 3"] is None
    assert wiki_with_pages["Страница 2/Страница 3/Страница 4"] is None
    assert page3.isRemoved
    assert page4.isRemoved
    assert recorder.count == 3


def test_remove_2(
    opened_application: Application, wiki_with_pages: WikiDocument
) -> None:
    opened_application.selectedPage = wiki_with_pages["Страница 2"]

    wiki_with_pages["Страница 2"].remove()

    assert opened_application.selectedPage is None


def test_remove_3(
    opened_application: Application, wiki_with_pages: WikiDocument
) -> None:
    opened_application.selectedPage = wiki_with_pages["Страница 2/Страница 3/Страница 4"]

    wiki_with_pages["Страница 2"].remove()

    assert opened_application.selectedPage is None


def test_remove_4(
    opened_application: Application, wiki_with_pages: WikiDocument
) -> None:
    opened_application.selectedPage = wiki_with_pages["Страница 2/Страница 3"]

    wiki_with_pages["Страница 2"].remove()

    assert opened_application.selectedPage is None


def test_remove_no_event(
    application: Application,
    wiki_with_pages: WikiDocument,
    page_remove_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = page_remove_events(application.onPageRemove)

    # Remove a page from the root
    page6 = wiki_with_pages["Страница 6"]
    page6.remove()
    assert len(wiki_with_pages) == 2
    assert wiki_with_pages["Страница 6"] is None
    assert page6.isRemoved
    assert recorder.count == 0


def test_is_removed(wiki_with_pages: WikiDocument) -> None:
    """Check the isRemoved property."""
    page6 = wiki_with_pages["Страница 6"]
    page6.remove()
    assert page6.isRemoved

    # Remove a subpage
    page3 = wiki_with_pages["Страница 2/Страница 3"]
    page4 = wiki_with_pages["Страница 2/Страница 3/Страница 4"]
    page3.remove()

    assert page3.isRemoved
    assert page4.isRemoved

    assert not wiki_with_pages["Страница 2"].isRemoved


def test_remove_selected_page_1(wiki_with_pages: WikiDocument) -> None:
    """Removing the selected page."""
    # If a page from the root is removed, no page is selected
    wiki_with_pages.selectedPage = wiki_with_pages["Страница 6"]
    wiki_with_pages["Страница 6"].remove()

    assert wiki_with_pages.selectedPage is None

    # If a deeper page is removed, its parent becomes the selected page
    wiki_with_pages.selectedPage = wiki_with_pages[
        "Страница 2/Страница 3/Страница 4"
    ]
    wiki_with_pages.selectedPage.remove()
    assert wiki_with_pages.selectedPage == wiki_with_pages["Страница 2/Страница 3"]


def test_remove_selected_page_2(wiki_with_pages: WikiDocument) -> None:
    """Removing the selected page."""
    # If a deeper page is removed, its parent becomes the selected page
    wiki_with_pages.selectedPage = wiki_with_pages[
        "Страница 2/Страница 3/Страница 4"
    ]
    wiki_with_pages.selectedPage.remove()
    assert wiki_with_pages.selectedPage == wiki_with_pages["Страница 2/Страница 3"]


def test_remove_error_1(
    wiki_with_pages: WikiDocument, samplefiles_path: Path
) -> None:
    page = wiki_with_pages["Страница 2"]
    pagepath = page.path

    attach = Attachment(page)
    attachname = "add.png"
    attach.attach([str(samplefiles_path / attachname)])

    with open(attach.getFullPath("111.txt", True), "w"):
        try:
            page.remove()
        except IOError:
            assert os.path.exists(pagepath)
            assert wiki_with_pages["Страница 2"] is not None
            assert os.path.exists(wiki_with_pages["Страница 2"].path)
            assert len(wiki_with_pages) == 3
            assert wiki_with_pages["Страница 2/Страница 3"] is not None
            assert wiki_with_pages["Страница 2/Страница 3/Страница 4"] is not None
        else:
            assert wiki_with_pages["Страница 2"] is None
            assert not os.path.exists(pagepath)


def test_remove_error_2(
    wiki_with_pages: WikiDocument, samplefiles_path: Path
) -> None:
    page1 = wiki_with_pages["Страница 2"]
    page2 = wiki_with_pages["Страница 2/Страница 3"]

    pagepath = page1.path

    attach2 = Attachment(page2)
    attachname = "add.png"
    attach2.attach([str(samplefiles_path / attachname)])

    with open(attach2.getFullPath("111.txt", True), "w"):
        try:
            page1.remove()
        except IOError:
            assert os.path.exists(pagepath)
            assert wiki_with_pages["Страница 2"] is not None
            assert os.path.exists(wiki_with_pages["Страница 2"].path)
            assert len(wiki_with_pages) == 3
            assert wiki_with_pages["Страница 2/Страница 3"] is not None
            assert wiki_with_pages["Страница 2/Страница 3/Страница 4"] is not None
        else:
            assert wiki_with_pages["Страница 2"] is None
            assert not os.path.exists(pagepath)
