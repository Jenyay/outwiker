"""Tests for moving the pages through the application interface."""

from collections.abc import Iterator

import pytest

from outwiker.api.app.tree import movePage
from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages used in the moving tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot, "Страница 3", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2"], "Страница 4", [])

    return wikiroot


@pytest.fixture(autouse=True)
def cleaner(application: Application, main_window: MainWindow) -> Iterator[None]:
    """The error counter is reset and the wiki is closed around each test."""
    main_window.toaster.counter.clear()

    yield

    application.selectedPage = None
    application.wikiroot = None
    main_window.toaster.counter.clear()


def test_error_move_to_self_current(
    application: Application,
    main_window: MainWindow,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Moving the selected page into itself shows an error."""
    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    movePage(wikiroot_with_pages["Страница 1"], wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is not None
    assert main_window.toaster.counter.showErrorCount == 1


def test_error_move_to_self(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """Moving a page into itself without the opened wiki shows an error."""
    movePage(wikiroot_with_pages["Страница 1"], wikiroot_with_pages["Страница 1"])

    assert wikiroot_with_pages["Страница 1"] is not None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_03(wikiroot_with_pages: WikiDocument) -> None:
    """Moving a page into the wiki root keeps the page."""
    movePage(wikiroot_with_pages["Страница 1"], wikiroot_with_pages)

    assert wikiroot_with_pages["Страница 1"] is not None


def test_command_move_04(
    application: Application, wikiroot_with_pages: WikiDocument
) -> None:
    """Moving the selected page into the wiki root keeps the page."""
    application.wikiroot = wikiroot_with_pages
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    movePage(wikiroot_with_pages["Страница 1"], wikiroot_with_pages)

    assert wikiroot_with_pages["Страница 1"] is not None


def test_command_move_05(wikiroot_with_pages: WikiDocument) -> None:
    """A page is moved into another page of the root."""
    movePage(wikiroot_with_pages["Страница 1"], wikiroot_with_pages["Страница 2"])

    assert wikiroot_with_pages["Страница 1"] is None
    assert wikiroot_with_pages["Страница 2/Страница 1"] is not None


def test_command_move_06(wikiroot_with_pages: WikiDocument) -> None:
    """A page is moved into a nested page."""
    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 1"] is None
    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is not None


def test_error_move_to_child(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """Moving a page into a page with the same child title shows an error."""
    movePage(wikiroot_with_pages["Страница 3"], wikiroot_with_pages["Страница 2"])

    assert wikiroot_with_pages["Страница 3"] is not None
    assert wikiroot_with_pages["Страница 2/Страница 3"] is not None
    assert main_window.toaster.counter.showErrorCount == 1


# TODO: Problem. Tests crash with segmentation fault with this test
# def test_error_duplicate_title():
#     main_window.toaster.counter.clear()
#
#     movePage(wikiroot_with_pages["Страница 2/Страница 3"], wikiroot_with_pages)
#
#     assert wikiroot_with_pages["Страница 3"] is not None
#     assert wikiroot_with_pages["Страница 2/Страница 3"] is not None
#     assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_09(wikiroot_with_pages: WikiDocument) -> None:
    """Moving None pages raises an assertion error."""
    with pytest.raises(AssertionError):
        movePage(wikiroot_with_pages["Страница 1"], None)

    with pytest.raises(AssertionError):
        movePage(None, wikiroot_with_pages)


def test_command_move_10_readonly(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """A read-only page cannot be moved into a read-only page."""
    wikiroot_with_pages["Страница 1"].readonly = True
    wikiroot_with_pages["Страница 2/Страница 3"].readonly = True

    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 1"] is not None
    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_11_readonly(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """A page cannot be moved into a read-only page."""
    wikiroot_with_pages["Страница 1"].readonly = False
    wikiroot_with_pages["Страница 2/Страница 3"].readonly = True

    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is None
    assert wikiroot_with_pages["Страница 1"] is not None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_12_readonly(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """A read-only page cannot be moved."""
    wikiroot_with_pages["Страница 1"].readonly = True
    wikiroot_with_pages["Страница 2/Страница 3"].readonly = False

    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 1"] is not None
    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_13_readonly(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """A read-only page cannot be moved into a page of a writable wiki."""
    wikiroot_with_pages["Страница 1"].readonly = True
    wikiroot_with_pages.readonly = False

    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 1"] is not None
    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_move_14_readonly(
    main_window: MainWindow, wikiroot_with_pages: WikiDocument
) -> None:
    """A read-only page cannot be moved in a read-only wiki."""
    wikiroot_with_pages["Страница 1"].readonly = True
    wikiroot_with_pages.readonly = True

    movePage(
        wikiroot_with_pages["Страница 1"],
        wikiroot_with_pages["Страница 2/Страница 3"],
    )

    assert wikiroot_with_pages["Страница 1"] is not None
    assert wikiroot_with_pages["Страница 2/Страница 3/Страница 1"] is None
    assert main_window.toaster.counter.showErrorCount == 1
