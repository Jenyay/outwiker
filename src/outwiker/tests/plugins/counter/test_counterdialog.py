"""Tests for the dialog inserting the (:counter:) command of the Counter plugin."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, WikiPage, createNotesTree
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(scope="module")
def dialog_class(plugin_loader: PluginsLoader) -> Any:
    """Class of the dialog (importable only after loading the plugin)."""
    from counter.insertdialog import InsertDialog

    return InsertDialog


@pytest.fixture(scope="module")
def controller_class(plugin_loader: PluginsLoader) -> Any:
    """Controller of the dialog (importable only after loading the plugin)."""
    from counter.insertdialogcontroller import InsertDialogController

    return InsertDialogController


@pytest.fixture
def wikiroot(tmp_path: Path) -> WikiDocument:
    """
    Empty wiki.

    The common fixture creates text pages, but these tests need a wiki page,
    so it is created by the test_page fixture.
    """
    return createNotesTree(tmp_path)


@pytest.fixture
def test_page(wikiroot: WikiDocument) -> WikiPage:
    """Wiki page whose content is scanned for the already used counters."""
    return WikiPageFactory().create(wikiroot, "Страница 1", [])


@pytest.fixture
def dialog(dialog_class: Any, empty_window: wx.Frame) -> Iterator[Any]:
    """Dialog of the plugin, the OK button is pressed when it is shown."""
    dlg = dialog_class(empty_window)

    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield dlg

    dlg.Destroy()
    Tester.dialogTester.clear()


@pytest.fixture
def controller(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> Any:
    """Controller of the dialog, it fills the list of the existing counters."""
    return controller_class(dialog, application, test_page)


def _show_dialog(controller: Any) -> str:
    """Press OK in the dialog and return the command for the page."""
    controller.showDialog()
    return controller.getCommandString()


def test_default(controller: Any, dialog: Any) -> None:
    """The default parameters produce the command without parameters."""
    result = controller.showDialog()
    text = controller.getCommandString()

    assert result == wx.ID_OK
    assert dialog.counterName == ""
    assert dialog.parentName == ""
    assert dialog.separator == "."
    assert dialog.reset is False
    assert dialog.start == 1
    assert dialog.step == 1
    assert dialog.hide is False
    assert dialog.countersList == [""]

    assert text == "(:counter:)"


def test_destroy(application: Application) -> None:
    """The plugin is unloaded without errors after the wiki is closed."""
    loader = PluginsLoader(application)
    loader.load(["plugins/counter"])

    application.wikiroot = None
    loader.clear()


def test_set_empty_name_01(controller: Any, dialog: Any) -> None:
    """The empty counter name is not added to the command."""
    dialog.counterName = ""

    assert _show_dialog(controller) == "(:counter:)"


def test_set_empty_name_02(controller: Any, dialog: Any) -> None:
    """The name of the white spaces is not added to the command."""
    dialog.counterName = "    "

    assert _show_dialog(controller) == "(:counter:)"


def test_set_name(controller: Any, dialog: Any) -> None:
    """The counter name is added to the command."""
    dialog.counterName = "Имя счетчика"

    assert _show_dialog(controller) == '(:counter name="Имя счетчика":)'


def test_set_parent_empty_name_01(controller: Any, dialog: Any) -> None:
    """The empty parent name is not added to the command."""
    dialog.parentName = ""

    assert _show_dialog(controller) == "(:counter:)"


def test_set_parent_empty_name_02(controller: Any, dialog: Any) -> None:
    """The parent name of the white spaces is not added to the command."""
    dialog.parentName = "     "

    assert _show_dialog(controller) == "(:counter:)"


def test_set_parent_name(controller: Any, dialog: Any) -> None:
    """The parent counter name is added to the command."""
    dialog.parentName = "Имя счетчика"

    assert _show_dialog(controller) == '(:counter parent="Имя счетчика":)'


def test_set_separator_default(controller: Any, dialog: Any) -> None:
    """The default separator is not added to the command."""
    dialog.separator = "."

    assert _show_dialog(controller) == "(:counter:)"


def test_set_separator_without_parent(controller: Any, dialog: Any) -> None:
    """The separator is not added without the parent counter."""
    dialog.separator = ":"

    assert _show_dialog(controller) == "(:counter:)"


def test_set_separator_with_parent_01(controller: Any, dialog: Any) -> None:
    """The separator different from the default is added to the command."""
    dialog.separator = ":"
    dialog.parentName = "Родительский счетчик"

    assert _show_dialog(controller) == (
        '(:counter parent="Родительский счетчик" separator=":":)'
    )


def test_not_reset_01(controller: Any, dialog: Any) -> None:
    """The starting value is not added without the reset flag."""
    dialog.reset = False
    dialog.start = 0

    assert _show_dialog(controller) == "(:counter:)"


def test_not_reset_02(controller: Any, dialog: Any) -> None:
    """The starting value is not added without the reset flag."""
    dialog.reset = False
    dialog.start = 100

    assert _show_dialog(controller) == "(:counter:)"


def test_reset_01(controller: Any, dialog: Any) -> None:
    """The zero starting value is added with the reset flag."""
    dialog.reset = True
    dialog.start = 0

    assert _show_dialog(controller) == "(:counter start=0:)"


def test_reset_02(controller: Any, dialog: Any) -> None:
    """The negative starting value is added with the reset flag."""
    dialog.reset = True
    dialog.start = -10

    assert _show_dialog(controller) == "(:counter start=-10:)"


def test_reset_03(controller: Any, dialog: Any) -> None:
    """The starting value equal to one is added with the reset flag."""
    dialog.reset = True
    dialog.start = 1

    assert _show_dialog(controller) == "(:counter start=1:)"


def test_reset_04(controller: Any, dialog: Any) -> None:
    """The starting value greater than one is added with the reset flag."""
    dialog.reset = True
    dialog.start = 10

    assert _show_dialog(controller) == "(:counter start=10:)"


def test_step_01(controller: Any, dialog: Any) -> None:
    """The default step is not added to the command."""
    dialog.step = 1

    assert _show_dialog(controller) == "(:counter:)"


def test_step_02(controller: Any, dialog: Any) -> None:
    """The zero step is added to the command."""
    dialog.step = 0

    assert _show_dialog(controller) == "(:counter step=0:)"


def test_step_03(controller: Any, dialog: Any) -> None:
    """The negative step is added to the command."""
    dialog.step = -10

    assert _show_dialog(controller) == "(:counter step=-10:)"


def test_step_04(controller: Any, dialog: Any) -> None:
    """The step different from the default is added to the command."""
    dialog.step = 10

    assert _show_dialog(controller) == "(:counter step=10:)"


def test_hide_01(controller: Any, dialog: Any) -> None:
    """The hiding flag is not added when the counter is visible."""
    dialog.hide = False

    assert _show_dialog(controller) == "(:counter:)"


def test_hide_02(controller: Any, dialog: Any) -> None:
    """The hiding flag is added when the counter is hidden."""
    dialog.hide = True

    assert _show_dialog(controller) == "(:counter hide:)"


def test_counters_list_01(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The list of counters contains only the empty name for a page without counters."""
    test_page.content = "(:counter:)"

    controller_class(dialog, application, test_page)

    assert dialog.countersList == [""]


