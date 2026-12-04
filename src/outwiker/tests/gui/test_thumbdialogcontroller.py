"""Tests for the controller of the thumbnails dialog."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.thumbdialog import ThumbDialog
from outwiker.pages.wiki.thumbdialogcontroller import ThumbDialogController


@pytest.fixture(autouse=True)
def dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def attached_page(single_wiki_page: WikiPage, samplefiles_path: Path) -> WikiPage:
    """Page with the sample images and the non-image file attached."""
    Attachment(single_wiki_page).attach(_sample_files(samplefiles_path))
    return single_wiki_page


@pytest.fixture
def attached_page_in_subdir(
    single_wiki_page: WikiPage, samplefiles_path: Path
) -> WikiPage:
    """Page with the sample files attached into a nested subdirectory."""
    subdir = Path("subdir 1", "subdir 2")
    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach(_sample_files(samplefiles_path), subdir)

    return single_wiki_page


def _sample_files(samplefiles_path: Path) -> list[str]:
    """Paths of the sample files used to test the attachments."""
    names = [
        "accept.png",
        "add.png",
        "first.jpg",
        "image.jpeg",
        "файл с пробелами.tmp",
    ]
    return [str(samplefiles_path / name) for name in names]


def _select_file(dialog: ThumbDialog, fname: str) -> None:
    dialog.SetSelectedFile(fname)


def _set_scale(dialog: ThumbDialog, scale_type: int, value: int) -> None:
    dialog.scaleType = scale_type
    dialog.scale = value


def _show_dialog(
    application: Application,
    main_window: MainWindow,
    page: WikiPage,
    selected_text: str = "",
) -> ThumbDialogController:
    """Show the thumbnails dialog and return its controller."""
    controller = ThumbDialogController(application, main_window, page, selected_text)
    controller.showDialog()

    return controller


def test_empty(
    application: Application, main_window: MainWindow, single_wiki_page: WikiPage
) -> None:
    """The dialog is not shown for a page without attachments."""
    controller = _show_dialog(application, main_window, single_wiki_page)

    assert controller.result == ""


def test_attach_list(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The dialog combobox contains the images only."""
    Tester.dialogTester.appendCancel()

    controller = _show_dialog(application, main_window, attached_page)

    assert "accept.png" in controller.filesList
    assert "add.png" in controller.filesList
    assert "first.jpg" in controller.filesList
    assert "image.jpeg" in controller.filesList
    assert "файл с пробелами.tmp" not in controller.filesList


def test_selected_attach_no_quotes(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The selected Attach: link without quotes is recognized."""
    selected_text = "Attach:accept.png"
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == "accept.png"


def test_selected_attach_single_quotes(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The selected Attach: link in the single quotes is recognized."""
    selected_text = "Attach:'accept.png'"
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == "accept.png"


def test_selected_attach_double_quotes(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The selected Attach: link in the double quotes is recognized."""
    selected_text = 'Attach:"accept.png"'
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == "accept.png"


def test_selected_attach_subdir_forward_slashes_single_quotes(
    application: Application,
    main_window: MainWindow,
    attached_page_in_subdir: WikiPage,
) -> None:
    """The Attach: link to the subdirectory is recognized."""
    relative_path = "subdir 1/subdir 2/accept.png"
    selected_text = f"Attach:'{relative_path}'"
    Tester.dialogTester.appendOk()

    controller = _show_dialog(
        application, main_window, attached_page_in_subdir, selected_text
    )

    assert controller.selectedFile == relative_path


def test_selected_attach_subdir_back_slashes_single_quotes(
    application: Application,
    main_window: MainWindow,
    attached_page_in_subdir: WikiPage,
) -> None:
    """The back slashes in the Attach: link are replaced with the forward ones."""
    relative_path = "subdir 1\\subdir 2\\accept.png"
    selected_text = f"Attach:'{relative_path}'"
    Tester.dialogTester.appendOk()

    controller = _show_dialog(
        application, main_window, attached_page_in_subdir, selected_text
    )

    assert controller.selectedFile == relative_path.replace("\\", "/")


def test_selected_attach_subdir_forward_slashes_double_quotes(
    application: Application,
    main_window: MainWindow,
    attached_page_in_subdir: WikiPage,
) -> None:
    """The Attach: link in the double quotes to the subdirectory is recognized."""
    relative_path = "subdir 1/subdir 2/accept.png"
    selected_text = f'Attach:"{relative_path}"'
    Tester.dialogTester.appendOk()

    controller = _show_dialog(
        application, main_window, attached_page_in_subdir, selected_text
    )

    assert controller.selectedFile == relative_path


def test_selected_attach_subdir_back_slashes_double_quotes(
    application: Application,
    main_window: MainWindow,
    attached_page_in_subdir: WikiPage,
) -> None:
    """The back slashes in the quoted Attach: link are replaced."""
    relative_path = "subdir 1\\subdir 2\\accept.png"
    selected_text = f'Attach:"{relative_path}"'
    Tester.dialogTester.appendOk()

    controller = _show_dialog(
        application, main_window, attached_page_in_subdir, selected_text
    )

    assert controller.selectedFile == relative_path.replace("\\", "/")


def test_selected_attach_2(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The selected text that is not an Attach: link is ignored."""
    selected_text = "бла-бла-бла"
    Tester.dialogTester.appendCancel()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == ""


def test_selected_attach_3(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The Attach: link to the missing file is ignored."""
    selected_text = "Attach:accept-2.png"
    Tester.dialogTester.appendCancel()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == ""


def test_selected_attach_4(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The white spaces around the selected Attach: link are stripped."""
    selected_text = "  Attach:accept.png   "
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page, selected_text)

    assert controller.selectedFile == "accept.png"


def test_result_1(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The selected file produces the thumbnails command without the size."""
    Tester.dialogTester.append(_select_file, "accept.png")
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page)

    assert controller.result == "%thumb%Attach:accept.png%%"


def test_result_width(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The width from the dialog is added to the thumbnails command."""
    Tester.dialogTester.append(_select_file, "accept.png")
    Tester.dialogTester.append(_set_scale, ThumbDialog.WIDTH, 100)
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page)

    assert controller.result == "%thumb width=100%Attach:accept.png%%"


def test_result_height(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The height from the dialog is added to the thumbnails command."""
    Tester.dialogTester.append(_select_file, "accept.png")
    Tester.dialogTester.append(_set_scale, ThumbDialog.HEIGHT, 100)
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page)

    assert controller.result == "%thumb height=100%Attach:accept.png%%"


def test_result_max_size(
    application: Application, main_window: MainWindow, attached_page: WikiPage
) -> None:
    """The max size from the dialog is added to the thumbnails command."""
    Tester.dialogTester.append(_select_file, "accept.png")
    Tester.dialogTester.append(_set_scale, ThumbDialog.MAX_SIZE, 100)
    Tester.dialogTester.appendOk()

    controller = _show_dialog(application, main_window, attached_page)

    assert controller.result == "%thumb maxsize=100%Attach:accept.png%%"
