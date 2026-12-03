"""Tests for the bookmarks menu of the main window."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.actions.addbookmark import AddBookmarkAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.defines import MENU_BOOKMARKS
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture(scope="module")
def ow_application(ow_application_factory) -> OutWikerApplication:
    """Main window with the actions GUI enabled."""
    return ow_application_factory(enableActionsGui=True)


@pytest.fixture(autouse=True)
def cleaner(application: Application) -> Iterator[None]:
    yield
    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


@pytest.fixture
def wikiroot_with_pages(
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with a tree of pages.

    It is not connected to the application on purpose; the tests connect it
    themselves. The application state is reset on teardown.
    """
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    yield wikiroot


def _get_item_text(item) -> str:
    """Menu item label without the accelerator characters."""
    return item.GetItemLabel().replace("_", "").replace("&", "")


def test_clear_menu(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The bookmarks menu contains the standard items when no bookmarks are set."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    assert bookmarks_menu is not None
    assert bookmarks_menu.GetMenuItemCount() == 3

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()


def test_add_bookmarks_1_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Adding a page to the bookmarks (by subpath) updates the menu."""
    application.wikiroot = wikiroot_with_pages
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"], subpath=True)

    assert bookmarks_menu.GetMenuItemCount() == 4

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"

    application.bookmarks.remove(wikiroot_with_pages["Страница 1"])
    assert bookmarks_menu.GetMenuItemCount() == 3


def test_add_bookmarks_1_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Adding a page to the bookmarks (by page UID) updates the menu."""
    application.wikiroot = wikiroot_with_pages
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"])

    assert bookmarks_menu.GetMenuItemCount() == 4

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"

    application.bookmarks.remove(wikiroot_with_pages["Страница 1"])
    assert bookmarks_menu.GetMenuItemCount() == 3


def test_add_bookmarks_2_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Adding two pages to the bookmarks (by subpath) updates the menu."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"], subpath=True)
    application.bookmarks.add(
        wikiroot_with_pages["Страница 2/Страница 3"], subpath=True
    )

    assert bookmarks_menu.GetMenuItemCount() == 5

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"

    application.bookmarks.remove(wikiroot_with_pages["Страница 1"])
    assert bookmarks_menu.GetMenuItemCount() == 4

    new_items = bookmarks_menu.GetMenuItems()
    assert not new_items[1].IsSeparator()
    assert new_items[2].IsSeparator()

    assert _get_item_text(new_items[3]) == "Страница 3 [Страница 2]"


def test_add_bookmarks_2_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """Adding two pages to the bookmarks (by page UID) updates the menu."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"])
    application.bookmarks.add(wikiroot_with_pages["Страница 2/Страница 3"])

    assert bookmarks_menu.GetMenuItemCount() == 5

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"

    application.bookmarks.remove(wikiroot_with_pages["Страница 1"])
    assert bookmarks_menu.GetMenuItemCount() == 4

    new_items = bookmarks_menu.GetMenuItems()
    assert not new_items[1].IsSeparator()
    assert new_items[2].IsSeparator()

    assert _get_item_text(new_items[3]) == "Страница 3 [Страница 2]"


def test_title_bookmarks_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The bookmark titles are displayed with the parent page subpath (by subpath)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"], subpath=True)
    application.bookmarks.add(
        wikiroot_with_pages["Страница 2/Страница 3"], subpath=True
    )
    application.bookmarks.add(
        wikiroot_with_pages["Страница 2/Страница 3/Страница 4"], subpath=True
    )

    assert bookmarks_menu.GetMenuItemCount() == 6

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"
    assert _get_item_text(items[5]) == "Страница 4 [Страница 2/Страница 3]"


def test_title_bookmarks_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The bookmark titles are displayed with the parent page subpath (by page UID)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    application.bookmarks.add(wikiroot_with_pages["Страница 1"])
    application.bookmarks.add(wikiroot_with_pages["Страница 2/Страница 3"])
    application.bookmarks.add(wikiroot_with_pages["Страница 2/Страница 3/Страница 4"])

    assert bookmarks_menu.GetMenuItemCount() == 6

    items = bookmarks_menu.GetMenuItems()
    assert not items[1].IsSeparator()
    assert items[2].IsSeparator()

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"
    assert _get_item_text(items[5]) == "Страница 4 [Страница 2/Страница 3]"


def test_loading_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The bookmarks are loaded from the wiki params (by subpath)."""
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    application.bookmarks.add(wikiroot_with_pages["Страница 1"], subpath=True)
    application.bookmarks.add(
        wikiroot_with_pages["Страница 2/Страница 3"], subpath=True
    )
    application.bookmarks.add(
        wikiroot_with_pages["Страница 2/Страница 3/Страница 4"], subpath=True
    )

    application.wikiroot = wikiroot_with_pages

    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]
    items = bookmarks_menu.GetMenuItems()
    assert bookmarks_menu.GetMenuItemCount() == 6

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"
    assert _get_item_text(items[5]) == "Страница 4 [Страница 2/Страница 3]"


