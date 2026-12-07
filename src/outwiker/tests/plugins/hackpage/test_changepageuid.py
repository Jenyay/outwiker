"""Tests for changing the page UID with the HackPage plugin."""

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
    """Wiki opened in the application with the two pages created."""
    application.wikiroot = wikiroot

    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot, "Страница 2", [])

    yield wikiroot

    application.wikiroot = None


def _set_value(dialog: Any, value: str) -> int:
    """Set the value in the dialog and press OK."""
    dialog.Value = value
    return wx.ID_OK


def test_uid_default(wiki: WikiDocument, application: Application) -> None:
    """OK without changes keeps the old page UID."""
    from hackpage.utils import changeUidWithDialog

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()
    uid_old = test_page.getUid(generate=True)

    changeUidWithDialog(test_page, application)

    uid_new = test_page.getUid()

    assert uid_old == uid_new
    assert Tester.dialogTester.count == 0


def test_change_uid_01(wiki: WikiDocument, application: Application) -> None:
    """The new UID is set for the page."""
    from hackpage.utils import changeUidWithDialog

    test_page = wiki["Страница 1"]
    uid = "dsfsfsfssg"

    Tester.dialogTester.append(_set_value, uid)

    changeUidWithDialog(test_page, application)

    uid_new = test_page.getUid()

    assert Tester.dialogTester.count == 0
    assert uid_new == uid


def test_change_uid_02(wiki: WikiDocument, application: Application) -> None:
    """The white spaces are stripped from the new UID."""
    from hackpage.utils import changeUidWithDialog

    test_page = wiki["Страница 1"]
    uid = "     dsfsfsfssg      "

    Tester.dialogTester.append(_set_value, uid)

    changeUidWithDialog(test_page, application)

    uid_new = test_page.getUid()

    assert Tester.dialogTester.count == 0
    assert uid_new == uid.strip()


def test_uid_validate_simple(wiki: WikiDocument, application: Application) -> None:
    """The simple UID is valid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    uid = "dofiads7f89qwhrj"
    uidvalidator = ChangeUidValidator(application, test_page)

    assert uidvalidator(uid)
    assert Tester.dialogTester.count == 1


def test_uid_validate_underline(wiki: WikiDocument, application: Application) -> None:
    """The UID with the underscores is valid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    uid = "__dofiads7f89qwhrj__"
    uidvalidator = ChangeUidValidator(application, test_page)

    assert uidvalidator(uid)
    assert Tester.dialogTester.count == 1


def test_uid_validate_russian(wiki: WikiDocument, application: Application) -> None:
    """The UID with the Russian letters is valid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    uid = "ывдратфыщшатф4е6"
    uidvalidator = ChangeUidValidator(application, test_page)

    assert uidvalidator(uid)
    assert Tester.dialogTester.count == 1


def test_uid_validate_error_spaces(
    wiki: WikiDocument, application: Application
) -> None:
    """The UID with the inner white spaces is invalid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    uid = "dsfsf sfssgs"
    uidvalidator = ChangeUidValidator(application, test_page)

    assert not uidvalidator(uid)
    assert Tester.dialogTester.count == 0


def test_uid_validate_error_duplicate(
    wiki: WikiDocument, application: Application
) -> None:
    """The UID of another page is invalid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]
    test_page2 = wiki["Страница 2"]

    Tester.dialogTester.appendOk()

    uid = test_page2.getUid(generate=True)
    uidvalidator = ChangeUidValidator(application, test_page)

    assert not uidvalidator(uid)
    assert Tester.dialogTester.count == 0


def test_uid_validate_spaces_begin_end(
    wiki: WikiDocument, application: Application
) -> None:
    """The UID with the white spaces at the begin and the end is valid."""
    from hackpage.validators import ChangeUidValidator

    test_page = wiki["Страница 1"]

    Tester.dialogTester.appendOk()

    uid = "  dsfsfsfssgs  "
    uidvalidator = ChangeUidValidator(application, test_page)

    assert uidvalidator(uid)
    assert Tester.dialogTester.count == 1
