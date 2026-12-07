"""Tests for the table actions of the HTML page."""

from collections.abc import Iterator

import pytest

from outwiker.actions.polyactionsid import (
    TABLE_CELL_STR_ID,
    TABLE_ROW_STR_ID,
    TABLE_STR_ID,
)
from outwiker.api.core.tree import WikiDocument
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.gui.texteditor import TextEditor
from outwiker.pages.html.htmlpage import HtmlPageFactory


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with a single HTML page opened in the application.

    The table columns count is reset to the default. The application state is
    reset on teardown.
    """
    config = GeneralGuiConfig(application.config)
    config.tableColsCount.remove_option()

    page = HtmlPageFactory().create(wikiroot, "Страница 1", [])
    application.wikiroot = wikiroot
    application.selectedPage = page

    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


def _get_code_editor(application: Application) -> TextEditor:
    return application.mainWindow.pagePanel.pageView.codeEditor


def test_insert_table_01(application: Application, wiki: WikiDocument):
    """Insert a table into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """<table border="1">
<tr>
<td></td>
</tr>
</table>"""

    assert editor.GetText() == validResult


def test_insert_row_01(application: Application, wiki: WikiDocument):
    """Insert a row into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """<tr>
<td></td>
</tr>"""

    assert editor.GetText() == validResult


def test_insert_cell_01(application: Application, wiki: WikiDocument):
    """Insert a cell into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_CELL_STR_ID).run(None)

    validResult = """<td></td>"""

    assert editor.GetText() == validResult
