"""Tests for the menu controller."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.app.gui.menucontroller import ROOT_MENU_ID, MenuController


@pytest.fixture
def menubar_controller(wxapp: wx.App) -> Iterator[MenuController]:
    """
    Menu controller with an empty menu bar as the root.

    The menus are created by wx, so the tests need the application object,
    but not the main window of OutWiker.
    """
    root = wx.MenuBar()

    yield MenuController(root)

    root.Destroy()


@pytest.fixture
def menu_controller(wxapp: wx.App) -> Iterator[MenuController]:
    """Menu controller with an empty menu as the root."""
    root = wx.Menu()

    yield MenuController(root)

    root.Destroy()


def _assert_menu(controller: MenuController, menu_id: str, menu: wx.Menu) -> None:
    """The controller returns exactly the added menu by its identifier."""
    assert menu_id in controller
    assert controller[menu_id] is menu


def test_add_01_menubar(menubar_controller: MenuController) -> None:
    """The existing menu is added to the controller over the menu bar."""
    menu = wx.Menu()
    menu_id = "menu_01"
    menubar_controller.addMenu(menu_id, menu)

    _assert_menu(menubar_controller, menu_id, menu)


def test_add_01_menu(menu_controller: MenuController) -> None:
    """The existing menu is added to the controller over the menu."""
    menu = wx.Menu()
    menu_id = "menu_01"
    menu_controller.addMenu(menu_id, menu)

    _assert_menu(menu_controller, menu_id, menu)


def test_add_02_menubar(menubar_controller: MenuController) -> None:
    """Several existing menus are added to the controller over the menu bar."""
    menu_01 = wx.Menu()
    menu_id_01 = "menu_01"
    menubar_controller.addMenu(menu_id_01, menu_01)

    menu_02 = wx.Menu()
    menu_id_02 = "menu_02"
    menubar_controller.addMenu(menu_id_02, menu_02)

    _assert_menu(menubar_controller, menu_id_01, menu_01)
    _assert_menu(menubar_controller, menu_id_02, menu_02)


def test_add_02_menu(menu_controller: MenuController) -> None:
    """Several existing menus are added to the controller over the menu."""
    menu_01 = wx.Menu()
    menu_id_01 = "menu_01"
    menu_controller.addMenu(menu_id_01, menu_01)

    menu_02 = wx.Menu()
    menu_id_02 = "menu_02"
    menu_controller.addMenu(menu_id_02, menu_02)

    _assert_menu(menu_controller, menu_id_01, menu_01)
    _assert_menu(menu_controller, menu_id_02, menu_02)


def test_add_error_menubar(menubar_controller: MenuController) -> None:
    """The menu with the existing identifier is not added twice."""
    menu_01 = wx.Menu()
    menu_id = "menu_01"
    menu_02 = wx.Menu()

    menubar_controller.addMenu(menu_id, menu_01)

    with pytest.raises(KeyError):
        menubar_controller.addMenu(menu_id, menu_02)


def test_add_error_menu(menu_controller: MenuController) -> None:
    """The menu with the existing identifier is not added twice."""
    menu_01 = wx.Menu()
    menu_id = "menu_01"
    menu_02 = wx.Menu()

    menu_controller.addMenu(menu_id, menu_01)

    with pytest.raises(KeyError):
        menu_controller.addMenu(menu_id, menu_02)


def test_get_error_menubar(menubar_controller: MenuController) -> None:
    """An unknown identifier raises KeyError for the controller over the menu bar."""
    with pytest.raises(KeyError):
        _ = menubar_controller["menu_01"]


def test_get_error_menu(menu_controller: MenuController) -> None:
    """An unknown identifier raises KeyError for the controller over the menu."""
    with pytest.raises(KeyError):
        _ = menu_controller["menu_01"]


def test_create_01_menubar(menubar_controller: MenuController) -> None:
    """The submenu is created in the menu bar."""
    title = "Menu title"
    menu_id = "menu_id"

    menubar_controller.createSubMenu(menu_id, title)

    assert menu_id in menubar_controller
    assert isinstance(menubar_controller[menu_id], wx.Menu)


def test_create_01_menu(menu_controller: MenuController) -> None:
    """The submenu is created in the menu."""
    title = "Menu title"
    menu_id = "menu_id"

    menu_controller.createSubMenu(menu_id, title)

    assert menu_id in menu_controller
    assert isinstance(menu_controller[menu_id], wx.Menu)


def test_create_02_error_menubar(menubar_controller: MenuController) -> None:
    """The root of the controller can not be used as the parent of the submenu."""
    title = "Menu title"

    with pytest.raises(KeyError):
        menubar_controller.createSubMenu(ROOT_MENU_ID, title)


def test_create_02_error_menu(menu_controller: MenuController) -> None:
    """The root of the controller can not be used as the parent of the submenu."""
    title = "Menu title"

    with pytest.raises(KeyError):
        menu_controller.createSubMenu(ROOT_MENU_ID, title)


def test_create_03_error_menubar(menubar_controller: MenuController) -> None:
    """The submenu with the existing identifier is not created twice."""
    title = "Menu title"
    menu_id = "menu_id"

    menubar_controller.createSubMenu(menu_id, title)

    with pytest.raises(KeyError):
        menubar_controller.createSubMenu(menu_id, title)


def test_create_03_error_menu(menu_controller: MenuController) -> None:
    """The submenu with the existing identifier is not created twice."""
    title = "Menu title"
    menu_id = "menu_id"

    menu_controller.createSubMenu(menu_id, title)

    with pytest.raises(KeyError):
        menu_controller.createSubMenu(menu_id, title)


def test_create_04_menubar(menubar_controller: MenuController) -> None:
    """Two submenus are created in the menu bar."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_01 = menubar_controller.createSubMenu(menu_id_01, title_01)
    menu_02 = menubar_controller.createSubMenu(menu_id_02, title_02)

    assert menu_id_02 in menubar_controller
    assert menubar_controller[menu_id_01] is menu_01
    assert menubar_controller[menu_id_02] is menu_02


