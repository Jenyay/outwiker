"""Tests for the dialog inserting the (:childlist:) command."""

from collections.abc import Iterator

import pytest

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.actions.childlist import (
    ChildListDialog,
    ChildListDialogController,
)


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def dialog(main_window: MainWindow) -> ChildListDialog:
    return ChildListDialog(main_window)


def _get_result(
    dialog: ChildListDialog, selected_sort: int, is_descend: bool
) -> str | None:
    """Show the dialog with the chosen sorting and return its result."""
    controller = ChildListDialogController(dialog)

    Tester.dialogTester.appendOk()
    dialog.selectedSort = selected_sort
    dialog.isDescend = is_descend

    return controller.getDialogResult()


def test_cancel(dialog: ChildListDialog) -> None:
    """Cancelling the dialog returns no command."""
    controller = ChildListDialogController(dialog)
    Tester.dialogTester.appendCancel()
    result = controller.getDialogResult()

    assert result is None


def test_sort_by_order(dialog: ChildListDialog) -> None:
    """The default sorting by order is not added to the command."""
    result = _get_result(dialog, 0, False)

    assert result == "(:childlist:)"


def test_sort_by_order_descend(dialog: ChildListDialog) -> None:
    """Sorting by order in the descending order."""
    result = _get_result(dialog, 0, True)

    assert result == "(:childlist sort=descendorder:)"


def test_sort_by_name(dialog: ChildListDialog) -> None:
    """Sorting by name in the ascending order."""
    result = _get_result(dialog, 1, False)

    assert result == "(:childlist sort=name:)"


def test_sort_by_name_descend(dialog: ChildListDialog) -> None:
    """Sorting by name in the descending order."""
    result = _get_result(dialog, 1, True)

    assert result == "(:childlist sort=descendname:)"


def test_sort_by_creation(dialog: ChildListDialog) -> None:
    """Sorting by creation date in the ascending order."""
    result = _get_result(dialog, 2, False)

    assert result == "(:childlist sort=creation:)"


def test_sort_by_creation_descend(dialog: ChildListDialog) -> None:
    """Sorting by creation date in the descending order."""
    result = _get_result(dialog, 2, True)

    assert result == "(:childlist sort=descendcreation:)"


def test_sort_by_edit(dialog: ChildListDialog) -> None:
    """Sorting by modification date in the ascending order."""
    result = _get_result(dialog, 3, False)

    assert result == "(:childlist sort=edit:)"


def test_sort_by_edit_descend(dialog: ChildListDialog) -> None:
    """Sorting by modification date in the descending order."""
    result = _get_result(dialog, 3, True)

    assert result == "(:childlist sort=descendedit:)"
