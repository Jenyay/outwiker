"""Tests for the controller of the toolbars container."""

from collections.abc import Iterator

import pytest
import wx

from outwiker.app.gui.toolbarscontroller import ToolBarsController
from outwiker.core.application import Application
from outwiker.gui.controls.toolbar2 import ToolBar2Container


@pytest.fixture
def toolbar_container(empty_window: wx.Frame) -> ToolBar2Container:
    """Container of the toolbars created inside the empty window."""
    return ToolBar2Container(empty_window)


@pytest.fixture
def controller(
    application: Application,
    toolbar_container: ToolBar2Container,
) -> Iterator[ToolBarsController]:
    """Controller of the toolbars. The toolbars are destroyed on teardown."""
    controller = ToolBarsController(wx.Menu(), toolbar_container, application.config)

    yield controller

    controller.destroyAllToolBars()


def test_create_single_toolbar(controller: ToolBarsController) -> None:
    """A single toolbar is created together with its checked menu item."""
    toolbar_id = "Абырвалг ID"
    toolbar_title = "Абырвалг"

    controller.createToolBar(toolbar_id, toolbar_title)
    menu_item = controller.getMenuItem(toolbar_id)

    assert menu_item is not None
    assert menu_item.GetItemLabel() == toolbar_title
    assert menu_item.IsChecked()
    assert controller[toolbar_id].IsShown()


def test_order_01(controller: ToolBarsController) -> None:
    """The toolbars with the same order are placed in the order of creation."""
    toolbar_id_1 = "Абырвалг ID 01"
    toolbar_title_1 = "Абырвалг 01"
    toolbar_order_1 = 10

    controller.createToolBar(toolbar_id_1, toolbar_title_1, toolbar_order_1)
    menu_item_1 = controller.getMenuItem(toolbar_id_1)

    toolbar_id_2 = "Абырвалг ID 02"
    toolbar_title_2 = "Абырвалг 02"
    toolbar_order_2 = 10

    controller.createToolBar(toolbar_id_2, toolbar_title_2, toolbar_order_2)
    menu_item_2 = controller.getMenuItem(toolbar_id_2)

    menu_items = controller.getMenu().GetMenuItems()

    assert menu_item_1.GetId() == menu_items[0].GetId()
    assert menu_item_2.GetId() == menu_items[1].GetId()


def test_order_02(controller: ToolBarsController) -> None:
    """The toolbar with the greater order is placed after the previous one."""
    toolbar_id_1 = "Абырвалг ID 01"
    toolbar_title_1 = "Абырвалг 01"
    toolbar_order_1 = 10

    controller.createToolBar(toolbar_id_1, toolbar_title_1, toolbar_order_1)
    menu_item_1 = controller.getMenuItem(toolbar_id_1)

    toolbar_id_2 = "Абырвалг ID 02"
    toolbar_title_2 = "Абырвалг 02"
    toolbar_order_2 = 20

    controller.createToolBar(toolbar_id_2, toolbar_title_2, toolbar_order_2)
    menu_item_2 = controller.getMenuItem(toolbar_id_2)

    menu_items = controller.getMenu().GetMenuItems()

    assert menu_item_1.GetId() == menu_items[0].GetId()
    assert menu_item_2.GetId() == menu_items[1].GetId()


def test_order_03(controller: ToolBarsController) -> None:
    """The toolbar with the lesser order is placed before the previous one."""
    toolbar_id_1 = "Абырвалг ID 01"
    toolbar_title_1 = "Абырвалг 01"
    toolbar_order_1 = 10

    controller.createToolBar(toolbar_id_1, toolbar_title_1, toolbar_order_1)
    menu_item_1 = controller.getMenuItem(toolbar_id_1)

    toolbar_id_2 = "Абырвалг ID 02"
    toolbar_title_2 = "Абырвалг 02"
    toolbar_order_2 = 5

    controller.createToolBar(toolbar_id_2, toolbar_title_2, toolbar_order_2)
    menu_item_2 = controller.getMenuItem(toolbar_id_2)

    menu_items = controller.getMenu().GetMenuItems()

    assert menu_item_1.GetId() == menu_items[1].GetId()
    assert menu_item_2.GetId() == menu_items[0].GetId()


def test_order_04(controller: ToolBarsController) -> None:
    """The third toolbar is placed between the two previous ones."""
    toolbar_id_1 = "Абырвалг ID 01"
    toolbar_title_1 = "Абырвалг 01"
    toolbar_order_1 = 10

    controller.createToolBar(toolbar_id_1, toolbar_title_1, toolbar_order_1)
    menu_item_1 = controller.getMenuItem(toolbar_id_1)

    toolbar_id_2 = "Абырвалг ID 02"
    toolbar_title_2 = "Абырвалг 02"
    toolbar_order_2 = 20

    controller.createToolBar(toolbar_id_2, toolbar_title_2, toolbar_order_2)
    menu_item_2 = controller.getMenuItem(toolbar_id_2)

    toolbar_id_3 = "Абырвалг ID 03"
    toolbar_title_3 = "Абырвалг 03"
    toolbar_order_3 = 15

    controller.createToolBar(toolbar_id_3, toolbar_title_3, toolbar_order_3)
    menu_item_3 = controller.getMenuItem(toolbar_id_3)

    menu_items = controller.getMenu().GetMenuItems()

    assert menu_item_1.GetId() == menu_items[0].GetId()
    assert menu_item_3.GetId() == menu_items[1].GetId()
    assert menu_item_2.GetId() == menu_items[2].GetId()
