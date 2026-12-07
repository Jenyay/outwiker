"""Tests for the action inserting the current date."""

from collections.abc import Iterator
from datetime import datetime

import pytest
import wx

from outwiker.actions.polyactionsid import CURRENT_DATE
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.pages.html.htmlpage import HtmlPageFactory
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
    main_window: MainWindow,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """
    Wiki with the empty wiki page and HTML page, the wiki page is selected.

    The application state is reset on teardown.
    """
    WikiPageFactory().create(wikiroot, "Викистраница", [])
    HtmlPageFactory().create(wikiroot, "HTML", [])

    wikiroot["Викистраница"].content = ""

    application.wikiroot = wikiroot

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def wiki_page(wiki: WikiDocument) -> WikiPage:
    """Wiki page where the date command is inserted."""
    return wiki["Викистраница"]


@pytest.fixture
def html_page(wiki: WikiDocument) -> WikiPage:
    """
    Page checked by the HTML test.
    """
    return wiki["HTML"]


def _set_format_semicolon(dialog) -> int:
    """Set the date format with the semicolons."""
    dialog.Value = "%d; %m; %Y"
    return wx.ID_OK


def _set_format_cancel(dialog) -> int:
    """Set the date format and cancel the dialog."""
    dialog.Value = "%d; %m; %Y"
    return wx.ID_CANCEL


def _set_format_empty(dialog) -> int:
    """Set the empty date format."""
    dialog.Value = ""
    return wx.ID_OK


def _save_page(application: Application, page: WikiPage) -> None:
    """Switch the page away and back to save its content."""
    application.selectedPage = None
    application.selectedPage = page


def test_insert_date_01_wiki(
    application: Application,
    action_controller: ActionController,
    wiki_page,
) -> None:
    """The current date with the format from the dialog is inserted into the wiki page."""
    application.selectedPage = wiki_page
    Tester.dialogTester.append(_set_format_semicolon)

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, wiki_page)

    right_result = datetime.now().strftime("%d; %m; %Y")

    assert wiki_page.content == right_result
    assert Tester.dialogTester.count == 0


def test_insert_date_01_html(
    application: Application,
    action_controller: ActionController,
    html_page,
) -> None:
    """The current date with the format from the dialog is inserted into the HTML page."""
    application.selectedPage = html_page

    Tester.dialogTester.append(_set_format_semicolon)

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, html_page)

    right_result = datetime.now().strftime("%d; %m; %Y")

    assert html_page.content == right_result
    assert Tester.dialogTester.count == 0


def test_insert_date_02_cancel(
    application: Application,
    action_controller: ActionController,
    wiki_page,
) -> None:
    """The date is not inserted when the dialog is cancelled."""
    application.selectedPage = wiki_page
    Tester.dialogTester.append(_set_format_cancel)

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, wiki_page)

    assert wiki_page.content == ""
    assert Tester.dialogTester.count == 0


def test_insert_date_03_empty(
    application: Application,
    action_controller: ActionController,
    wiki_page,
) -> None:
    """The date is not inserted for the empty format."""
    application.selectedPage = wiki_page
    Tester.dialogTester.append(_set_format_empty)

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, wiki_page)

    assert wiki_page.content == ""
    assert Tester.dialogTester.count == 0


def test_config_01(
    application: Application,
    action_controller: ActionController,
    wiki_page,
) -> None:
    """The date format stored in the config is used by default."""
    config = GeneralGuiConfig(application.config)
    config.recentDateTimeFormat.value = "%d - %m - %Y"
    application.selectedPage = wiki_page
    Tester.dialogTester.appendOk()

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, wiki_page)

    right_result = datetime.now().strftime("%d - %m - %Y")

    assert wiki_page.content == right_result
    assert Tester.dialogTester.count == 0


def test_config_02_ignore(
    application: Application,
    action_controller: ActionController,
    wiki_page,
) -> None:
    """The format from the dialog overrides the config value."""
    config = GeneralGuiConfig(application.config)
    config.recentDateTimeFormat.value = "%d - %m - %Y"
    application.selectedPage = wiki_page
    Tester.dialogTester.append(_set_format_semicolon)

    action_controller.getAction(CURRENT_DATE).run(None)

    _save_page(application, wiki_page)

    right_result = datetime.now().strftime("%d; %m; %Y")

    assert wiki_page.content == right_result
    assert Tester.dialogTester.count == 0
