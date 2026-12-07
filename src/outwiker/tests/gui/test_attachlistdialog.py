"""Tests for the dialog inserting the (:attachlist:) command."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.actions.attachlist import (
    AttachListDialog,
    AttachListDialogController,
)


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def page(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiPage]:
    """
    Page opened in the application.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    page = TextPageFactory().create(wikiroot, "Страница 1", [])

    application.wikiroot = wikiroot
    application.selectedPage = page

    yield page

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def dialog(main_window: MainWindow, page: WikiPage) -> AttachListDialog:
    return AttachListDialog(main_window, page)


def _get_result(
    dialog: AttachListDialog,
    selected_sort: int,
    is_descend: bool,
    subdir: str | None = None,
) -> str | None:
    """Show the dialog with the chosen sorting and return its result."""
    controller = AttachListDialogController(dialog)

    Tester.dialogTester.appendOk()
    dialog.selectedSort = selected_sort
    dialog.isDescend = is_descend
    if subdir is not None:
        dialog.subdir = subdir

    return controller.getDialogResult()


def test_cancel(dialog: AttachListDialog) -> None:
    """Cancelling the dialog returns no command."""
    controller = AttachListDialogController(dialog)

    Tester.dialogTester.appendCancel()
    result = controller.getDialogResult()

    assert result is None


def test_sort_by_name(dialog: AttachListDialog) -> None:
    """Sorting by name in the ascending order."""
    result = _get_result(dialog, 0, False)

    assert result == "(:attachlist sort=name:)"


def test_sort_by_name_descend(dialog: AttachListDialog) -> None:
    """Sorting by name in the descending order."""
    result = _get_result(dialog, 0, True)

    assert result == "(:attachlist sort=descendname:)"


def test_sort_by_ext(dialog: AttachListDialog) -> None:
    """Sorting by extension in the ascending order."""
    result = _get_result(dialog, 1, False)

    assert result == "(:attachlist sort=ext:)"


def test_sort_by_ext_descend(dialog: AttachListDialog) -> None:
    """Sorting by extension in the descending order."""
    result = _get_result(dialog, 1, True)

    assert result == "(:attachlist sort=descendext:)"


def test_sort_by_size(dialog: AttachListDialog) -> None:
    """Sorting by size in the ascending order."""
    result = _get_result(dialog, 2, False)

    assert result == "(:attachlist sort=size:)"


def test_sort_by_size_descend(dialog: AttachListDialog) -> None:
    """Sorting by size in the descending order."""
    result = _get_result(dialog, 2, True)

    assert result == "(:attachlist sort=descendsize:)"


def test_sort_by_date(dialog: AttachListDialog) -> None:
    """Sorting by date in the ascending order."""
    result = _get_result(dialog, 3, False)

    assert result == "(:attachlist sort=date:)"


def test_sort_by_date_descend(dialog: AttachListDialog) -> None:
    """Sorting by date in the descending order."""
    result = _get_result(dialog, 3, True)

    assert result == "(:attachlist sort=descenddate:)"


def test_sort_by_name_subdir_dot(dialog: AttachListDialog) -> None:
    """The current directory (dot) is not added to the command."""
    result = _get_result(dialog, 0, False, subdir=".")

    assert result == "(:attachlist sort=name:)"


def test_sort_by_name_subdir_01(dialog: AttachListDialog) -> None:
    """The subdirectory is added to the command."""
    result = _get_result(dialog, 0, False, subdir="subdir_1")

    assert result == '(:attachlist sort=name subdir="subdir_1":)'


def test_sort_by_name_subdir_02(dialog: AttachListDialog) -> None:
    """The nested subdirectories are added to the command."""
    result = _get_result(dialog, 0, False, subdir="subdir_1/subdir_2")

    assert result == '(:attachlist sort=name subdir="subdir_1/subdir_2":)'


def test_sort_by_name_subdir_03(dialog: AttachListDialog) -> None:
    """The subdirectories with the back slashes are added as is."""
    result = _get_result(dialog, 0, False, subdir="subdir_1\\subdir_2")

    assert result == '(:attachlist sort=name subdir="subdir_1\\subdir_2":)'
