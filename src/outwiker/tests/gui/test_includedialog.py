"""Tests for the dialog inserting the (:include:) command."""

from collections.abc import Callable, Iterator

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.actions.include import IncludeDialog, IncludeDialogController


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def attached_page(
    application: Application,
    ow_application: OutWikerApplication,
    page_with_attachments: Callable[[list[str]], WikiPage],
) -> WikiPage:
    """Wiki page with the attached files."""
    return page_with_attachments(
        [
            "accept.png",
            "add.png",
            "anchor.png",
            "файл с пробелами.tmp",
            "dir",
        ]
    )


@pytest.fixture
def dialog(main_window: MainWindow) -> IncludeDialog:
    return IncludeDialog(main_window)


def _get_result(
    dialog: IncludeDialog,
    page: WikiPage,
    attachment: str,
    selected_encoding: int,
    escape_html: bool,
    parse_wiki: bool,
) -> str | None:
    """Show the dialog with the chosen parameters and return its result."""
    controller = IncludeDialogController(dialog, page)

    Tester.dialogTester.appendOk()
    dialog.selectedAttachment = attachment
    dialog.selectedEncoding = selected_encoding
    dialog.escapeHtml = escape_html
    dialog.parseWiki = parse_wiki

    return controller.getDialogResult()


def test_cancel(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """Cancelling the dialog returns no command."""
    controller = IncludeDialogController(dialog, attached_page)
    Tester.dialogTester.appendCancel()
    result = controller.getDialogResult()

    assert result is None


def test_01(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The default command for the first attachment."""
    result = _get_result(dialog, attached_page, "accept.png", 0, False, False)

    assert result == '(:include Attach:"accept.png":)'


def test_02(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The default command for the second attachment."""
    result = _get_result(dialog, attached_page, "add.png", 0, False, False)

    assert result == '(:include Attach:"add.png":)'


def test_encoding_01(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The selected encoding is added to the command."""
    result = _get_result(dialog, attached_page, "accept.png", 1, False, False)

    assert result == '(:include Attach:"accept.png" encoding="utf-16":)'


def test_encoding_02(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The mac_cyrillic encoding is added to the command."""
    result = _get_result(dialog, attached_page, "accept.png", 6, False, False)

    assert result == '(:include Attach:"accept.png" encoding="mac_cyrillic":)'


def test_encoding_04(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """An invalid encoding index is ignored."""
    result = _get_result(dialog, attached_page, "accept.png", 600, False, False)

    assert result == '(:include Attach:"accept.png":)'


def test_escape_html_01(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The htmlescape flag is added to the command."""
    result = _get_result(dialog, attached_page, "accept.png", 0, True, False)

    assert result == '(:include Attach:"accept.png" htmlescape:)'


def test_escape_html_02(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The htmlescape flag is added after the encoding."""
    result = _get_result(dialog, attached_page, "accept.png", 1, True, False)

    assert result == '(:include Attach:"accept.png" encoding="utf-16" htmlescape:)'


def test_wikiparse_01(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The wikiparse flag is added to the command."""
    result = _get_result(dialog, attached_page, "accept.png", 0, False, True)

    assert result == '(:include Attach:"accept.png" wikiparse:)'


def test_wikiparse_02(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """The wikiparse flag is added after the encoding."""
    result = _get_result(dialog, attached_page, "accept.png", 1, False, True)

    assert result == '(:include Attach:"accept.png" encoding="utf-16" wikiparse:)'


def test_wikiparse_escapehtml(dialog: IncludeDialog, attached_page: WikiPage) -> None:
    """Both flags are added after the encoding."""
    result = _get_result(dialog, attached_page, "accept.png", 1, True, True)

    assert (
        result
        == '(:include Attach:"accept.png" encoding="utf-16" htmlescape wikiparse:)'
    )
