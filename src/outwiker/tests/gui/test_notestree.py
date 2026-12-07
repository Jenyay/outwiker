"""Tests for the tree panel of the notes."""

import os
from collections.abc import Iterator

import pytest
import wx

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.tree import BasePage
from outwiker.gui.controls.notestreectrl2 import NotesTreeItem
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture(scope="module")
def ow_application_tree(ow_application_factory) -> OutWikerApplication:
    """Application with the tree panel created."""
    return ow_application_factory(createTreePanel=True)


@pytest.fixture
def main_window_tree(ow_application_tree: OutWikerApplication) -> MainWindow:
    window = ow_application_tree.getMainWindow()
    assert window is not None
    return window


@pytest.fixture(autouse=True)
def cleaner(application: Application) -> Iterator[None]:
    """The wiki is closed and no page is selected after each test."""
    yield

    application.selectedPage = None
    application.wikiroot = None


def _get_tree_ctrl(main_window: MainWindow):
    """Tree control of the notes tree panel."""
    return main_window.treePanel.panel.treeCtrl


def _get_children_recursive(item: NotesTreeItem) -> list[NotesTreeItem]:
    """All the child items of the item at any depth."""
    children = []
    _add_children_to_list(item, children)
    return children


def _get_children_count_recursive(item: NotesTreeItem) -> int:
    """Number of the child items of the item at any depth."""
    return len(_get_children_recursive(item))


def _add_children_to_list(item: NotesTreeItem, children: list[NotesTreeItem]) -> None:
    """Append the child items of the item at any depth to the list."""
    children += item.getChildren()
    for child in item.getChildren():
        _add_children_to_list(child, children)


def _set_read_only(page: BasePage, readonly: bool = True) -> None:
    """Set the read-only flag for the page and all its children."""
    page.readonly = readonly
    for child in page.children:
        _set_read_only(child, readonly)


def test_tree_exists(main_window_tree: MainWindow) -> None:
    """The tree control exists."""
    tree = _get_tree_ctrl(main_window_tree)
    assert tree is not None


def test_tree_items(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The tree is filled only for the expanded pages."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 2/Страница 3/Страница 4"], "Страница 6", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot["Страница 1/Страница 5"], "Страница 7", [])

    application.wikiroot = wikiroot
    tree = _get_tree_ctrl(main_window_tree)

    assert tree.getTreeItem(wikiroot["Страница 1"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 2"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5/Страница 7"]) is None


def test_expand(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The child items appear when the pages are expanded."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 2/Страница 3/Страница 4"], "Страница 6", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot["Страница 1/Страница 5"], "Страница 7", [])

    application.wikiroot = wikiroot
    tree = _get_tree_ctrl(main_window_tree)

    # Expansion 1
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5/Страница 7"]) is None

    tree.expand(wikiroot["Страница 1"])
    wx.SafeYield()
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5/Страница 7"]) is not None

    # Expansion 2
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )

    tree.expand(wikiroot["Страница 2"])
    wx.SafeYield()

    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is not None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )

    # Expansion 3
    tree.expand(wikiroot["Страница 2/Страница 3"])
    wx.SafeYield()

    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is not None
    )


def test_expand_read_only(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The pages of a read-only wiki are expanded in the tree."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 2/Страница 3/Страница 4"], "Страница 6", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot["Страница 1/Страница 5"], "Страница 7", [])

    _set_read_only(wikiroot, True)

    application.wikiroot = wikiroot
    tree = _get_tree_ctrl(main_window_tree)

    # Expansion 1
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5/Страница 7"]) is None

    tree.expand(wikiroot["Страница 1"])
    wx.SafeYield()
    assert tree.getTreeItem(wikiroot["Страница 1/Страница 5/Страница 7"]) is not None

    # Expansion 2
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )

    tree.expand(wikiroot["Страница 2"])
    wx.SafeYield()

    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is not None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )

    # Expansion 3
    tree.expand(wikiroot["Страница 2/Страница 3"])
    wx.SafeYield()

    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is not None
    )


