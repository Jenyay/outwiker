"""Tests for opening a wiki through the application interface."""

import os.path
from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.app.tree import openWiki, openWikiWithDialog
from outwiker.api.core.tree import WikiDocument, createNotesTree, findPage
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki(
    ow_application: OutWikerApplication,
    application: Application,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with the pages used in the tests.

    The wiki is not opened in the application — the tests open it themselves.
    The application state is reset on teardown.
    """
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])

    Tester.dialogTester.clear()

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()


def _select_file(wikiroot: WikiDocument):
    """Dialog function selecting the wiki settings file."""

    def _dialog(dialog):
        dialog.SetDataForTest(os.path.join(wikiroot.path, "__page.opt"))
        return wx.ID_OK

    return _dialog


def _select_invalid_file(wikiroot: WikiDocument):
    """Dialog function selecting a nonexistent settings file."""

    def _dialog(dialog):
        dialog.SetDataForTest(os.path.join(wikiroot.path, "adsfadsas", "__page.opt"))
        return wx.ID_OK

    return _dialog


def test_open_01(application: Application, wiki: WikiDocument):
    """Open a wiki through the dialog."""
    application.wikiroot = None

    Tester.dialogTester.append(_select_file(wiki))
    openWikiWithDialog(application.mainWindow, application, False)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert application.wikiroot["Страница 1"] is not None
    assert not application.wikiroot.readonly
    assert not application.wikiroot["Страница 1"].readonly


def test_open_02(application: Application, wiki: WikiDocument, tmp_path: Path):
    """Opening a wiki replaces the currently opened one."""
    wikiroot2 = createNotesTree(tmp_path / "wiki2")
    factory = TextPageFactory()
    factory.create(wikiroot2, "Страница 1_2", [])
    factory.create(wikiroot2, "Страница 2_2", [])

    application.wikiroot = wikiroot2

    Tester.dialogTester.append(_select_file(wiki))
    openWikiWithDialog(application.mainWindow, application, False)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert application.wikiroot["Страница 1"] is not None


def test_open_03(application: Application, wiki: WikiDocument):
    """Opening a wiki keeps the selected page."""
    application.wikiroot = wiki
    application.selectedPage = wiki["Страница 2/Страница 3"]

    Tester.dialogTester.append(_select_file(wiki))
    openWikiWithDialog(application.mainWindow, application, False)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert application.selectedPage is not None
    assert application.selectedPage.title == "Страница 3"


def test_open_04(application: Application, wiki: WikiDocument):
    """Opening a wiki restores the selected page."""
    application.wikiroot = wiki
    application.selectedPage = wiki["Страница 2/Страница 3"]

    application.wikiroot = None
    application.selectedPage = None

    Tester.dialogTester.append(_select_file(wiki))
    openWikiWithDialog(application.mainWindow, application, False)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert application.selectedPage is not None
    assert application.selectedPage.title == "Страница 3"


def test_open_05(application: Application, wiki: WikiDocument):
    """Opening an invalid wiki leaves the current state intact."""
    application.wikiroot = wiki
    application.selectedPage = wiki["Страница 2/Страница 3"]

    Tester.dialogTester.append(_select_invalid_file(wiki))
    openWikiWithDialog(application.mainWindow, application, False)

    assert application.wikiroot is not None
    assert application.selectedPage is not None
    assert application.selectedPage.title == "Страница 3"


def test_open_06(application: Application, wiki: WikiDocument):
    """Open a wiki as read-only through the dialog."""
    application.wikiroot = None

    Tester.dialogTester.append(_select_file(wiki))
    openWikiWithDialog(application.mainWindow, application, True)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert application.wikiroot["Страница 1"] is not None
    assert application.wikiroot.readonly
    assert application.wikiroot["Страница 1"].readonly


def test_openwiki_01(application: Application, wiki: WikiDocument):
    """Open a wiki by its path."""
    application.wikiroot = None
    openWiki(wiki.path, application)

    assert application.wikiroot is not None
    assert application.selectedPage is None


def test_openwiki_02(application: Application, wiki: WikiDocument):
    """Open a wiki by the path to its settings file."""
    application.wikiroot = None
    openWiki(os.path.join(wiki.path, "__page.opt"), application)

    assert application.wikiroot is not None
    assert application.selectedPage is None


def test_find_page_01(application: Application):
    """Finding a page without a wiki returns None."""
    application.wikiroot = None
    page = findPage(application, None)

    assert page is None


def test_find_page_02(application: Application, wiki: WikiDocument):
    """Finding a page without a page id returns None."""
    application.wikiroot = wiki
    page = findPage(application, None)

    assert page is None


def test_find_page_03(application: Application, wiki: WikiDocument):
    """Find a page by its title."""
    application.wikiroot = wiki
    page = findPage(application, "Страница 1")

    assert page is not None
    assert page.title == "Страница 1"


def test_find_page_04(application: Application, wiki: WikiDocument):
    """Find a page by a relative subpath."""
    application.wikiroot = wiki
    page = findPage(application, "Страница 2/Страница 3")

    assert page is not None
    assert page.title == "Страница 3"


def test_find_page_05(application: Application, wiki: WikiDocument):
    """Find a page by an absolute subpath."""
    application.wikiroot = wiki
    page = findPage(application, "/Страница 2/Страница 3")

    assert page is not None
    assert page.title == "Страница 3"


def test_find_page_06(application: Application, wiki: WikiDocument):
    """Find a page by its UID."""
    application.wikiroot = wiki
    uid = wiki["/Страница 2/Страница 3"].getUid()

    page = findPage(application, uid)
    assert page is not None
    assert page.title == "Страница 3"


def test_find_page_07(application: Application, wiki: WikiDocument):
    """Find a page by a page:// UID."""
    application.wikiroot = wiki
    uid = wiki["/Страница 2/Страница 3"].getUid()
    uid = "page://" + uid

    page = findPage(application, uid)
    assert page is not None
    assert page.title == "Страница 3"
