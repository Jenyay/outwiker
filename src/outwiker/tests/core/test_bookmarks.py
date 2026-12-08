"""Tests for the bookmarks of the wiki pages."""

from collections.abc import Callable, Iterator
from types import SimpleNamespace
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.application import Application
from outwiker.core.bookmarks import Bookmarks
from outwiker.core.config import StringListSection
from outwiker.core.events import BookmarksChangedParams
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages used in the bookmark tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    return wikiroot


@pytest.fixture
def bookmarks(application: Application, wiki_with_pages: WikiDocument) -> Bookmarks:
    """Bookmarks over the test wiki."""
    result = Bookmarks()
    result.setWikiRoot(wiki_with_pages)
    return result


@pytest.fixture
def bookmarks_application(
    application: Application, wiki_with_pages: WikiDocument
) -> Iterator[Application]:
    """
    Application with the bookmarks bound to the wiki but without the opened wiki.

    The application is shared between the tests of the module, so the bookmarks
    are cleared on teardown.
    """
    application.bookmarks.clear()
    application.bookmarks.setWikiRoot(wiki_with_pages)

    yield application

    application.bookmarks.clear()
    application.wikiroot = None


@pytest.fixture
def opened_application(
    bookmarks_application: Application, wiki_with_pages: WikiDocument
) -> Iterator[Application]:
    """
    Application with the wiki opened and its bookmarks bound to the wiki.

    The application is shared between the tests of the module, so the wiki is
    closed and the bookmarks are cleared on teardown.
    """
    bookmarks_application.wikiroot = wiki_with_pages

    yield bookmarks_application

    bookmarks_application.wikiroot = None


@pytest.fixture
def bookmark_events() -> Iterator[Callable[[Any], SimpleNamespace]]:
    """
    Factory of the recorders of the onBookmarksChanged events.

    All the subscribed handlers are unsubscribed on teardown.
    """
    subscribed: list[tuple[Any, Any]] = []

    def _make(events: Any) -> SimpleNamespace:
        recorder = SimpleNamespace(count=0, sender=None, pages=[], action=0)

        def _on_bookmarks_changed(params: BookmarksChangedParams) -> None:
            recorder.count += 1
            recorder.sender = params.bookmarks
            recorder.pages = params.pages
            recorder.action = params.action

        events += _on_bookmarks_changed
        subscribed.append((events, _on_bookmarks_changed))
        return recorder

    yield _make

    for events, handler in subscribed:
        events -= handler


def test_add_to_bookmarks_as_subpath(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    # No bookmarks by default
    assert len(bookmarks) == 0

    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)

    assert len(bookmarks) == 1
    assert bookmarks[0].title == "Страница 1"

    # Check that bookmarks are saved to the config
    other_bookmarks = Bookmarks()
    other_bookmarks.setWikiRoot(wiki_with_pages)

    assert len(other_bookmarks) == 1
    assert other_bookmarks[0].title == "Страница 1"