def test_loading_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The bookmarks are loaded from the wiki params (by page UID)."""
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    application.bookmarks.add(wikiroot_with_pages["Страница 1"])
    application.bookmarks.add(wikiroot_with_pages["Страница 2/Страница 3"])
    application.bookmarks.add(wikiroot_with_pages["Страница 2/Страница 3/Страница 4"])

    application.wikiroot = wikiroot_with_pages

    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]
    items = bookmarks_menu.GetMenuItems()
    assert bookmarks_menu.GetMenuItemCount() == 6

    assert _get_item_text(items[3]) == "Страница 1"
    assert _get_item_text(items[4]) == "Страница 3 [Страница 2]"
    assert _get_item_text(items[5]) == "Страница 4 [Страница 2/Страница 3]"


def test_add_bookmark_action_1(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The add/remove bookmark action adds and removes the selected page."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)
    application.selectedPage = wikiroot_with_pages["Страница 1"]

    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]
    assert bookmarks_menu.GetMenuItemCount() == 3

    application.actionController.getAction(AddBookmarkAction.stringId).run(None)

    assert bookmarks_menu.GetMenuItemCount() == 4
    assert _get_item_text(bookmarks_menu.GetMenuItems()[3]) == "Страница 1"

    application.actionController.getAction(AddBookmarkAction.stringId).run(None)
    assert bookmarks_menu.GetMenuItemCount() == 3


def test_enable_disable(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The add/remove bookmark item is enabled only when a page is selected."""
    bookmarks_menu = main_window.menuController[MENU_BOOKMARKS]

    assert not bookmarks_menu.GetMenuItems()[1].IsEnabled()

    application.wikiroot = wikiroot_with_pages
    application.selectedPage = None

    assert not bookmarks_menu.GetMenuItems()[1].IsEnabled()

    application.selectedPage = wikiroot_with_pages["Страница 1"]

    assert bookmarks_menu.GetMenuItems()[1].IsEnabled()

    application.selectedPage = None

    assert not bookmarks_menu.GetMenuItems()[1].IsEnabled()


def test_rename_1_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The renamed page stays in the bookmarks (by subpath)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page = wikiroot_with_pages["Страница 1"]
    application.bookmarks.add(page, subpath=True)
    page.title = "Страница 6 new"

    assert application.bookmarks.pageMarked(page)


def test_rename_1_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The renamed page stays in the bookmarks (by page UID)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page = wikiroot_with_pages["Страница 1"]
    application.bookmarks.add(page)
    page.title = "Страница 6 new"

    assert application.bookmarks.pageMarked(page)


def test_rename_2_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The subpages of a renamed page stay in the bookmarks (by subpath)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page2 = wikiroot_with_pages["Страница 2"]
    page3 = wikiroot_with_pages["Страница 2/Страница 3"]
    page4 = wikiroot_with_pages["Страница 2/Страница 3/Страница 4"]

    application.bookmarks.add(page2, subpath=True)
    application.bookmarks.add(page3, subpath=True)
    application.bookmarks.add(page4, subpath=True)

    page2.title = "Страница 2 new"

    assert application.bookmarks.pageMarked(page2)
    assert application.bookmarks.pageMarked(page3)
    assert application.bookmarks.pageMarked(page4)


def test_rename_2_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The subpages of a renamed page stay in the bookmarks (by page UID)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page2 = wikiroot_with_pages["Страница 2"]
    page3 = wikiroot_with_pages["Страница 2/Страница 3"]
    page4 = wikiroot_with_pages["Страница 2/Страница 3/Страница 4"]

    application.bookmarks.add(page2)
    application.bookmarks.add(page3)
    application.bookmarks.add(page4)

    page2.title = "Страница 2 new"

    assert application.bookmarks.pageMarked(page2)
    assert application.bookmarks.pageMarked(page3)
    assert application.bookmarks.pageMarked(page4)


def test_remove_1_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """A removed page is removed from the bookmarks (by subpath)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page = wikiroot_with_pages["Страница 1"]
    application.bookmarks.add(page, subpath=True)
    page.remove()

    assert not application.bookmarks.pageMarked(page)


def test_remove_1_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """A removed page is removed from the bookmarks (by page UID)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page = wikiroot_with_pages["Страница 1"]
    application.bookmarks.add(page)
    page.remove()

    assert not application.bookmarks.pageMarked(page)


def test_remove_2_as_subpath(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The subpages of a removed page are removed from the bookmarks (by subpath)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page2 = wikiroot_with_pages["Страница 2"]
    page3 = wikiroot_with_pages["Страница 2/Страница 3"]
    page4 = wikiroot_with_pages["Страница 2/Страница 3/Страница 4"]

    application.bookmarks.add(page2, subpath=True)
    application.bookmarks.add(page3, subpath=True)
    application.bookmarks.add(page4, subpath=True)

    page2.remove()

    assert not application.bookmarks.pageMarked(page2)
    assert not application.bookmarks.pageMarked(page3)
    assert not application.bookmarks.pageMarked(page4)


def test_remove_2_as_page_uid(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
) -> None:
    """The subpages of a removed page are removed from the bookmarks (by page UID)."""
    application.wikiroot = wikiroot_with_pages
    application.bookmarks.setWikiRoot(wikiroot_with_pages)

    page2 = wikiroot_with_pages["Страница 2"]
    page3 = wikiroot_with_pages["Страница 2/Страница 3"]
    page4 = wikiroot_with_pages["Страница 2/Страница 3/Страница 4"]

    application.bookmarks.add(page2)
    application.bookmarks.add(page3)
    application.bookmarks.add(page4)

    page2.remove()

    assert not application.bookmarks.pageMarked(page2)
    assert not application.bookmarks.pageMarked(page3)
    assert not application.bookmarks.pageMarked(page4)
