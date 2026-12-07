"""Tests for setting the page alias with the HackPage plugin."""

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
    """Wiki with a single page created. It is not opened."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    yield wikiroot

    application.wikiroot = None


def _set_value(dialog: Any, value: str) -> int:
    """Set the value in the dialog and press OK."""
    dialog.Value = value
    return wx.ID_OK


def test_set_alias_default_01(wiki: WikiDocument, application: Application) -> None:
    """OK without changes keeps the empty alias."""
    from hackpage.utils import setAliasWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    setAliasWithDialog(test_page, application)

    assert test_page.alias is None
    assert Tester.dialogTester.count == 0


def test_set_alias_default_02(wiki: WikiDocument, application: Application) -> None:
    """Cancel keeps the empty alias."""
    from hackpage.utils import setAliasWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendCancel()

    setAliasWithDialog(test_page, application)

    assert test_page.alias is None
    assert Tester.dialogTester.count == 0


def test_set_alias_01(wiki: WikiDocument, application: Application) -> None:
    """The new alias is set for the page."""
    from hackpage.utils import setAliasWithDialog

    test_page = wiki["Страница 1"]
    alias = "Псевдоним страницы"

    Tester.dialogTester.append(_set_value, alias)

    setAliasWithDialog(test_page, application)

    assert test_page.alias == alias
    assert Tester.dialogTester.count == 0


def test_set_alias_02(wiki: WikiDocument, application: Application) -> None:
    """The alias with the white spaces is set as is."""
    from hackpage.utils import setAliasWithDialog

    test_page = wiki["Страница 1"]
    alias = "   Псевдоним страницы   "

    Tester.dialogTester.append(_set_value, alias)

    setAliasWithDialog(test_page, application)

    assert test_page.alias == alias
    assert Tester.dialogTester.count == 0


def test_set_alias_03(wiki: WikiDocument, application: Application) -> None:
    """The empty alias resets the existing one."""
    from hackpage.utils import setAliasWithDialog

    test_page = wiki["Страница 1"]

    test_page.alias = "Псевдоним страницы"

    Tester.dialogTester.append(_set_value, "")

    setAliasWithDialog(test_page, application)

    assert test_page.alias is None
    assert Tester.dialogTester.count == 0