def test_add_to_bookmarks_as_page_uid(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    # No bookmarks by default
    assert len(bookmarks) == 0

    bookmarks.add(wiki_with_pages["Страница 1"])

    assert len(bookmarks) == 1
    assert bookmarks[0].title == "Страница 1"

    # Check that bookmarks are saved to the config
    other_bookmarks = Bookmarks()
    other_bookmarks.setWikiRoot(wiki_with_pages)

    assert len(other_bookmarks) == 1
    assert other_bookmarks[0].title == "Страница 1"


def test_many_bookmarks_as_page_uid(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"])
    bookmarks.add(wiki_with_pages["Страница 2"])
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"])

    assert len(bookmarks) == 3
    assert bookmarks[0].subpath == "Страница 1"
    assert bookmarks[1].subpath == "Страница 2"
    assert bookmarks[2].subpath == "Страница 2/Страница 3"


def test_many_bookmarks_as_subpage(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"], subpath=True)

    assert len(bookmarks) == 3
    assert bookmarks[0].subpath == "Страница 1"
    assert bookmarks[1].subpath == "Страница 2"
    assert bookmarks[2].subpath == "Страница 2/Страница 3"


def test_remove_bookmarks_as_subpath(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"], subpath=True)

    bookmarks.remove(wiki_with_pages["Страница 2"])

    assert len(bookmarks) == 2
    assert bookmarks[0].subpath == "Страница 1"
    assert bookmarks[1].subpath == "Страница 2/Страница 3"


def test_remove_bookmarks_as_page_uid(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"])
    bookmarks.add(wiki_with_pages["Страница 2"])
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"])

    bookmarks.remove(wiki_with_pages["Страница 2"])

    assert len(bookmarks) == 2
    assert bookmarks[0].subpath == "Страница 1"
    assert bookmarks[1].subpath == "Страница 2/Страница 3"


def test_bookmark_event_as_page_uid(
    opened_application: Application,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = bookmark_events(opened_application.onBookmarksChanged)

    opened_application.bookmarks.add(wiki_with_pages["Страница 1"])
    assert recorder.count == 1
    assert recorder.sender == opened_application.bookmarks
    assert recorder.pages == [wiki_with_pages["Страница 1"]]

    opened_application.bookmarks.add(wiki_with_pages["Страница 2"])
    assert recorder.count == 2
    assert recorder.sender == opened_application.bookmarks

    opened_application.bookmarks.remove(wiki_with_pages["Страница 2"])
    assert recorder.count == 3
    assert recorder.sender == opened_application.bookmarks


def test_bookmark_event_as_subpath(
    opened_application: Application,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = bookmark_events(opened_application.onBookmarksChanged)

    opened_application.bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    assert recorder.count == 1
    assert recorder.sender == opened_application.bookmarks

    opened_application.bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    assert recorder.count == 2
    assert recorder.sender == opened_application.bookmarks

    opened_application.bookmarks.remove(wiki_with_pages["Страница 2"])
    assert recorder.count == 3
    assert recorder.sender == opened_application.bookmarks


def test_bookmark_no_event_as_page_uid(
    bookmarks_application: Application,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = bookmark_events(bookmarks_application.onBookmarksChanged)

    bookmarks_application.bookmarks.add(wiki_with_pages["Страница 1"])
    assert recorder.count == 0
    assert recorder.sender is None

    bookmarks_application.bookmarks.add(wiki_with_pages["Страница 2"])
    assert recorder.count == 0
    assert recorder.sender is None

    bookmarks_application.bookmarks.remove(wiki_with_pages["Страница 2"])
    assert recorder.count == 0
    assert recorder.sender is None


def test_bookmark_no_event_as_subpath(
    bookmarks_application: Application,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    recorder = bookmark_events(bookmarks_application.onBookmarksChanged)

    bookmarks_application.bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    assert recorder.count == 0
    assert recorder.sender is None

    bookmarks_application.bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    assert recorder.count == 0
    assert recorder.sender is None

    bookmarks_application.bookmarks.remove(wiki_with_pages["Страница 2"])
    assert recorder.count == 0
    assert recorder.sender is None


def test_page_in_bookmarks_as_page_uid(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"])
    bookmarks.add(wiki_with_pages["Страница 2"])
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"])

    assert bookmarks.pageMarked(wiki_with_pages["Страница 1"])

    assert bookmarks.pageMarked(wiki_with_pages["Страница 2/Страница 3"])

    assert not bookmarks.pageMarked(wiki_with_pages["Страница 1/Страница 5"])


def test_page_in_bookmarks_as_subpath(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"], subpath=True)

    assert bookmarks.pageMarked(wiki_with_pages["Страница 1"])

    assert bookmarks.pageMarked(wiki_with_pages["Страница 2/Страница 3"])

    assert not bookmarks.pageMarked(wiki_with_pages["Страница 1/Страница 5"])


def test_clone_bookmarks_as_page_uid(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    """Test for re-adding the same page."""
    bookmarks.add(wiki_with_pages["Страница 1"])
    bookmarks.add(wiki_with_pages["Страница 1"])

    assert len(bookmarks) == 1
    assert bookmarks[0].title == "Страница 1"


def test_clone_bookmarks_as_subpath(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    """Test for re-adding the same page."""
    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 1"], subpath=True)

    assert len(bookmarks) == 1
    assert bookmarks[0].title == "Страница 1"


def test_set_bookmarks(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    # No bookmarks by default
    assert len(bookmarks) == 0

    pages = [
        wiki_with_pages["Страница 1"],
        wiki_with_pages["Страница 2"],
        wiki_with_pages["Страница 2/Страница 3"],
    ]
    bookmarks.setBookmarks(pages)

    assert len(bookmarks) == 3
    assert bookmarks[0].title == "Страница 1"
    assert bookmarks[1].title == "Страница 2"
    assert bookmarks[2].title == "Страница 3"

    # Check that bookmarks are saved to the config
    other_bookmarks = Bookmarks()
    other_bookmarks.setWikiRoot(wiki_with_pages)

    assert len(other_bookmarks) == 3
    assert other_bookmarks[0].title == "Страница 1"
    assert other_bookmarks[1].title == "Страница 2"
    assert other_bookmarks[2].title == "Страница 3"


def test_set_bookmarks_event_contains_old_and_new_pages(
    bookmarks: Bookmarks,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    """
    BookmarksChangedParams.pages must contain both pages that were
    bookmarked before setBookmarks() call and pages passed to it.
    """
    # Old bookmarks
    bookmarks.add(wiki_with_pages["Страница 1"])
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"])

    recorder = bookmark_events(bookmarks.onBookmarksChanged)

    # New pages: "Страница 1/Страница 5" is not bookmarked yet,
    # "Страница 1" is already bookmarked
    pages = [
        wiki_with_pages["Страница 1/Страница 5"],
        wiki_with_pages["Страница 1"],
    ]
    bookmarks.setBookmarks(pages)

    assert recorder.count == 1
    assert recorder.sender == bookmarks
    assert recorder.action == BookmarksChangedParams.ACTION_FULL_UPDATE

    expected_subpaths = {
        "Страница 1",
        "Страница 2/Страница 3",
        "Страница 1/Страница 5",
    }
    assert {page.subpath for page in recorder.pages} == expected_subpaths
    # "Страница 1" must be mentioned only once
    assert len(recorder.pages) == len(expected_subpaths)


def test_set_bookmarks_event_contains_old_and_new_pages_as_subpath(
    bookmarks: Bookmarks,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    """
    Same as test_set_bookmarks_event_contains_old_and_new_pages, but old
    bookmarks are stored in config as subpaths.
    """
    # Old bookmarks stored as subpaths
    bookmarks.add(wiki_with_pages["Страница 2"], subpath=True)
    bookmarks.add(wiki_with_pages["Страница 2/Страница 3"], subpath=True)

    recorder = bookmark_events(bookmarks.onBookmarksChanged)

    pages = [
        wiki_with_pages["Страница 2/Страница 3/Страница 4"],
        wiki_with_pages["Страница 2"],
    ]
    bookmarks.setBookmarks(pages)

    assert recorder.count == 1
    assert recorder.sender == bookmarks
    assert recorder.action == BookmarksChangedParams.ACTION_FULL_UPDATE

    expected_subpaths = {
        "Страница 2",
        "Страница 2/Страница 3",
        "Страница 2/Страница 3/Страница 4",
    }
    assert {page.subpath for page in recorder.pages} == expected_subpaths
    assert len(recorder.pages) == len(expected_subpaths)


def test_set_bookmarks_event_no_old_bookmarks(
    bookmarks: Bookmarks,
    wiki_with_pages: WikiDocument,
    bookmark_events: Callable[[Any], SimpleNamespace],
) -> None:
    """
    If there were no bookmarks before setBookmarks() call,
    BookmarksChangedParams.pages must contain only passed pages.
    """
    assert len(bookmarks) == 0

    recorder = bookmark_events(bookmarks.onBookmarksChanged)

    pages = [
        wiki_with_pages["Страница 1"],
        wiki_with_pages["Страница 2"],
    ]
    bookmarks.setBookmarks(pages)

    assert recorder.count == 1
    assert recorder.sender == bookmarks
    assert recorder.action == BookmarksChangedParams.ACTION_FULL_UPDATE

    assert {page.subpath for page in recorder.pages} == {
        "Страница 1",
        "Страница 2",
    }
    assert len(recorder.pages) == 2


def test_subpath_bookmarks(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    config = StringListSection(
        wiki_with_pages.params, Bookmarks.CONFIG_SECTION, Bookmarks.CONFIG_OPTION
    )
    config.value = [
        wiki_with_pages["Страница 1"].subpath,
        wiki_with_pages["Страница 2/Страница 3"].subpath,
    ]

    bookmarks_new = Bookmarks()
    bookmarks_new.setWikiRoot(wiki_with_pages)

    assert bookmarks_new[0].title == "Страница 1"
    assert bookmarks_new[1].title == "Страница 3"


def test_page_uid_bookmarks(
    bookmarks: Bookmarks, wiki_with_pages: WikiDocument
) -> None:
    config = StringListSection(
        wiki_with_pages.params, Bookmarks.CONFIG_SECTION, Bookmarks.CONFIG_OPTION
    )
    config.value = [
        wiki_with_pages["Страница 1"].getUid(generate=True),
        wiki_with_pages["Страница 2/Страница 3"].getUid(generate=True),
    ]

    bookmarks_new = Bookmarks()
    bookmarks_new.setWikiRoot(wiki_with_pages)

    assert bookmarks_new[0].title == "Страница 1"
    assert bookmarks_new[1].title == "Страница 3"
