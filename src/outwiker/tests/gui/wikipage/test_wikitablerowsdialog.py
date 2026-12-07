"""Tests for the wiki table rows dialog controller."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tablerowsdialog import TableRowsDialog
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.tabledialogcontroller import TableRowsDialogController
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """Wiki with a wiki page and the default table columns count."""
    config = GeneralGuiConfig(application.config)
    config.tableColsCount.remove_option()
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    yield wikiroot

    Tester.dialogTester.clear()


def test_default(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The dialog returns a row with a single cell by default."""
    suffix = ""
    dlg = TableRowsDialog(main_window)
    Tester.dialogTester.appendOk()

    controller = TableRowsDialogController(dlg, suffix, application.config)
    controller.showDialog()

    result = controller.getResult()

    validResult = """(:row:)
(:cell:)"""

    assert result == validResult


def test_default_suffix(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The suffix is added to the row tags."""
    suffix = "20"
    dlg = TableRowsDialog(main_window)
    Tester.dialogTester.appendOk()

    controller = TableRowsDialogController(dlg, suffix, application.config)
    controller.showDialog()

    result = controller.getResult()

    validResult = """(:row20:)
(:cell20:)"""

    assert result == validResult


def test_cells(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The dialog creates the requested number of cells."""
    suffix = ""
    dlg = TableRowsDialog(main_window)
    controller = TableRowsDialogController(dlg, suffix, application.config)

    dlg.colsCount = 5
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)"""

    assert result == validResult


def test_rows_cells(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The dialog creates the requested number of rows and cells."""
    suffix = ""
    dlg = TableRowsDialog(main_window)
    controller = TableRowsDialogController(dlg, suffix, application.config)

    dlg.colsCount = 5
    dlg.rowsCount = 3
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)"""

    assert result == validResult


def test_cols_count(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The columns count is saved in the configuration."""
    suffix = ""
    dlg = TableRowsDialog(main_window)
    Tester.dialogTester.appendOk()

    controller = TableRowsDialogController(dlg, suffix, application.config)
    dlg.colsCount = 10
    controller.showDialog()

    dlg2 = TableRowsDialog(main_window)
    controller2 = TableRowsDialogController(dlg2, suffix, application.config)

    assert dlg2.colsCount == 10

    Tester.dialogTester.appendOk()
    controller2.showDialog()


def test_hcells(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The header cells are created in the first row."""
    suffix = ""
    dlg = TableRowsDialog(main_window)
    controller = TableRowsDialogController(dlg, suffix, application.config)

    dlg.colsCount = 5
    dlg.rowsCount = 3
    dlg.headerCells = True
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """(:row:)
(:hcell:)
(:hcell:)
(:hcell:)
(:hcell:)
(:hcell:)
(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:row:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)
(:cell:)"""

    assert result == validResult
