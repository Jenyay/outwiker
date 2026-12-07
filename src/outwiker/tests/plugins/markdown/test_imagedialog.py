"""Tests for the dialog inserting an image in the Markdown notation."""

from collections.abc import Iterator
from typing import Any

import pytest

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester


@pytest.fixture
def dialog(plugin_loader_gui: PluginsLoader, main_window: MainWindow) -> Iterator[Any]:
    """Image dialog of the plugin, the OK button is pressed when it is shown."""
    from markdown.images.imagedialog import ImageDialog

    dlg = ImageDialog(main_window)

    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield dlg

    dlg.Destroy()
    Tester.dialogTester.clear()


def _make_controller(dialog: Any, attach_list: list[str], selected_text: str) -> Any:
    """Controller of the image dialog filled with the given parameters."""
    from markdown.images.imagedialogcontroller import ImageDialogController

    return ImageDialogController(dialog, attach_list, selected_text)


def _show_dialog(dialog: Any, attach_list: list[str], selected_text: str) -> Any:
    """Show the image dialog and return its controller."""
    controller = _make_controller(dialog, attach_list, selected_text)
    controller.showDialog()

    return controller


def test_empty(dialog: Any) -> None:
    """The empty selected text and the empty attachment list."""
    controller = _show_dialog(dialog, [], "")

    assert controller.result == "![]()"


def test_comment_01(dialog: Any) -> None:
    """The selected text without the attached file becomes the comment."""
    controller = _show_dialog(dialog, [], "Комментарий")

    assert controller.result == "![Комментарий]()"

    assert dialog.comment == "Комментарий"
    assert dialog.fileName == ""
    assert dialog.filesList == []


def test_comment_02(dialog: Any) -> None:
    """The selected text is not treated as an attached file."""
    controller = _show_dialog(dialog, [], "__attach/image.png")

    assert controller.result == "![__attach/image.png]()"

    assert dialog.comment == "__attach/image.png"
    assert dialog.fileName == ""
    assert dialog.filesList == []


def test_attach_01(dialog: Any) -> None:
    """The selected text matching an attachment becomes the file name."""
    controller = _show_dialog(dialog, ["image.png"], "__attach/image.png")

    assert controller.result == "![](__attach/image.png)"

    assert dialog.comment == ""
    assert dialog.fileName == "__attach/image.png"
    assert dialog.filesList == ["__attach/image.png"]


def test_attach_02(dialog: Any) -> None:
    """The attachment list is sorted and prefixed with the attach path."""
    controller = _show_dialog(
        dialog, ["qqq.jpg", "image.png", "image.gif"], "__attach/image.png"
    )

    assert controller.result == "![](__attach/image.png)"

    assert dialog.comment == ""
    assert dialog.fileName == "__attach/image.png"
    assert dialog.filesList == [
        "__attach/image.gif",
        "__attach/image.png",
        "__attach/qqq.jpg",
    ]


def test_full_01(dialog: Any) -> None:
    """The comment and the attached file produce the full image link."""
    controller = _make_controller(
        dialog, ["qqq.jpg", "image.png", "image.gif"], "__attach/image.png"
    )

    dialog.comment = "Комментарий"
    controller.showDialog()

    assert controller.result == "![Комментарий](__attach/image.png)"

    assert dialog.comment == "Комментарий"
    assert dialog.fileName == "__attach/image.png"
    assert dialog.filesList == [
        "__attach/image.gif",
        "__attach/image.png",
        "__attach/qqq.jpg",
    ]
