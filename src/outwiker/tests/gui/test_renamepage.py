"""Tests for renaming pages through the application interface."""

from collections.abc import Iterator
from os.path import basename
from pathlib import Path

import pytest

from outwiker.api.app.tree import renamePage
from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot(tmp_path: Path) -> WikiDocument:
    """Wiki with the pages used in the renaming tests."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot, "Страница 4", [])

    return wikiroot


@pytest.fixture(autouse=True)
def _clean_gui_state(main_window: MainWindow) -> Iterator[None]:
    """
    Reset the queued dialogs and the toaster before each test.

    The main window is shared between the tests of the module, so the state
    left by a test must not leak into the next one.
    """
    Tester.dialogTester.clear()
    main_window.toaster.counter.clear()

    yield

    Tester.dialogTester.clear()


def test_rename_simple(wikiroot: WikiDocument):
    page = wikiroot["Страница 1"]
    renamePage(page, "Новое имя")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["Новое имя"] is not None
    assert page.display_title == "Новое имя"
    assert page.alias is None


def test_rename_simple_spaces(wikiroot: WikiDocument):
    page = wikiroot["Страница 1"]
    renamePage(page, "   Новое имя   ")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["Новое имя"] is not None
    assert page.display_title == "Новое имя"
    assert page.alias is None


def test_rename_special_chars(wikiroot: WikiDocument):
    page = wikiroot["Страница 1"]
    renamePage(page, 'Тест ><|?*:"\\/#% проверка')

    assert wikiroot["Страница 1"] is None
    assert wikiroot["Тест ___________ проверка"] is not None
    assert page.display_title == 'Тест ><|?*:"\\/#% проверка'
    assert page.alias == 'Тест ><|?*:"\\/#% проверка'


def test_rename_duplicate_01(wikiroot: WikiDocument):
    renamePage(wikiroot["Страница 2"], "Страница 1")

    assert wikiroot["Страница 2"] is None
    assert wikiroot["Страница 1 (1)"] is not None
    assert wikiroot["Страница 1 (1)"].alias == "Страница 1"
    assert wikiroot["Страница 1 (1)"].display_title == "Страница 1"


def test_rename_duplicate_02(wikiroot: WikiDocument):
    renamePage(wikiroot["Страница 2"], "Страница 1")
    renamePage(wikiroot["Страница 4"], "Страница 1")

    assert wikiroot["Страница 2"] is None
    assert wikiroot["Страница 1 (1)"] is not None
    assert wikiroot["Страница 1 (1)"].alias == "Страница 1"
    assert wikiroot["Страница 1 (1)"].display_title == "Страница 1"

    assert wikiroot["Страница 4"] is None
    assert wikiroot["Страница 1 (2)"] is not None
    assert wikiroot["Страница 1 (2)"].alias == "Страница 1"
    assert wikiroot["Страница 1 (2)"].display_title == "Страница 1"


def test_alias(wikiroot: WikiDocument):
    wikiroot["Страница 1"].alias = "Бла-бла-бла"
    renamePage(wikiroot["Страница 1"], "Викистраница")

    assert wikiroot["Викистраница"] is not None
    assert wikiroot["Викистраница"].alias is None
    assert wikiroot["Викистраница"].title == "Викистраница"
    assert wikiroot["Викистраница"].display_title == "Викистраница"


def test_some_name(wikiroot: WikiDocument):
    page = wikiroot["Страница 1"]
    renamePage(page, "Страница 1")

    assert wikiroot["Страница 1"] is not None
    assert page.display_title == "Страница 1"
    assert page.alias is None


def test_some_name_spaces(wikiroot: WikiDocument):
    page = wikiroot["Страница 1"]
    renamePage(page, "    Страница 1    ")

    assert wikiroot["Страница 1"] is not None
    assert page.display_title == "Страница 1"
    assert page.alias is None


def test_command_02(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "Страница 2")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["Страница 2"] is not None
    assert wikiroot["Страница 2 (1)"] is not None


def test_command_03(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "safsd/Абырвалг")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["safsd_Абырвалг"] is not None


def test_command_04(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["(1)"] is not None


def test_command_05(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "    \t\n")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["(1)"] is not None


def test_command_begins_underlines_01(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "__asdasdf")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["--asdasdf"] is not None
    assert wikiroot["--asdasdf"].alias == "__asdasdf"


def test_command_begins_underlines_02(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "##asdasdf")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["--asdasdf"] is not None
    assert wikiroot["--asdasdf"].alias == "##asdasdf"


def test_command_07_readonly(wikiroot: WikiDocument, main_window: MainWindow):
    wikiroot["Страница 1"].readonly = True

    renamePage(wikiroot["Страница 1"], "Абырвалг")

    assert wikiroot["Страница 1"] is not None
    assert wikiroot["Абырвалг"] is None
    assert main_window.toaster.counter.showErrorCount == 1


def test_command_double_dots(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "..")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == ".."


def test_command_dots(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "...")

    assert wikiroot["Страница 1"] is None
    assert wikiroot["..."] is not None
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == "..."


def test_command_09(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "..\\")

    assert wikiroot["Страница 1"] is None
    assert wikiroot[".._"] is not None


def test_command_10(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "../sadfasdf")

    assert wikiroot["Страница 1"] is None
    assert wikiroot[".._sadfasdf"] is not None


def test_command_11(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 1"], "..\\Абырвалг")

    assert wikiroot["Страница 1"] is None
    assert wikiroot[".._Абырвалг"] is not None


def test_command_12(wikiroot: WikiDocument):
    renamePage(wikiroot["Страница 2/Страница 3"], "Абырвалг")

    assert wikiroot["Страница 2/Страница 3"] is None
    assert wikiroot["Страница 2"] is not None
    assert wikiroot["Страница 2/Абырвалг"] is not None


def test_command_13(wikiroot: WikiDocument):
    Tester.dialogTester.appendError()
    renamePage(wikiroot["Страница 2/Страница 3"], "..")

    assert wikiroot["Страница 2/Страница 3"] is None
    assert wikiroot[".."] is None


def test_command_14_root(wikiroot: WikiDocument, main_window: MainWindow):
    renamePage(wikiroot, "Абырвалг")

    assert Tester.dialogTester.count == 0
    assert wikiroot.title == basename(wikiroot.path)
    assert main_window.toaster.counter.showErrorCount == 1
