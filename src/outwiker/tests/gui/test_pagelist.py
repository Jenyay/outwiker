"""Tests for the PageList control."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.core.tree import WikiPage, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.gui.controls.pagelist import PageList
from outwiker.gui.controls.pagelist_columns import ColumnsFactory
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def pages(tmp_path: Path) -> list[WikiPage]:
    """Five text pages of a new wiki in the alphabetical order."""
    wikiroot = createNotesTree(tmp_path)
    factory = TextPageFactory()

    return [factory.create(wikiroot, title, []) for title in ("A", "B", "C", "D", "E")]


@pytest.fixture
def pagelist(main_window: MainWindow, pages: list[WikiPage]) -> Iterator[PageList]:
    """Page list with the default columns showing the pages of the wiki."""
    page_list = PageList(main_window)
    page_list.setColumns(ColumnsFactory().createDefaultColumns())
    page_list.setPageList(pages)

    yield page_list

    wx.SafeYield()
    page_list.Destroy()


def _get_titles(pagelist: PageList) -> list[str]:
    """Titles of the items shown in the list."""
    return [
        pagelist.listCtrl.GetItemText(index)
        for index in range(pagelist.listCtrl.GetItemCount())
    ]


def _get_pages(pagelist: PageList) -> list[WikiPage]:
    """Pages attached to the items shown in the list."""
    return [
        pagelist.listCtrl.GetItemData(index)
        for index in range(pagelist.listCtrl.GetItemCount())
    ]


def test_initial_order(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The pages are shown in the order they were added."""
    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
    assert _get_pages(pagelist) == pages


def test_move_down(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The item can be moved to the position below."""
    pagelist.setItemPosition(1, 3)

    assert _get_titles(pagelist) == ["A", "C", "D", "B", "E"]
    assert _get_pages(pagelist) == [
        pages[0],
        pages[2],
        pages[3],
        pages[1],
        pages[4],
    ]


def test_move_up(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The item can be moved to the position above."""
    pagelist.setItemPosition(3, 1)

    assert _get_titles(pagelist) == ["A", "D", "B", "C", "E"]
    assert _get_pages(pagelist) == [
        pages[0],
        pages[3],
        pages[1],
        pages[2],
        pages[4],
    ]


def test_move_to_end(pagelist: PageList) -> None:
    """The first item can be moved to the last position."""
    pagelist.setItemPosition(0, 4)

    assert _get_titles(pagelist) == ["B", "C", "D", "E", "A"]


def test_move_to_start(pagelist: PageList) -> None:
    """The last item can be moved to the first position."""
    pagelist.setItemPosition(4, 0)

    assert _get_titles(pagelist) == ["E", "A", "B", "C", "D"]


def test_move_neighbour(pagelist: PageList) -> None:
    """The neighbour items can be swapped in both directions."""
    pagelist.setItemPosition(2, 3)

    assert _get_titles(pagelist) == ["A", "B", "D", "C", "E"]

    pagelist.setItemPosition(3, 2)

    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]


