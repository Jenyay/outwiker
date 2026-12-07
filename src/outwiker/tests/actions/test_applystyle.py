"""Tests for the action applying a style to the page branch."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, WikiPage, getPageHtmlPath
from outwiker.app.actions.applystyle import SetStyleToBranchAction
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.tester import Tester
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(autouse=True)
def clear_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


@pytest.fixture
def action_controller(ow_application: OutWikerApplication) -> ActionController:
    """
    Controller of the main window with all the actions registered.

    The tests take the actions from the registry, so the main window has to be
    created before the controller is read.
    """
    controller = ow_application.application.actionController
    assert controller is not None
    return controller


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Empty wiki opened in the application without the selected page.

    The application state is reset on teardown.
    """
    application.wikiroot = wikiroot
    application.selectedPage = None

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def _style_path(page: WikiPage | WikiDocument) -> Path:
    """Path of the style file created in the page directory."""
    return Path(page.path) / "__style.html"


def _select_second(dialog) -> int:
    """Select the second style in the dialog."""
    dialog.stylesCombo.SetSelection(1)
    return wx.ID_OK


def _select_default(dialog) -> int:
    """Select the default style in the dialog."""
    dialog.stylesCombo.SetSelection(0)
    return wx.ID_OK


def test_empty_wiki(action_controller: ActionController, wiki: WikiDocument) -> None:
    """The style is not created for an empty wiki."""
    Tester.dialogTester.append(_select_second)

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert not _style_path(wiki).exists()


def test_none_wiki(
    application: Application, action_controller: ActionController
) -> None:
    """The action does not fail when the wiki is not opened."""
    application.wikiroot = None

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)


def test_single_01(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The style is applied to all the pages when no page is selected."""
    WikiPageFactory().create(wiki, "Викистраница", [])
    page = wiki["Викистраница"]

    Tester.dialogTester.append(_select_second)

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert _style_path(page).exists()
    assert Path(getPageHtmlPath(page)).exists()


def test_single_02(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The style is applied to the selected page."""
    WikiPageFactory().create(wiki, "Викистраница", [])
    page = wiki["Викистраница"]

    application.selectedPage = page

    Tester.dialogTester.append(_select_second)

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert _style_path(page).exists()
    assert Path(getPageHtmlPath(page)).exists()


def test_single_03(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The default style does not create the style file."""
    WikiPageFactory().create(wiki, "Викистраница", [])
    page = wiki["Викистраница"]

    Tester.dialogTester.append(_select_default)

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert not _style_path(page).exists()


def test_single_04(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The applied style can be removed by selecting the default style."""
    WikiPageFactory().create(wiki, "Викистраница", [])
    page = wiki["Викистраница"]

    application.selectedPage = page

    Tester.dialogTester.append(_select_second)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert _style_path(page).exists()
    assert Path(getPageHtmlPath(page)).exists()

    Tester.dialogTester.append(_select_default)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert not _style_path(page).exists()


def test_multi_01(action_controller: ActionController, wiki: WikiDocument) -> None:
    """The style is applied to all the root pages."""
    WikiPageFactory().create(wiki, "Викистраница 1", [])
    WikiPageFactory().create(wiki, "Викистраница 2", [])

    page_1 = wiki["Викистраница 1"]
    page_2 = wiki["Викистраница 2"]

    Tester.dialogTester.append(_select_second)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert _style_path(page_1).exists()
    assert _style_path(page_2).exists()
    assert Path(getPageHtmlPath(page_1)).exists()
    assert Path(getPageHtmlPath(page_2)).exists()


def test_multi_02(action_controller: ActionController, wiki: WikiDocument) -> None:
    """The style is applied to the child pages too."""
    WikiPageFactory().create(wiki, "Викистраница 1", [])
    WikiPageFactory().create(wiki["Викистраница 1"], "Викистраница 2", [])

    page_1 = wiki["Викистраница 1"]
    page_2 = wiki["Викистраница 1/Викистраница 2"]

    Tester.dialogTester.append(_select_second)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert _style_path(page_1).exists()
    assert _style_path(page_2).exists()
    assert Path(getPageHtmlPath(page_1)).exists()
    assert Path(getPageHtmlPath(page_2)).exists()


def test_multi_03(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The style is applied to the branch of the selected page."""
    WikiPageFactory().create(wiki, "Викистраница 1", [])
    WikiPageFactory().create(wiki["Викистраница 1"], "Викистраница 2", [])

    page_1 = wiki["Викистраница 1"]
    page_2 = wiki["Викистраница 1/Викистраница 2"]

    application.selectedPage = page_1

    Tester.dialogTester.append(_select_second)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert _style_path(page_1).exists()
    assert _style_path(page_2).exists()
    assert Path(getPageHtmlPath(page_1)).exists()
    assert Path(getPageHtmlPath(page_2)).exists()


def test_multi_04(
    application: Application,
    action_controller: ActionController,
    wiki: WikiDocument,
) -> None:
    """The style is not applied to the siblings of the selected page."""
    WikiPageFactory().create(wiki, "Викистраница 1", [])
    WikiPageFactory().create(wiki, "Викистраница 2", [])

    page_1 = wiki["Викистраница 1"]
    page_2 = wiki["Викистраница 2"]

    application.selectedPage = page_1

    Tester.dialogTester.append(_select_second)
    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert _style_path(page_1).exists()
    assert not _style_path(page_2).exists()
    assert Path(getPageHtmlPath(page_1)).exists()


def test_multitype_01(action_controller: ActionController, wiki: WikiDocument) -> None:
    """The style is applied to the pages of all the types."""
    WikiPageFactory().create(wiki, "Викистраница", [])
    page = wiki["Викистраница"]

    TextPageFactory().create(page, "Текстовая страница", [])
    SearchPageFactory().create(page, "Страница поиска", [])
    HtmlPageFactory().create(page, "HTML-страница", [])

    Tester.dialogTester.append(_select_second)

    action_controller.getAction(SetStyleToBranchAction.stringId).run(None)

    assert Tester.dialogTester.count == 0
    assert _style_path(page).exists()
    assert Path(getPageHtmlPath(page)).exists()
