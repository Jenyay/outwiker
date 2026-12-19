"""Tests for the page dialogs (create page and rename page)."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.dialogs.pagedialog import createPageWithDialog, editPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot_with_pages(wikiroot_opened: WikiDocument) -> Iterator[WikiDocument]:
    parent_page = TextPageFactory().create(wikiroot_opened, "parent_page", [])
    TextPageFactory().create(parent_page, "page axx", [])
    TextPageFactory().create(parent_page, "page bxx", [])
    TextPageFactory().create(parent_page, "page cxx", [])
    yield wikiroot_opened


def _set_title_func(dialog, title: str):
    dialog.getPanel(0).pageTitle = title
    return wx.ID_OK


def _set_title_order_func(dialog, title: str, order: int):
    panel = dialog.getPanel(0)
    panel.pageTitle = title
    panel.order = order
    return wx.ID_OK


def test_normal_root(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A new page is created in the root of the wiki."""
    Tester.dialogTester.append(_set_title_func, "Новая страница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["Новая страница"] is not None


def test_normal_child(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A new page is created inside an existing page."""
    Tester.dialogTester.append(_set_title_func, "Новая страница")
    Tester.dialogTester.appendError()

    parent = TextPageFactory().create(wikiroot_opened, "Викистраница", [])

    createPageWithDialog(main_window, parent, application)

    assert len(parent) == 1
    assert parent["Новая страница"] is not None


def test_duplicate_01(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A duplicate page is created with an index in the title."""
    TextPageFactory().create(wikiroot_opened, "Викистраница", [])

    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 2
    assert wikiroot_opened["Викистраница"] is not None

    assert wikiroot_opened["Викистраница (1)"] is not None
    assert wikiroot_opened["Викистраница (1)"].alias == "Викистраница"


def test_duplicate_02(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The index of the duplicate page is increased on each creation."""
    TextPageFactory().create(wikiroot_opened, "Викистраница", [])

    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 3
    assert wikiroot_opened["Викистраница"] is not None

    assert wikiroot_opened["Викистраница (1)"] is not None
    assert wikiroot_opened["Викистраница (1)"].alias == "Викистраница"

    assert wikiroot_opened["Викистраница (2)"] is not None
    assert wikiroot_opened["Викистраница (2)"].alias == "Викистраница"


def test_duplicate_03(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A duplicate page of a page with an invalid title is created with the next index."""
    TextPageFactory().create(wikiroot_opened, "(1)", [])

    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 2
    assert wikiroot_opened["(2)"] is not None

    assert wikiroot_opened["(2)"].alias == "."


def test_space(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the title are removed."""
    Tester.dialogTester.append(_set_title_func, "  Новая страница  ")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["Новая страница"] is not None
    assert wikiroot_opened["Новая страница"].alias is None


def test_invalid_chars_01(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Invalid characters in the title are replaced with underscores."""
    Tester.dialogTester.append(_set_title_func, "Страница1 / Страница2")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["Страница1 _ Страница2"] is not None
    assert wikiroot_opened["Страница1 _ Страница2"].alias == "Страница1 / Страница2"


def test_double_dots(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of two dots is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, "..")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["(1)"] is not None
    assert wikiroot_opened["(1)"].alias == ".."


def test_dot(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of a single dot is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["(1)"] is not None
    assert wikiroot_opened["(1)"].alias == "."


def test_dots_01(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title consisting of three dots is replaced with (1)."""
    Tester.dialogTester.append(_set_title_func, "...")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["(1)"] is not None
    assert wikiroot_opened["(1)"].alias == "..."


def test_dots_02(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The title with a slash is split into the title and alias parts."""
    Tester.dialogTester.append(_set_title_func, "../.")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["..__"] is not None
    assert wikiroot_opened["..__"].alias == "../."


def test_double_underline(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The leading double underscore is replaced with two dashes."""
    Tester.dialogTester.append(_set_title_func, "__attach")
    Tester.dialogTester.appendError()
    createPageWithDialog(main_window, wikiroot_opened, application)

    assert len(wikiroot_opened) == 1
    assert wikiroot_opened["--attach"] is not None
    assert wikiroot_opened["--attach"].alias == "__attach"


def test_rename_simple(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed in the wiki."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "Новое имя")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Новое имя"
    assert page.display_title == "Новое имя"
    assert wikiroot_opened["Новое имя"] is not None
    assert wikiroot_opened["Новое имя"].alias is None


def test_rename_simple_spaces(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the new title are removed."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "    Новое имя    ")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Новое имя"
    assert page.display_title == "Новое имя"
    assert wikiroot_opened["Новое имя"] is not None
    assert wikiroot_opened["Новое имя"].alias is None


def test_rename_some_name(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to its current title."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Викистраница"
    assert page.display_title == "Викистраница"
    assert wikiroot_opened["Викистраница"] is not None
    assert wikiroot_opened["Викистраница"].alias is None


def test_rename_some_name_spaces(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Spaces around the current title are removed on rename."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "   Викистраница   ")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Викистраница"
    assert page.display_title == "Викистраница"
    assert wikiroot_opened["Викистраница"] is not None
    assert wikiroot_opened["Викистраница"].alias is None


def test_rename_special_chars(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Invalid characters in the new title are replaced with underscores."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, 'Тест ><|?*:"\\/#% проверка')
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert page.title == "Тест ___________ проверка"
    assert page.display_title == 'Тест ><|?*:"\\/#% проверка'
    assert page.alias == 'Тест ><|?*:"\\/#% проверка'
    assert wikiroot_opened["Тест ___________ проверка"] is not None


def test_rename_duplicate_01(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A renamed page is created with an index if the title is taken."""
    TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    page2 = TextPageFactory().create(wikiroot_opened, "Викистраница - 2", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page2, application)

    assert page2.title == "Викистраница (1)"
    assert page2.alias == "Викистраница"
    assert page2.display_title == "Викистраница"
    assert wikiroot_opened["Викистраница (1)"] is not None


def test_rename_duplicate_02(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The index of the renamed page is increased on each duplicate."""
    TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    TextPageFactory().create(wikiroot_opened, "Викистраница (1)", [])

    page3 = TextPageFactory().create(wikiroot_opened, "Викистраница - 3", [])
    Tester.dialogTester.append(_set_title_func, "Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page3, application)

    assert page3.title == "Викистраница (2)"
    assert page3.alias == "Викистраница"
    assert page3.display_title == "Викистраница"
    assert wikiroot_opened["Викистраница (2)"] is not None


def test_rename_begin_underlines(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The leading double underscore in the new title is replaced with two dashes."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "__Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot_opened["Викистраница"] is None
    assert page.title == "--Викистраница"
    assert page.display_title == "__Викистраница"
    assert wikiroot_opened["--Викистраница"] is not None
    assert wikiroot_opened["--Викистраница"].alias == "__Викистраница"


def test_rename_begin_special_chars_underlines(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """Special characters before the leading double underscore are kept."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "##Викистраница")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot_opened["Викистраница"] is None
    assert page.title == "--Викистраница"
    assert page.display_title == "##Викистраница"
    assert wikiroot_opened["--Викистраница"] is not None
    assert wikiroot_opened["--Викистраница"].alias == "##Викистраница"


def test_rename_dots(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to a title consisting of two dots."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, "..")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot_opened["Викистраница"] is None
    assert page.title == "(1)"
    assert page.display_title == ".."
    assert wikiroot_opened["(1)"] is not None
    assert wikiroot_opened["(1)"].alias == ".."


def test_rename_dot(
    wikiroot_opened: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """A page is renamed to a title consisting of a single dot."""
    page = TextPageFactory().create(wikiroot_opened, "Викистраница", [])
    Tester.dialogTester.append(_set_title_func, ".")
    Tester.dialogTester.appendError()

    editPage(main_window, page, application)

    assert wikiroot_opened["Викистраница"] is None
    assert page.title == "(1)"
    assert page.display_title == "."
    assert wikiroot_opened["(1)"] is not None
    assert wikiroot_opened["(1)"].alias == "."


def test_order_top_child(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added at the top of the siblings."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = parent

    Tester.dialogTester.append(_set_title_order_func, "page new", 0)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 0


def test_order_bottom_child(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added at the end of the siblings."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = parent

    Tester.dialogTester.append(_set_title_order_func, "page new", 1)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 3


def test_order_alphabetical_child(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is inserted alphabetically into the siblings."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = parent

    Tester.dialogTester.append(_set_title_order_func, "page bx", 2)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 1


def test_order_top_sibling(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added at the top of the siblings (selected child page)."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = wikiroot_with_pages["parent_page/page bxx"]

    Tester.dialogTester.append(_set_title_order_func, "page new", 0)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 0


def test_order_bottom_sibling(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added at the end of the siblings (selected child page)."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = wikiroot_with_pages["parent_page/page bxx"]

    Tester.dialogTester.append(_set_title_order_func, "page new", 1)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 3


def test_order_before_current_page(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added before the current page."""
    parent = wikiroot_with_pages["parent_page"]
    page_bxx = parent["page bxx"]
    old_order = page_bxx.order
    application.selectedPage = page_bxx

    Tester.dialogTester.append(_set_title_order_func, "page new", 2)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == old_order


def test_order_after_current_page(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is added after the current page."""
    parent = wikiroot_with_pages["parent_page"]
    page_bxx = parent["page bxx"]
    old_order = page_bxx.order
    application.selectedPage = page_bxx

    Tester.dialogTester.append(_set_title_order_func, "page new", 3)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == old_order + 1


def test_order_alphabetical_sibling(
    wikiroot_with_pages: WikiDocument, main_window: MainWindow, application: Application
) -> None:
    """The new page is inserted alphabetically into the siblings (selected child page)."""
    parent = wikiroot_with_pages["parent_page"]
    application.selectedPage = parent["page bxx"]

    Tester.dialogTester.append(_set_title_order_func, "page bx", 4)
    Tester.dialogTester.appendError()

    page = createPageWithDialog(main_window, parent, application)

    assert page is not None
    assert page.order == 1