def test_create_04_menu(menu_controller: MenuController) -> None:
    """Two submenus are created in the menu."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_01 = menu_controller.createSubMenu(menu_id_01, title_01)
    menu_02 = menu_controller.createSubMenu(menu_id_02, title_02)

    assert menu_id_02 in menu_controller
    assert menu_controller[menu_id_01] is menu_01
    assert menu_controller[menu_id_02] is menu_02


def test_create_05_menubar(menubar_controller: MenuController) -> None:
    """The nested submenu is created in the menu bar."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_01 = menubar_controller.createSubMenu(menu_id_01, title_01)
    menu_02 = menubar_controller.createSubMenu(menu_id_02, title_02, menu_id_01)

    assert menu_id_02 in menubar_controller
    assert menubar_controller[menu_id_01] is menu_01
    assert menubar_controller[menu_id_02] is menu_02


def test_create_05_menu(menu_controller: MenuController) -> None:
    """The nested submenu is created in the menu."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_01 = menu_controller.createSubMenu(menu_id_01, title_01)
    menu_02 = menu_controller.createSubMenu(menu_id_02, title_02, menu_id_01)

    assert menu_id_02 in menu_controller
    assert menu_controller[menu_id_01] is menu_01
    assert menu_controller[menu_id_02] is menu_02


def test_remove_01_error_menubar(menubar_controller: MenuController) -> None:
    """Removing of the unknown menu raises KeyError."""
    with pytest.raises(KeyError):
        menubar_controller.removeMenu("menu_01")


def test_remove_01_error_menu(menu_controller: MenuController) -> None:
    """Removing of the unknown menu raises KeyError."""
    with pytest.raises(KeyError):
        menu_controller.removeMenu("menu_01")


def test_remove_02_error_menubar(menubar_controller: MenuController) -> None:
    """The root of the controller can not be removed."""
    with pytest.raises(KeyError):
        menubar_controller.removeMenu(ROOT_MENU_ID)


def test_remove_02_error_menu(menu_controller: MenuController) -> None:
    """The root of the controller can not be removed."""
    with pytest.raises(KeyError):
        menu_controller.removeMenu(ROOT_MENU_ID)


def test_remove_03_menubar(menubar_controller: MenuController) -> None:
    """Only the removed submenu disappears from the menu bar."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menubar_controller.createSubMenu(menu_id_01, title_01)
    menubar_controller.createSubMenu(menu_id_02, title_02)

    menubar_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menubar_controller
    assert menu_id_02 in menubar_controller
    assert len(menubar_controller[ROOT_MENU_ID].GetMenus()) == 1