def test_select_collapsed(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """Selecting a page expands its parents in the tree."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 2/Страница 3/Страница 4"], "Страница 6", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot["Страница 1/Страница 5"], "Страница 7", [])

    application.wikiroot = wikiroot
    tree = _get_tree_ctrl(main_window_tree)

    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is None
    )
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is None
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3"]) is not None

    application.selectedPage = wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"]

    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3"]) is not None
    assert tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4"]) is not None
    assert (
        tree.getTreeItem(wikiroot["Страница 2/Страница 3/Страница 4/Страница 6"])
        is not None
    )


def test_tree_loading_empty(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The root item of an empty wiki is created."""
    tree = _get_tree_ctrl(main_window_tree)

    application.wikiroot = wikiroot

    rootitem = tree.getRootItem(0)
    assert rootitem.getTitle() == os.path.basename(wikiroot.path)
    assert rootitem.getChildrenCount() == 0
    assert rootitem.getPage() == wikiroot


def test_add_page(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """A page added to the opened wiki appears in the tree."""
    tree = _get_tree_ctrl(main_window_tree)

    application.wikiroot = wikiroot

    TextPageFactory().create(wikiroot, "Страница 1", [])
    rootitem = tree.getRootItem(0)
    childitem = rootitem.getChildren()[0]

    assert len(rootitem.getChildren()) == 1

    assert childitem.getTitle() == "Страница 1"
    assert len(childitem.getChildren()) == 0
    assert childitem.getPage() == wikiroot["Страница 1"]


def test_add_more_pages(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The nested pages are added to the tree."""
    tree = _get_tree_ctrl(main_window_tree)

    application.wikiroot = wikiroot

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    rootitem = tree.getRootItem(0)
    assert _get_children_count_recursive(rootitem) == 5
    assert rootitem.getChildrenCount() == 2

    page2Item = rootitem.getChildren()[1]
    page3Item = page2Item.getChildren()[0]

    assert page2Item.getPage() == wikiroot["Страница 2"]
    assert page2Item.getTitle() == "Страница 2"
    assert page2Item.getChildrenCount() == 1
    assert _get_children_count_recursive(page2Item) == 2

    assert page3Item.getPage() == wikiroot["Страница 2/Страница 3"]
    assert page3Item.getTitle() == "Страница 3"
    assert page3Item.getChildrenCount() == 1
    assert _get_children_count_recursive(page3Item) == 1


def test_remove_page(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The removed pages disappear from the tree."""
    tree = _get_tree_ctrl(main_window_tree)

    application.wikiroot = wikiroot

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    rootitem = tree.getRootItem(0)
    assert rootitem.getChildrenCount() == 2
    assert _get_children_count_recursive(rootitem) == 5

    wikiroot["Страница 2/Страница 3"].remove()

    newrootitem = tree.getRootItem(0)
    assert newrootitem.getChildrenCount() == 2
    assert _get_children_count_recursive(newrootitem) == 3

    wikiroot["Страница 2"].remove()

    newrootitem2 = tree.getRootItem(0)
    assert newrootitem2.getChildrenCount() == 1
    assert _get_children_count_recursive(newrootitem2) == 2


def test_selected_page(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The tree returns the selected page of the wiki."""
    tree = _get_tree_ctrl(main_window_tree)

    application.wikiroot = wikiroot

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    wikiroot.selectedPage = wikiroot["Страница 1"]

    selPage = tree.getSelectedPage()
    assert selPage == wikiroot.selectedPage
    assert selPage == wikiroot["Страница 1"]

    wikiroot.selectedPage = wikiroot["Страница 2/Страница 3"]

    selPage = tree.getSelectedPage()
    assert selPage == wikiroot.selectedPage
    assert selPage == wikiroot["Страница 2/Страница 3"]


def test_order1(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The pages are ordered in the tree by the order property."""
    tree = _get_tree_ctrl(main_window_tree)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    wikiroot["Страница 2"].order -= 1

    application.wikiroot = wikiroot

    rootitem = tree.getRootItem(0)
    page2Item = rootitem.getChildren()[0]

    assert page2Item.getPage() == wikiroot["Страница 2"]
    assert page2Item.getTitle() == "Страница 2"
    assert page2Item.getChildrenCount() == 1
    assert _get_children_count_recursive(page2Item) == 1

    page3Item = page2Item.getChildren()[0]

    assert page3Item.getPage() == wikiroot["Страница 2/Страница 3"]
    assert page3Item.getTitle() == "Страница 3"
    assert page3Item.getChildrenCount() == 0
    assert _get_children_count_recursive(page3Item) == 0


def test_order2(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """Changing the order of the selected page keeps it selected."""
    tree = _get_tree_ctrl(main_window_tree)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    application.wikiroot = wikiroot
    application.wikiroot.selectedPage = wikiroot["Страница 2"]

    selPage = tree.getSelectedPage()
    assert selPage == wikiroot["Страница 2"]
    assert wikiroot.selectedPage == wikiroot["Страница 2"]

    application.wikiroot.selectedPage.order -= 1

    selPage = tree.getSelectedPage()
    assert selPage == wikiroot["Страница 2"]
    assert wikiroot.selectedPage == wikiroot["Страница 2"]

    rootitem = tree.getRootItem(0)
    page2Item = rootitem.getChildren()[0]

    assert page2Item.getPage() == wikiroot["Страница 2"]
    assert page2Item.getTitle() == "Страница 2"
    assert page2Item.getChildrenCount() == 1
    assert _get_children_count_recursive(page2Item) == 1

    page3Item = page2Item.getChildren()[0]

    assert page3Item.getPage() == wikiroot["Страница 2/Страница 3"]
    assert page3Item.getTitle() == "Страница 3"
    assert page3Item.getChildrenCount() == 0
    assert _get_children_count_recursive(page3Item) == 0


def test_rename(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """The renamed page item is updated in the tree."""
    tree = _get_tree_ctrl(main_window_tree)
    application.wikiroot = wikiroot

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    wikiroot["Страница 2"].title = "Переименованная страница"

    rootitem = tree.getRootItem(0)
    newPageItem = rootitem.getChildren()[1]

    assert newPageItem.getPage() == wikiroot["Переименованная страница"]
    assert newPageItem.getTitle() == "Переименованная страница"
    assert newPageItem.getChildrenCount() == 1
    assert _get_children_count_recursive(newPageItem) == 2


def test_invalid_icon(
    application: Application,
    main_window_tree: MainWindow,
    wikiroot: WikiDocument,
) -> None:
    """An invalid icon file does not break the tree with the icon change."""
    application.wikiroot = wikiroot

    factory = TextPageFactory()
    page = factory.create(wikiroot, "Страница 1", [])
    icon_name = "testdata/images/invalid.png"
    assert os.path.exists(icon_name)

    page.icon = icon_name