def test_counters_list_02(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The counter name from the page content is added to the list."""
    test_page.content = '(:counter name="Счетчик":)'

    controller_class(dialog, application, test_page)

    assert dialog.countersList == ["", "Счетчик"]


def test_counters_list_03(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The names are not duplicated in the list of counters."""
    test_page.content = '(:counter name="Счетчик":)(:counter name="Счетчик":)'

    controller_class(dialog, application, test_page)

    assert dialog.countersList == ["", "Счетчик"]


def test_counters_list_04(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The names are sorted and stripped of the white spaces."""
    test_page.content = '(:counter name="Счетчик":)(:counter name="Абырвалг   ":)'

    controller_class(dialog, application, test_page)

    assert dialog.countersList == ["", "Абырвалг", "Счетчик"]


def test_counters_list_05(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The names in the single quotes and the empty names are handled."""
    test_page.content = (
        '(:counter name="Счетчик":)(:counter name=\'Абырвалг\':)(:counter name="":)'
    )

    controller_class(dialog, application, test_page)

    assert dialog.countersList == ["", "Абырвалг", "Счетчик"]


def test_counters_list_06(
    controller_class: Any, dialog: Any, application: Application, test_page: WikiPage
) -> None:
    """The names without quotes and the empty names are handled."""
    test_page.content = (
        '(:counter name="Счетчик":)(:counter name=Абырвалг:)(:counter name="":)'
    )

    controller_class(dialog, application, test_page)

    assert dialog.countersList == ["", "Абырвалг", "Счетчик"]
