"""Tests for the table actions of the wiki page."""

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
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wiki(
        application: Application, ow_application: OutWikerApplication, wikiroot: WikiDocument
) -> Iterator[WikiDocument]:
    """
    Wiki with a single page opened in the application.

    The table cell count is reset to the default. The application state is
    reset on teardown.
    """
    config = GeneralGuiConfig(application.config)
    config.tableColsCount.remove_option()

    page = WikiPageFactory().create(wikiroot, "Страница 1", [])

    application.wikiroot = wikiroot
    application.selectedPage = page

    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


def _get_code_editor(application: Application):
    return application.mainWindow.pagePanel.pageView.codeEditor


def test_insert_table_01(application: Application, wiki: WikiDocument):
    """Insert a table into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table border="1":)
(:row:)
(:cell:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_table_02(application: Application, wiki: WikiDocument):
    """Insert a nested table inside an existing table."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table:)\n"
    initTextPart2 = "\n(:tableend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table:)
(:table2 border="1":)
(:row2:)
(:cell2:)
(:table2end:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_table_03(application: Application, wiki: WikiDocument):
    """Insert a table into a table with a non-default number in its name."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:table:)
(:table10:)
"""

    initTextPart2 = """
(:table10end:)
(:tableend:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table:)
(:table10:)
(:table11 border="1":)
(:row11:)
(:cell11:)
(:table11end:)
(:table10end:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_table_04(application: Application, wiki: WikiDocument):
    """Insert a table into a table with a numbered name."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:table20:)\n"""
    initTextPart2 = """\n(:table20end:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table20:)
(:table21 border="1":)
(:row21:)
(:cell21:)
(:table21end:)
(:table20end:)"""

    assert editor.GetText() == validResult


def test_insert_table_05(application: Application, wiki: WikiDocument):
    """Insert a table into a table with a non-default name."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:tableqqq:)\n"""
    initTextPart2 = """\n(:tableqqqend:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:tableqqq:)
(:table border="1":)
(:row:)
(:cell:)
(:tableend:)
(:tableqqqend:)"""

    assert editor.GetText() == validResult


def test_insert_table_06(application: Application, wiki: WikiDocument):
    """Insert a table after an existing row in a table."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:table:)
(:row:)
(:cell:)"""

    initTextPart2 = """\n(:tableend:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table:)
(:row:)
(:cell:)(:table2 border="1":)
(:row2:)
(:cell2:)
(:table2end:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_table_07(application: Application, wiki: WikiDocument):
    """Insert a table between two empty tables on separate lines."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:table:)(:tableend:)\n"""
    initTextPart2 = """\n(:table:)(:tableend:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table:)(:tableend:)
(:table border="1":)
(:row:)
(:cell:)
(:tableend:)
(:table:)(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_table_08(application: Application, wiki: WikiDocument):
    """Insert a table between two numbered tables on separate lines."""
    editor = _get_code_editor(application)

    initTextPart1 = """(:table2:)(:table2end:)\n"""
    initTextPart2 = """\n(:table3:)(:table3end:)"""

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_STR_ID).run(None)

    validResult = """(:table2:)(:table2end:)
(:table border="1":)
(:row:)
(:cell:)
(:tableend:)
(:table3:)(:table3end:)"""

    assert editor.GetText() == validResult


def test_insert_row_01(application: Application, wiki: WikiDocument):
    """Insert a row into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """(:row:)
(:cell:)"""

    assert editor.GetText() == validResult


def test_insert_row_02(application: Application, wiki: WikiDocument):
    """Insert a row inside an empty table."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table:)\n"
    initTextPart2 = "\n(:tableend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """(:table:)
(:row:)
(:cell:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_row_03(application: Application, wiki: WikiDocument):
    """Insert a row inside a table with a numbered name."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table2:)\n"
    initTextPart2 = "\n(:table2end:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """(:table2:)
(:row2:)
(:cell2:)
(:table2end:)"""

    assert editor.GetText() == validResult


def test_insert_row_04(application: Application, wiki: WikiDocument):
    """Insert a row inside a table with a non-default name."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:tableqqq:)\n"
    initTextPart2 = "\n(:tableqqqend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """(:tableqqq:)
(:row:)
(:cell:)
(:tableqqqend:)"""

    assert editor.GetText() == validResult


def test_insert_row_05(application: Application, wiki: WikiDocument):
    """Insert a row inside a nested table."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table:)(:table2:)\n"
    initTextPart2 = "\n(:table2end:)(:tableend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_ROW_STR_ID).run(None)

    validResult = """(:table:)(:table2:)
(:row2:)
(:cell2:)
(:table2end:)(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_cell_01(application: Application, wiki: WikiDocument):
    """Insert a cell into an empty editor."""
    editor = _get_code_editor(application)
    application.actionController.getAction(TABLE_CELL_STR_ID).run(None)

    validResult = """(:cell:)"""

    assert editor.GetText() == validResult


def test_insert_cell_02(application: Application, wiki: WikiDocument):
    """Insert a cell inside an empty table."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table:)\n"
    initTextPart2 = "\n(:tableend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_CELL_STR_ID).run(None)

    validResult = """(:table:)
(:cell:)
(:tableend:)"""

    assert editor.GetText() == validResult


def test_insert_cell_03(application: Application, wiki: WikiDocument):
    """Insert a cell inside a nested table."""
    editor = _get_code_editor(application)

    initTextPart1 = "(:table:)(:table2:)\n"
    initTextPart2 = "\n(:table2end:)(:tableend:)"

    editor.SetText(initTextPart1 + initTextPart2)
    editor.SetSelection(len(initTextPart1), len(initTextPart1))

    application.actionController.getAction(TABLE_CELL_STR_ID).run(None)

    validResult = """(:table:)(:table2:)
(:cell2:)
(:table2end:)(:tableend:)"""

    assert editor.GetText() == validResult
