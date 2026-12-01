"""Tests for the page dialogs (create page and rename page)."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.gui.pagedialog import createPageWithDialog, editPage
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wikiroot(application: Application, tmp_path: Path) -> Iterator[WikiDocument]:
    """Wiki in a temporary directory, opened in the application."""
    wikiroot = createNotesTree(tmp_path)
    application.wikiroot = wikiroot
    Tester.dialogTester.clear()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


def _set_title_func(dialog, title):
    dialog.getPanel(0).pageTitle = title
    return wx.ID_OK


def test_normal_root(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A new page is created in the root of the wiki."""
    Tester.dialogTester.append(_set_title_func, "Новая страница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["Новая страница"] is not None


def test_normal_child(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A new page is created inside an existing page."""
    Tester.dialogTester.append(_set_title_func, "Новая страница")
    Tester.dialogTester.appendError()

    parent = WikiPageFactory().create(wikiroot, "Викистраница", [])

    createPageWithDialog(main_window, parent, application)

    assert len(parent) == 1
    assert parent["Новая страница"] is not None


def test_duplicate_01(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A duplicate page is created with an index in the title."""
    WikiPageFactory().create(wikiroot, "Викистраница", [])

    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 2
    assert wikiroot["Викистраница"] is not None

    assert wikiroot["Викистраница (1)"] is not None
    assert wikiroot["Викистраница (1)"].alias == "Викистраница"


def test_duplicate_02(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The index of the duplicate page is increased on each creation."""
    WikiPageFactory().create(wikiroot, "Викистраница", [])

    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 3
    assert wikiroot["Викистраница"] is not None

    assert wikiroot["Викистраница (1)"] is not None
    assert wikiroot["Викистраница (1)"].alias == "Викистраница"

    assert wikiroot["Викистраница (2)"] is not None
    assert wikiroot["Викистраница (2)"].alias == "Викистраница"


def test_duplicate_03(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A duplicate page of a page with an invalid title is created with the next index."""
    WikiPageFactory().create(wikiroot, "(1)", [])

    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 2
    assert wikiroot["(2)"] is not None

    assert wikiroot["(2)"].alias == "."


def test_space(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the title are removed."""
    Tester.dialogTester.append(_set_title_func, "  Новая страница  ")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["Новая страница"] is not None
    assert wikiroot["Новая страница"].alias is None


def test_invalid_chars_01(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Invalid characters in the title are replaced with underscores."""
    Tester.dialogTester.append(_set_title_func, "Страница1 / Страница2")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["Страница1 _ Страница2"] is not None
    assert wikiroot["Страница1 _ Страница2"].alias == "Страница1 / Страница2"


def test_double_dots(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of two dots is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, "..")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == ".."


def test_dot(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of a single dot is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == "."


def test_dots_01(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of three dots is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, "...")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == "..."


def test_dots_02(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title with a slash is split into the title and alias parts."""
    Tester.dialogTester.append(_set_title_func, "../.")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["..__"] is not None
    assert wikiroot["..__"].alias == "../."


def test_double_underline(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The leading double underscore is replaced with two dashes."""
    Tester.dialogTester.append(_set_title_func, "__attach")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot, application)

    assert len(wikiroot) == 1
    assert wikiroot["--attach"] is not None
    assert wikiroot["--attach"].alias == "__attach"


def test_rename_simple(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed in the wiki."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "Новое имя")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Новое имя"
    assert page.display_title == "Новое имя"
    assert wikiroot["Новое имя"] is not None
    assert wikiroot["Новое имя"].alias is None


def test_rename_simple_spaces(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the new title are removed."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "    Новое имя    ")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Новое имя"
    assert page.display_title == "Новое имя"
    assert wikiroot["Новое имя"] is not None
    assert wikiroot["Новое имя"].alias is None


def test_rename_some_name(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to its current title."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Викистраница"
    assert page.display_title == "Викистраница"
    assert wikiroot["Викистраница"] is not None
    assert wikiroot["Викистраница"].alias is None


def test_rename_some_name_spaces(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the current title are removed on rename."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "   Викистраница   ")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Викистраница"
    assert page.display_title == "Викистраница"
    assert wikiroot["Викистраница"] is not None
    assert wikiroot["Викистраница"].alias is None


def test_rename_special_chars(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Invalid characters in the new title are replaced with underscores."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, 'Тест ><|?*:"\\/#% проверка')
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Тест ___________ проверка"
    assert page.display_title == 'Тест ><|?*:"\\/#% проверка'
    assert page.alias == 'Тест ><|?*:"\\/#% проверка'
    assert wikiroot["Тест ___________ проверка"] is not None


def test_rename_duplicate_01(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A renamed page is created with an index if the title is taken."""
    WikiPageFactory().create(wikiroot, "Викистраница", [])
    page2 = WikiPageFactory().create(wikiroot, "Викистраница - 2", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page2, application)

    assert page2.title == "Викистраница (1)"
    assert page2.alias == "Викистраница"
    assert page2.display_title == "Викистраница"
    assert wikiroot["Викистраница (1)"] is not None


def test_rename_duplicate_02(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The index of the renamed page is increased on each duplicate."""
    WikiPageFactory().create(wikiroot, "Викистраница", [])
    WikiPageFactory().create(wikiroot, "Викистраница (1)", [])

    page3 = WikiPageFactory().create(wikiroot, "Викистраница - 3", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page3, application)

    assert page3.title == "Викистраница (2)"
    assert page3.alias == "Викистраница"
    assert page3.display_title == "Викистраница"
    assert wikiroot["Викистраница (2)"] is not None


def test_rename_begin_underlines(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The leading double underscore in the new title is replaced with two dashes."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "__Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot["Викистраница"] is None
    assert page.title == "--Викистраница"
    assert page.display_title == "__Викистраница"
    assert wikiroot["--Викистраница"] is not None
    assert wikiroot["--Викистраница"].alias == "__Викистраница"


def test_rename_begin_special_chars_underlines(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Special characters before the leading double underscore are kept."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "##Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot["Викистраница"] is None
    assert page.title == "--Викистраница"
    assert page.display_title == "##Викистраница"
    assert wikiroot["--Викистраница"] is not None
    assert wikiroot["--Викистраница"].alias == "##Викистраница"


def test_rename_dots(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to a title consisting of two dots."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "..")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot["Викистраница"] is None
    assert page.title == "(1)"
    assert page.display_title == ".."
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == ".."


def test_rename_dot(
    wikiroot: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to a title consisting of a single dot."""
    page = WikiPageFactory().create(wikiroot, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot["Викистраница"] is None
    assert page.title == "(1)"
    assert page.display_title == "."
    assert wikiroot["(1)"] is not None
    assert wikiroot["(1)"].alias == "."