def test_remove_03_menu(menu_controller: MenuController) -> None:
    """Only the removed submenu disappears from the menu."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_controller.createSubMenu(menu_id_01, title_01)
    menu_controller.createSubMenu(menu_id_02, title_02)

    menu_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menu_controller
    assert menu_id_02 in menu_controller
    assert len(menu_controller[ROOT_MENU_ID].GetMenuItems()) == 1


def test_remove_04_menubar(menubar_controller: MenuController) -> None:
    """The nested submenu is removed together with its parent."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menubar_controller.createSubMenu(menu_id_01, title_01)
    menubar_controller.createSubMenu(menu_id_02, title_02, menu_id_01)

    menubar_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menubar_controller
    assert menu_id_02 not in menubar_controller
    assert len(menubar_controller[ROOT_MENU_ID].GetMenus()) == 0


def test_remove_04_menu(menu_controller: MenuController) -> None:
    """The nested submenu is removed together with its parent."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    menu_controller.createSubMenu(menu_id_01, title_01)
    menu_controller.createSubMenu(menu_id_02, title_02, menu_id_01)

    menu_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menu_controller
    assert menu_id_02 not in menu_controller
    assert len(menu_controller[ROOT_MENU_ID].GetMenuItems()) == 0


def test_remove_05_menubar(menubar_controller: MenuController) -> None:
    """The submenus of the whole branch are removed with the top menu."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menubar_controller.createSubMenu(menu_id_01, title_01)
    menubar_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menubar_controller.createSubMenu(menu_id_03, title_03, menu_id_02)

    menubar_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menubar_controller
    assert menu_id_02 not in menubar_controller
    assert menu_id_03 not in menubar_controller
    assert len(menubar_controller[ROOT_MENU_ID].GetMenus()) == 0


def test_remove_05_menu(menu_controller: MenuController) -> None:
    """The submenus of the whole branch are removed with the top menu."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menu_controller.createSubMenu(menu_id_01, title_01)
    menu_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menu_controller.createSubMenu(menu_id_03, title_03, menu_id_02)

    menu_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menu_controller
    assert menu_id_02 not in menu_controller
    assert menu_id_03 not in menu_controller
    assert len(menu_controller[ROOT_MENU_ID].GetMenuItems()) == 0


def test_remove_06_menubar(menubar_controller: MenuController) -> None:
    """The sibling submenus are removed with their common parent."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menubar_controller.createSubMenu(menu_id_01, title_01)
    menubar_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menubar_controller.createSubMenu(menu_id_03, title_03, menu_id_01)

    menubar_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menubar_controller
    assert menu_id_02 not in menubar_controller
    assert menu_id_03 not in menubar_controller
    assert len(menubar_controller[ROOT_MENU_ID].GetMenus()) == 0


def test_remove_06_menu(menu_controller: MenuController) -> None:
    """The sibling submenus are removed with their common parent."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menu_controller.createSubMenu(menu_id_01, title_01)
    menu_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menu_controller.createSubMenu(menu_id_03, title_03, menu_id_01)

    menu_controller.removeMenu(menu_id_01)

    assert menu_id_01 not in menu_controller
    assert menu_id_02 not in menu_controller
    assert menu_id_03 not in menu_controller
    assert len(menu_controller[ROOT_MENU_ID].GetMenuItems()) == 0


def test_remove_07_menubar(menubar_controller: MenuController) -> None:
    """The branch is removed from the bottom to the top without errors."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menubar_controller.createSubMenu(menu_id_01, title_01)
    menubar_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menubar_controller.createSubMenu(menu_id_03, title_03, menu_id_02)

    menubar_controller.removeMenu(menu_id_03)
    menubar_controller.removeMenu(menu_id_02)
    menubar_controller.removeMenu(menu_id_01)

    assert ROOT_MENU_ID in menubar_controller
    assert len(menubar_controller[ROOT_MENU_ID].GetMenus()) == 0


def test_remove_07_menu(menu_controller: MenuController) -> None:
    """The branch is removed from the bottom to the top without errors."""
    title_01 = "Menu title_01"
    menu_id_01 = "menu_id_01"

    title_02 = "Menu title_02"
    menu_id_02 = "menu_id_02"

    title_03 = "Menu title_03"
    menu_id_03 = "menu_id_03"

    menu_controller.createSubMenu(menu_id_01, title_01)
    menu_controller.createSubMenu(menu_id_02, title_02, menu_id_01)
    menu_controller.createSubMenu(menu_id_03, title_03, menu_id_02)

    menu_controller.removeMenu(menu_id_03)
    menu_controller.removeMenu(menu_id_02)
    menu_controller.removeMenu(menu_id_01)

    assert ROOT_MENU_ID in menu_controller
    assert len(menu_controller[ROOT_MENU_ID].GetMenuItems()) == 0
