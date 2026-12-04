"""Tests for the wiki link dialog controller."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.app.clipboard import copyTextToClipboard
from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.gui.dialogs.linkdialog import LinkDialog
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.wikiconfig import WikiConfig
from outwiker.pages.wiki.wikilinkdialogcontroller import WikiLinkDialogController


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
def clipboard() -> Iterator[None]:
    """Clipboard without any text."""
    copyTextToClipboard("")

    yield

    copyTextToClipboard("")


@pytest.fixture
def dialog(empty_window: wx.Frame) -> Iterator[LinkDialog]:
    """Link dialog, the OK button is pressed when it is shown."""
    dlg = LinkDialog(empty_window)
    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield dlg

    dlg.Destroy()
    Tester.dialogTester.clear()


def test_empty(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """Empty selection produces an empty link and comment."""
    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == ""
    assert controller.comment == ""
    assert controller.linkResult == "[[]]"


def test_selected_http_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected HTTP link is used as the link."""
    selectedString = "https://jenyay.net"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert controller.linkResult == "[[https://jenyay.net]]"


def test_selected_page_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected page link is used as the link."""
    selectedString = "page://__adsfadfasdf"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert controller.linkResult == "[[page://__adsfadfasdf]]"


def test_selected_ftp_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected FTP link is used as the link."""
    selectedString = "ftp://jenyay.net"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert controller.linkResult == "[[ftp://jenyay.net]]"