def test_move_to_same_position(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The move to the same position changes nothing."""
    pagelist.setItemPosition(2, 2)

    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
    assert _get_pages(pagelist) == pages


def test_invalid_src_position(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The list does not change if the source position is out of range."""
    for position in (-1, 5, 100, -100):
        pagelist.setItemPosition(position, 1)

        assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
        assert _get_pages(pagelist) == pages


def test_invalid_new_position(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The list does not change if the new position is out of range."""
    for position in (-1, 5, 100, -100):
        pagelist.setItemPosition(1, position)

        assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
        assert _get_pages(pagelist) == pages


def test_empty_list(pagelist: PageList) -> None:
    """The moving in the empty list does nothing."""
    pagelist.setPageList([])
    pagelist.setItemPosition(0, 0)

    assert pagelist.listCtrl.GetItemCount() == 0


def test_internal_pages_order(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The internal order of the pages follows the moving."""
    pagelist.setItemPosition(1, 3)

    assert pagelist.getPageList() == [
        pages[0],
        pages[2],
        pages[3],
        pages[1],
        pages[4],
    ]

    pagelist.setItemPosition(4, 0)

    assert pagelist.getPageList() == [
        pages[4],
        pages[0],
        pages[2],
        pages[3],
        pages[1],
    ]


def test_internal_pages_order_after_invalid_move(
    pagelist: PageList, pages: list[WikiPage]
) -> None:
    """The internal order of the pages does not change after the invalid moves."""
    pagelist.setItemPosition(-1, 2)
    pagelist.setItemPosition(2, 5)

    assert pagelist.getPageList() == pages


def test_order_is_kept_after_columns_update(
    pagelist: PageList, pages: list[WikiPage]
) -> None:
    """The order of the pages is kept when the columns are set again."""
    pagelist.setItemPosition(0, 4)
    pagelist.setColumns(ColumnsFactory().createDefaultColumns())

    assert _get_titles(pagelist) == ["B", "C", "D", "E", "A"]
    assert _get_pages(pagelist) == [
        pages[1],
        pages[2],
        pages[3],
        pages[4],
        pages[0],
    ]


def test_selected_item_stays_selected_after_move_down(pagelist: PageList) -> None:
    """The selection follows the moved item."""
    pagelist.setSelected(1)
    pagelist.setItemPosition(1, 3)

    assert _get_titles(pagelist) == ["A", "C", "D", "B", "E"]
    assert pagelist.getSelectedIndex() == 3


def test_selected_item_stays_selected_after_move_up(pagelist: PageList) -> None:
    """The selection follows the item moved to the first position."""
    pagelist.setSelected(4)
    pagelist.setItemPosition(4, 0)

    assert _get_titles(pagelist) == ["E", "A", "B", "C", "D"]
    assert pagelist.getSelectedIndex() == 0


def test_only_moved_item_is_selected(pagelist: PageList) -> None:
    """Only one item stays selected after the move."""
    pagelist.setSelected(2)
    pagelist.setItemPosition(2, 4)

    selected = [
        pagelist.listCtrl.IsSelected(index)
        for index in range(pagelist.listCtrl.GetItemCount())
    ]

    assert selected == [False, False, False, False, True]


def test_selection_does_not_change_if_moved_item_is_not_selected(
    pagelist: PageList,
) -> None:
    """The selection stays on the item that was not moved."""
    pagelist.setSelected(0)
    pagelist.setItemPosition(2, 4)

    assert _get_titles(pagelist) == ["A", "B", "D", "E", "C"]
    assert pagelist.getSelectedIndex() == 0


def test_no_selection_after_move(pagelist: PageList) -> None:
    """The list has no selected item if nothing was selected before the move."""
    pagelist.setItemPosition(1, 3)

    assert _get_titles(pagelist) == ["A", "C", "D", "B", "E"]
    assert pagelist.getSelectedIndex() is None


def test_move_selected_item_up(pagelist: PageList) -> None:
    """The selected item is moved one position up."""
    pagelist.setSelected(2)
    pagelist.moveSelectedItemUp()

    assert _get_titles(pagelist) == ["A", "C", "B", "D", "E"]
    assert pagelist.getSelectedIndex() == 1


def test_move_selected_item_down(pagelist: PageList) -> None:
    """The selected item is moved one position down."""
    pagelist.setSelected(2)
    pagelist.moveSelectedItemDown()

    assert _get_titles(pagelist) == ["A", "B", "D", "C", "E"]
    assert pagelist.getSelectedIndex() == 3


def test_move_selected_item_up_twice(pagelist: PageList) -> None:
    """The selected item can be moved up twice."""
    pagelist.setSelected(3)
    pagelist.moveSelectedItemUp()
    pagelist.moveSelectedItemUp()

    assert _get_titles(pagelist) == ["A", "D", "B", "C", "E"]
    assert pagelist.getSelectedIndex() == 1


def test_move_selected_item_down_twice(pagelist: PageList) -> None:
    """The selected item can be moved down twice."""
    pagelist.setSelected(1)
    pagelist.moveSelectedItemDown()
    pagelist.moveSelectedItemDown()

    assert _get_titles(pagelist) == ["A", "C", "D", "B", "E"]
    assert pagelist.getSelectedIndex() == 3


def test_move_selected_item_up_from_first_position(pagelist: PageList) -> None:
    """The first item is not moved up."""
    pagelist.setSelected(0)
    pagelist.moveSelectedItemUp()

    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
    assert pagelist.getSelectedIndex() == 0


def test_move_selected_item_down_from_last_position(pagelist: PageList) -> None:
    """The last item is not moved down."""
    pagelist.setSelected(4)
    pagelist.moveSelectedItemDown()

    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
    assert pagelist.getSelectedIndex() == 4


def test_move_selected_item_without_selection(pagelist: PageList) -> None:
    """The moving without the selected item changes nothing."""
    pagelist.moveSelectedItemUp()
    pagelist.moveSelectedItemDown()

    assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
    assert pagelist.getSelectedIndex() is None


def test_move_selected_item_in_empty_list(pagelist: PageList) -> None:
    """The moving of the selected item in the empty list does nothing."""
    pagelist.setPageList([])
    pagelist.moveSelectedItemUp()
    pagelist.moveSelectedItemDown()

    assert pagelist.listCtrl.GetItemCount() == 0


def test_remove_item(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The item is removed from the list and from the internal pages."""
    pagelist.removeItem(2)

    assert _get_titles(pagelist) == ["A", "B", "D", "E"]
    assert _get_pages(pagelist) == [pages[0], pages[1], pages[3], pages[4]]
    assert pagelist.getPageList() == [pages[0], pages[1], pages[3], pages[4]]


def test_remove_first_item(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The first item is removed."""
    pagelist.removeItem(0)

    assert _get_titles(pagelist) == ["B", "C", "D", "E"]
    assert pagelist.getPageList() == pages[1:]


def test_remove_last_item(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The last item is removed."""
    pagelist.removeItem(4)

    assert _get_titles(pagelist) == ["A", "B", "C", "D"]
    assert pagelist.getPageList() == pages[:4]


def test_remove_invalid_index(pagelist: PageList, pages: list[WikiPage]) -> None:
    """The list does not change if the index is out of range."""
    for index in (-1, 5, 100, -100):
        pagelist.removeItem(index)

        assert _get_titles(pagelist) == ["A", "B", "C", "D", "E"]
        assert pagelist.getPageList() == pages


def test_remove_item_from_empty_list(pagelist: PageList) -> None:
    """The removing from the empty list does nothing."""
    pagelist.setPageList([])
    pagelist.removeItem(0)

    assert pagelist.listCtrl.GetItemCount() == 0


def test_remove_selected_item(pagelist: PageList) -> None:
    """The list has no selected item after the selected one is removed."""
    pagelist.setSelected(2)
    pagelist.removeItem(2)

    assert _get_titles(pagelist) == ["A", "B", "D", "E"]
    assert pagelist.getSelectedIndex() is None


def test_remove_all_items(pagelist: PageList) -> None:
    """All the items can be removed one by one."""
    for _ in range(5):
        pagelist.removeItem(0)

    assert pagelist.listCtrl.GetItemCount() == 0
    assert pagelist.getPageList() == []


def test_title_is_hypertext(pagelist: PageList) -> None:
    """The title of the moved item is shown as a hyperlink."""
    pagelist.setItemPosition(0, 2)

    assert pagelist.listCtrl.IsItemHyperText(2, 0)
