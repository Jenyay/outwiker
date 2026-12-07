"""Tests for changing the page title and the folder with the HackPage plugin."""

from collections.abc import Iterator
from typing import Any

import pytest
import wx

from outwiker.api.core.tree import WikiDocument
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def wiki(
    plugin_loader_gui: PluginsLoader,
    application: Application,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """Wiki with the two pages created. It is not opened."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot, "Страница 2", [])

    yield wikiroot

    application.wikiroot = None


def _set_value(dialog: Any, value: str) -> int:
    """Set the value in the dialog and press OK."""
    dialog.Value = value
    return wx.ID_OK


def test_change_title_default_01(wiki: WikiDocument, application: Application) -> None:
    """OK without changes keeps the page title and the empty alias."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias is None
    assert test_page.title == "Страница 1"
    assert Tester.dialogTester.count == 0


def test_change_title_default_02(wiki: WikiDocument, application: Application) -> None:
    """OK without changes keeps the page title and the alias."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()
    test_page.alias = "Псевдоним"

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias == "Псевдоним"
    assert test_page.title == "Страница 1"
    assert Tester.dialogTester.count == 0


def test_change_title_cancel_01(wiki: WikiDocument, application: Application) -> None:
    """Cancel keeps the page title and the alias."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendCancel()
    test_page.alias = "Псевдоним"

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias == "Псевдоним"
    assert test_page.title == "Страница 1"
    assert Tester.dialogTester.count == 0


def test_change_title_cancel_02(wiki: WikiDocument, application: Application) -> None:
    """Cancel keeps the page title and the empty alias."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendCancel()
    test_page.alias = None

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias is None
    assert test_page.title == "Страница 1"
    assert Tester.dialogTester.count == 0


def test_change_title_01(wiki: WikiDocument, application: Application) -> None:
    """The new title is set, the empty alias is replaced by the old title."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    old_title = test_page.title
    new_title = "Новая папка"

    Tester.dialogTester.append(_set_value, new_title)
    test_page.alias = None

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias == old_title
    assert test_page.title == new_title
    assert Tester.dialogTester.count == 0


def test_change_title_02(wiki: WikiDocument, application: Application) -> None:
    """The new title is set, the existing alias is kept."""
    from hackpage.utils import setPageFolderWithDialog

    test_page = wiki["Страница 1"]

    new_title = "Новая папка"

    Tester.dialogTester.append(_set_value, new_title)
    test_page.alias = "Псевдоним"

    setPageFolderWithDialog(test_page, application)

    assert test_page.alias == "Псевдоним"
    assert test_page.title == new_title
    assert Tester.dialogTester.count == 0