def test_selected_http_link_2(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected HTTP link with upper-case letters is used as the link."""
    selectedString = "HTTPS://jenyay.net"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == selectedString
    assert controller.comment == selectedString
    assert controller.linkResult == "[[HTTPS://jenyay.net]]"


def test_selected_text(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected text that is not a link becomes the comment."""
    selectedString = "бла-бла-бла"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == ""
    assert controller.comment == selectedString
    assert controller.linkResult == "[[бла-бла-бла -> ]]"


def test_clipboard_https_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The HTTPS link in the clipboard is used as the link."""
    clipboardText = "http://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[http://jenyay.net]]"


def test_clipboard_http_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The HTTP link in the clipboard is used as the link."""
    clipboardText = "https://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[https://jenyay.net]]"


def test_clipboard_https_link_2(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The HTTPS link with upper-case letters in the clipboard is used as the link."""
    clipboardText = "HTTPS://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[HTTPS://jenyay.net]]"


def test_clipboard_http_link_2(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The HTTP link with upper-case letters in the clipboard is used as the link."""
    clipboardText = "HTTP://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[HTTP://jenyay.net]]"


def test_clipboard_ftp_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The FTP link in the clipboard is used as the link."""
    clipboardText = "ftp://jenyay.net"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[ftp://jenyay.net]]"


def test_clipboard_page_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The page link in the clipboard is used as the link."""
    clipboardText = "page://_asdfasdfasdf"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[page://_asdfasdfasdf]]"


def test_clipboard_exited_page_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The page link in the clipboard uses the page title as the comment."""
    page_uid = single_wiki_page.getUid()
    clipboardText = f"page://{page_uid}"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == single_wiki_page.display_title
    assert (
        controller.linkResult
        == f"[[{single_wiki_page.display_title} -> page://{page_uid}]]"
    )


def test_clipboard_exited_page_alias_link(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The page link in the clipboard uses the alias as the comment."""
    single_wiki_page.alias = "A page with an alias"
    page_uid = single_wiki_page.getUid()
    clipboardText = f"page://{page_uid}"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == single_wiki_page.display_title
    assert (
        controller.linkResult
        == f"[[{single_wiki_page.display_title} -> page://{page_uid}]]"
    )


def test_clipboard_anchor(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The anchor in the clipboard is used as the link."""
    clipboardText = "#anchor"
    copyTextToClipboard(clipboardText)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert controller.link == clipboardText
    assert controller.comment == clipboardText
    assert controller.linkResult == "[[#anchor]]"


def test_attach(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The attached files are listed in the dialog."""
    Attachment(single_wiki_page).attach(files)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert "accept.png" in dialog.linkText.GetItems()
    assert "add.png" in dialog.linkText.GetItems()
    assert "html.txt" in dialog.linkText.GetItems()


def test_attach_subdir(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The attached files in a subdirectory are listed in the dialog."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach(files)
    attach.attach(files, subdir)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    dialog_files = [fname.replace("\\", "/") for fname in dialog.linkText.GetItems()]

    assert "subdir 1/subdir 2/accept.png" in dialog_files
    assert "subdir 1/subdir 2/add.png" in dialog_files
    assert "subdir 1/subdir 2/html.txt" in dialog_files
    assert "subdir 1/subdir 2/accept.png" in dialog_files
    assert "subdir 1/subdir 2/add.png" in dialog_files
    assert "subdir 1/subdir 2/html.txt" in dialog_files


def test_attach_hidden_subdir(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The hidden subdirectory is not listed in the dialog."""
    hidden_subdir = "__thumb"

    attach = Attachment(single_wiki_page)
    attach.attach(files)
    attach.createSubdir(hidden_subdir)

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    controller.showDialog()

    assert hidden_subdir not in dialog.linkText.GetItems()


def test_selected_attach(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment is used as the link."""
    Attachment(single_wiki_page).attach(files)
    selectedString = "Attach:add.png"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == "Attach:add.png"
    assert controller.comment == "Attach:add.png"
    assert controller.linkResult == "[[Attach:add.png]]"

    assert dialog.linkText.GetValue() == "add.png"


def test_selected_attach_single_quotes(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment with single quotes is used as the link."""
    Attachment(single_wiki_page).attach(files)
    selectedString = "Attach:'add.png'"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == "Attach:'add.png'"
    assert controller.comment == "Attach:'add.png'"
    assert controller.linkResult == "[[Attach:'add.png']]"

    assert dialog.linkText.GetValue() == "add.png"


def test_selected_attach_double_quotes(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment with double quotes is used as the link."""
    Attachment(single_wiki_page).attach(files)
    selectedString = 'Attach:"add.png"'

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link == 'Attach:"add.png"'
    assert controller.comment == 'Attach:"add.png"'
    assert controller.linkResult == '[[Attach:"add.png"]]'

    assert dialog.linkText.GetValue() == "add.png"


def test_selected_attach_subdir_back_slash_single_quotes(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment in a subdirectory with single quotes is used as the link."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach(files, subdir)

    selectedString = "Attach:'subdir 1\\subdir 2\\add.png'"

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link.replace("\\", "/") == "Attach:'subdir 1/subdir 2/add.png'"

    assert controller.comment.replace("\\", "/") == "Attach:'subdir 1/subdir 2/add.png'"

    assert (
        controller.linkResult.replace("\\", "/")
        == "[[Attach:'subdir 1/subdir 2/add.png']]"
    )

    assert dialog.linkText.GetValue().replace("\\", "/") == "subdir 1/subdir 2/add.png"


def test_selected_attach_subdir_back_slash_double_quotes(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment in a subdirectory with double quotes is used as the link."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach(files, subdir)

    selectedString = 'Attach:"subdir 1\\subdir 2\\add.png"'

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link.replace("\\", "/") == 'Attach:"subdir 1/subdir 2/add.png"'

    assert controller.comment.replace("\\", "/") == 'Attach:"subdir 1/subdir 2/add.png"'

    assert (
        controller.linkResult.replace("\\", "/")
        == '[[Attach:"subdir 1/subdir 2/add.png"]]'
    )

    assert dialog.linkText.GetValue().replace("\\", "/") == "subdir 1/subdir 2/add.png"


def test_selected_attach_subdir_forward_slash(
    application: Application,
    single_wiki_page: WikiPage,
    files: list[Path],
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The selected attachment in a subdirectory with forward slashes is used as the link."""
    subdir = "subdir 1/subdir 2"

    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach(files, subdir)

    selectedString = 'Attach:"subdir 1/subdir 2/add.png"'

    controller = WikiLinkDialogController(
        application, single_wiki_page, dialog, selectedString
    )
    controller.showDialog()

    assert controller.link.replace("\\", "/") == 'Attach:"subdir 1/subdir 2/add.png"'

    assert controller.comment.replace("\\", "/") == 'Attach:"subdir 1/subdir 2/add.png"'

    assert (
        controller.linkResult.replace("\\", "/")
        == '[[Attach:"subdir 1/subdir 2/add.png"]]'
    )

    assert dialog.linkText.GetValue().replace("\\", "/") == "subdir 1/subdir 2/add.png"


def test_link_style_01(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The link is created with the style 0 (comment -> link)."""
    config.linkStyleOptions.value = 0

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    dialog.link = "Ссылка"
    dialog.comment = "Коммент"

    controller.showDialog()

    assert controller.linkResult == "[[Коммент -> Ссылка]]"


def test_link_style_02(
    application: Application,
    single_wiki_page: WikiPage,
    dialog: LinkDialog,
    config: WikiConfig,
    clipboard: None,
) -> None:
    """The link is created with the style 1 (link | comment)."""
    config.linkStyleOptions.value = 1

    controller = WikiLinkDialogController(application, single_wiki_page, dialog, "")
    dialog.link = "Ссылка"
    dialog.comment = "Коммент"

    controller.showDialog()

    assert controller.linkResult == "[[Ссылка | Коммент]]"
