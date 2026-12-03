"""Tests for the HTML link dialog controller."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.app.clipboard import copyTextToClipboard
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.defines import PAGE_ATTACH_DIR
from outwiker.gui.dialogs.linkdialog import LinkDialog
from outwiker.gui.tester import Tester
from outwiker.pages.html.htmllinkdialogcontroller import HtmlLinkDialogController
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.wiki.wikiconfig import WikiConfig


@pytest.fixture(autouse=True)
def clipboard() -> Iterator[None]:
    """Clipboard without any text."""
    copyTextToClipboard("")

    yield

    copyTextToClipboard("")


@pytest.fixture
def application_wiki(
    application: Application, wikiroot: WikiDocument
) -> Iterator[WikiDocument]:
    """
    Wiki opened in the application.

    The application is shared between the tests of the module, so the wiki
    is closed on teardown.
    """
    application.wikiroot = wikiroot

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def test_page(application_wiki: WikiDocument) -> WikiPage:
    """HTML page for which the link dialog is shown."""
    return HtmlPageFactory().create(application_wiki, "Страница 1", [])


@pytest.fixture
def files(samplefiles_path: Path) -> list[Path]:
    """Sample files used to test the attachments."""
    return [
        samplefiles_path / "accept.png",
        samplefiles_path / "add.png",
        samplefiles_path / "html.txt",
    ]


@pytest.fixture
def config(application: Application) -> Iterator[WikiConfig]:
    """Wiki configuration with the default link style."""
    config = WikiConfig(application.config)
    config.linkStyleOptions.value = 0

    yield config

    config.linkStyleOptions.value = 0


@pytest.fixture
def dialog(main_window: MainWindow) -> Iterator[LinkDialog]:
    """Link dialog, the OK button is pressed when it is shown."""
    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    dlg = LinkDialog(main_window)

    yield dlg

    dlg.Destroy()
    Tester.dialogTester.clear()


def test_empty(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """Empty selection produces an empty link and comment."""
    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == ""
    assert controller.comment == ""
    assert controller.linkResult == '<a href=""></a>'


def test_selected_http_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected HTTP link is used as the link."""
    selectedString = "https://jenyay.net"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert (
        controller.linkResult == '<a href="https://jenyay.net">https://jenyay.net</a>'
    )


def test_selected_page_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected page link is used as the link."""
    selectedString = "page://__adsfadfasdf"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert (
        controller.linkResult
        == '<a href="page://__adsfadfasdf">page://__adsfadfasdf</a>'
    )


def test_selected_ftp_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected FTP link is used as the link."""
    selectedString = "ftp://jenyay.net"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert controller.linkResult == '<a href="ftp://jenyay.net">ftp://jenyay.net</a>'


def test_selected_http_link_2(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected HTTP link with upper-case letters is used as the link."""
    selectedString = "HTTPS://jenyay.net"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert (
        controller.linkResult == '<a href="HTTPS://jenyay.net">HTTPS://jenyay.net</a>'
    )


def test_selected_text(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected text that is not a link becomes the comment."""
    selectedString = "бла-бла-бла"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert controller.link == ""
    assert controller.comment == selectedString
    assert controller.linkResult == '<a href="">бла-бла-бла</a>'


def test_clipboard_http_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The HTTP link in the clipboard is used as the link."""
    clipboardText = "https://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert (
        controller.linkResult == '<a href="https://jenyay.net">https://jenyay.net</a>'
    )


def test_clipboard_http_link_2(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The HTTP link with upper-case letters in the clipboard is used as the link."""
    clipboardText = "HTTPS://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert (
        controller.linkResult == '<a href="HTTPS://jenyay.net">HTTPS://jenyay.net</a>'
    )


def test_clipboard_ftp_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The FTP link in the clipboard is used as the link."""
    clipboardText = "ftp://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == '<a href="ftp://jenyay.net">ftp://jenyay.net</a>'


def test_clipboard_page_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The page link in the clipboard is used as the link."""
    clipboardText = "page://_asdfasdfasdf"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert (
        controller.linkResult
        == '<a href="page://_asdfasdfasdf">page://_asdfasdfasdf</a>'
    )


