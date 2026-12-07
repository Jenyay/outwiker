"""Tests for the HTML table dialog controller."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tabledialog import TableDialog
from outwiker.gui.tester import Tester
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.html.tabledialogcontroller import TableDialogController


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """Wiki with an HTML page and the default table columns count."""
    config = GeneralGuiConfig(application.config)
    config.tableColsCount.remove_option()
    HtmlPageFactory().create(wikiroot, "Страница 1", [])

    yield wikiroot

    Tester.dialogTester.clear()


def test_default(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The dialog returns a table with a single cell by default."""
    dlg = TableDialog(main_window)
    Tester.dialogTester.appendOk()

    controller = TableDialogController(dlg, application.config)
    controller.showDialog()

    result = controller.getResult()

    validResult = """<table border="1">
<tr>
<td></td>
</tr>
</table>"""

    assert result == validResult


def test_cells(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The dialog creates the requested number of cells."""
    dlg = TableDialog(main_window)
    controller = TableDialogController(dlg, application.config)

    dlg.colsCount = 5
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """<table border="1">
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
</table>"""

    assert result == validResult


def test_rows_cells(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The dialog creates the requested number of rows and cells."""
    dlg = TableDialog(main_window)
    controller = TableDialogController(dlg, application.config)

    dlg.colsCount = 5
    dlg.rowsCount = 3
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """<table border="1">
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
</table>"""

    assert result == validResult


def test_border_01(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The border width from the dialog is used in the result."""
    dlg = TableDialog(main_window)
    controller = TableDialogController(dlg, application.config)
    Tester.dialogTester.appendOk()

    dlg.borderWidth = 10
    controller.showDialog()

    result = controller.getResult()

    validResult = """<table border="10">
<tr>
<td></td>
</tr>
</table>"""

    assert result == validResult


def test_border_02(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """A zero border width removes the border attribute."""
    dlg = TableDialog(main_window)
    controller = TableDialogController(dlg, application.config)
    Tester.dialogTester.appendOk()

    dlg.borderWidth = 0
    controller.showDialog()

    result = controller.getResult()

    validResult = """<table>
<tr>
<td></td>
</tr>
</table>"""

    assert result == validResult


def test_cols_count(
    main_window: MainWindow, application: Application, wiki: WikiDocument
):
    """The columns count is saved in the configuration."""
    dlg = TableDialog(main_window)
    Tester.dialogTester.appendOk()

    controller = TableDialogController(dlg, application.config)
    dlg.colsCount = 10
    controller.showDialog()

    dlg2 = TableDialog(main_window)
    controller2 = TableDialogController(dlg2, application.config)

    assert dlg2.colsCount == 10

    Tester.dialogTester.appendOk()
    controller2.showDialog()


def test_hcells(main_window: MainWindow, application: Application, wiki: WikiDocument):
    """The header cells are created in the first row."""
    dlg = TableDialog(main_window)
    controller = TableDialogController(dlg, application.config)

    dlg.colsCount = 5
    dlg.rowsCount = 3
    dlg.headerCells = True
    Tester.dialogTester.appendOk()

    controller.showDialog()

    result = controller.getResult()

    validResult = """<table border="1">
<tr>
<th></th>
<th></th>
<th></th>
<th></th>
<th></th>
</tr>
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
<tr>
<td></td>
<td></td>
<td></td>
<td></td>
<td></td>
</tr>
</table>"""

    assert result == validResult
