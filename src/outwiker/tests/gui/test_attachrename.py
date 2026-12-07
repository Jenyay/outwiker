"""Tests for renaming the attached files."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.app.attachment import renameAttach
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.gui.tester import Tester, getButtonId
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def attached_page(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
    samplefiles_path: Path,
) -> Iterator[WikiPage]:
    """
    Nested page with the attached files opened in the application.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])

    page = wikiroot["Страница 2/Страница 3"]

    files = ["accept.png", "add.png"]
    full_files_path = [str(samplefiles_path / fname) for fname in files]
    Attachment(page).attach(full_files_path)

    application.wikiroot = wikiroot
    application.wikiroot.selectedPage = page

    yield page

    application.selectedPage = None
    application.wikiroot = None


def test_rename_ok(main_window: MainWindow, attached_page: WikiPage) -> None:
    """The file is renamed."""
    fname_src = "accept.png"
    fname_new = "accept_renamed.png"

    renameAttach(main_window, attached_page, fname_src, fname_new)
    attach = Attachment(attached_page)

    assert fname_src not in attach.getAttachRelative()
    assert fname_new in attach.getAttachRelative()


def test_rename_self(main_window: MainWindow, attached_page: WikiPage) -> None:
    """Renaming the file to the same name keeps it."""
    fname = "accept.png"

    renameAttach(main_window, attached_page, fname, fname)
    attach = Attachment(attached_page)

    assert fname in attach.getAttachRelative()


def test_rename_cancel_id(main_window: MainWindow, attached_page: WikiPage) -> None:
    """Cancelling the dialog by the dialog identifier keeps both files."""
    fname_src = "accept.png"
    fname_new = "add.png"

    Tester.dialogTester.appendCancel()

    renameAttach(main_window, attached_page, fname_src, fname_new)
    attach = Attachment(attached_page)

    assert fname_src in attach.getAttachRelative()
    assert fname_new in attach.getAttachRelative()


def test_rename_cancel_button(main_window: MainWindow, attached_page: WikiPage) -> None:
    """Pressing the cancel button keeps both files."""
    fname_src = "accept.png"
    fname_new = "add.png"

    Tester.dialogTester.append(getButtonId, "cancel")

    renameAttach(main_window, attached_page, fname_src, fname_new)
    attach = Attachment(attached_page)

    assert fname_src in attach.getAttachRelative()
    assert fname_new in attach.getAttachRelative()


def test_rename_overwrite(main_window: MainWindow, attached_page: WikiPage) -> None:
    """Overwriting the existing file replaces it."""
    fname_src = "accept.png"
    fname_new = "add.png"

    Tester.dialogTester.append(getButtonId, "overwrite")

    renameAttach(main_window, attached_page, fname_src, fname_new)
    attach = Attachment(attached_page)
    attach_list = attach.getAttachRelative()

    assert fname_src not in attach_list
    assert fname_new in attach_list
    assert len(attach_list) == 1