def test_clipboard_exited_page_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The page link in the clipboard uses the page title as the comment."""
    page_uid = test_page.getUid()
    clipboardText = f"page://{page_uid}"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == test_page.display_title
    assert (
        controller.linkResult
        == f'<a href="page://{page_uid}">{test_page.display_title}</a>'
    )


def test_clipboard_exited_with_alias_page_link(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The page link in the clipboard uses the alias as the comment."""
    test_page.alias = "Tha page with an alias"
    page_uid = test_page.getUid()
    clipboardText = f"page://{page_uid}"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == test_page.display_title
    assert (
        controller.linkResult
        == f'<a href="page://{page_uid}">{test_page.display_title}</a>'
    )


def test_clipboard_anchor(
    test_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The anchor in the clipboard is used as the link."""
    clipboardText = "#anchor"
    copyTextToClipboard(clipboardText)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == '<a href="#anchor">#anchor</a>'


def test_attach(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The attached files are listed in the dialog."""
    Attachment(test_page).attach(files)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert "accept.png" in dialog.linkText.GetItems()
    assert "add.png" in dialog.linkText.GetItems()
    assert "html.txt" in dialog.linkText.GetItems()


def test_attach_subdir(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The attached files in a subdirectory are listed in the dialog."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(test_page)
    attach.createSubdir(subdir)
    attach.attach(files)
    attach.attach(files, subdir)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    dialog_files = [fname.replace("\\", "/") for fname in dialog.linkText.GetItems()]

    assert "subdir 1/subdir 2/accept.png" in dialog_files
    assert "subdir 1/subdir 2/add.png" in dialog_files
    assert "subdir 1/subdir 2/html.txt" in dialog_files
    assert "subdir 1/subdir 2/accept.png" in dialog_files
    assert "subdir 1/subdir 2/add.png" in dialog_files
    assert "subdir 1/subdir 2/html.txt" in dialog_files


def test_attach_hidden_subdir(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The hidden subdirectory is not listed in the dialog."""
    hidden_subdir = "__thumb"

    attach = Attachment(test_page)
    attach.attach(files)
    attach.createSubdir(hidden_subdir)

    controller = HtmlLinkDialogController(test_page, dialog, "")
    controller.showDialog()

    assert hidden_subdir not in dialog.linkText.GetItems()


def test_selected_attach(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected attachment is used as the link."""
    Attachment(test_page).attach(files)
    selectedString = f"{PAGE_ATTACH_DIR}/add.png"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert "accept.png" in dialog.linkText.GetItems()
    assert "add.png" in dialog.linkText.GetItems()
    assert "html.txt" in dialog.linkText.GetItems()

    assert controller.link == f"{PAGE_ATTACH_DIR}/add.png"
    assert controller.comment == f"{PAGE_ATTACH_DIR}/add.png"
    assert (
        controller.linkResult
        == f'<a href="{PAGE_ATTACH_DIR}/add.png">{PAGE_ATTACH_DIR}/add.png</a>'
    )

    assert dialog.linkText.GetValue() == "add.png"


def test_selected_attach_subdir_back_slash(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected attachment in a subdirectory with backslashes is used as the link."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(test_page)
    attach.createSubdir(subdir)
    attach.attach(files, subdir)

    selectedString = f"{PAGE_ATTACH_DIR}\\subdir 1\\subdir 2\\add.png"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert (
        controller.link.replace("\\", "/")
        == f"{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png"
    )
    assert controller.comment == selectedString
    assert (
        controller.linkResult
        == f'<a href="{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png">{PAGE_ATTACH_DIR}\\subdir 1\\subdir 2\\add.png</a>'
    )

    assert dialog.linkText.GetValue().replace("\\", "/") == "subdir 1/subdir 2/add.png"


def test_selected_attach_subdir_forward_slash(
    test_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
) -> None:
    """The selected attachment in a subdirectory with forward slashes is used as the link."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(test_page)
    attach.createSubdir(subdir)
    attach.attach(files, subdir)

    selectedString = f"{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png"

    controller = HtmlLinkDialogController(test_page, dialog, selectedString)
    controller.showDialog()

    assert (
        controller.link.replace("\\", "/")
        == f"{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png"
    )
    assert (
        controller.comment.replace("\\", "/")
        == f"{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png"
    )
    assert (
        controller.linkResult
        == f'<a href="{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png">{PAGE_ATTACH_DIR}/subdir 1/subdir 2/add.png</a>'
    )

    assert dialog.linkText.GetValue().replace("\\", "/") == "subdir 1/subdir 2/add.png"
