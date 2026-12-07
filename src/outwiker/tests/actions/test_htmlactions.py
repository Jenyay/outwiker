"""Tests for the actions of the HTML page editor."""

from collections.abc import Iterator

import pytest

from outwiker.actions.polyactionsid import (
    ALIGN_CENTER_STR_ID,
    ALIGN_JUSTIFY_STR_ID,
    ALIGN_LEFT_STR_ID,
    ALIGN_RIGHT_STR_ID,
    ANCHOR_STR_ID,
    BOLD_ITALIC_STR_ID,
    BOLD_STR_ID,
    CODE_STR_ID,
    HEADING_1_STR_ID,
    HEADING_2_STR_ID,
    HEADING_3_STR_ID,
    HEADING_4_STR_ID,
    HEADING_5_STR_ID,
    HEADING_6_STR_ID,
    HORLINE_STR_ID,
    IMAGE_STR_ID,
    ITALIC_STR_ID,
    LIST_BULLETS_STR_ID,
    LIST_NUMBERS_STR_ID,
    PREFORMAT_STR_ID,
    QUOTE_STR_ID,
    STRIKE_STR_ID,
    SUBSCRIPT_STR_ID,
    SUPERSCRIPT_STR_ID,
    UNDERLINE_STR_ID,
)
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.texteditor import TextEditor
from outwiker.pages.html.htmlpage import HtmlPageFactory


@pytest.fixture
def turn_syntax() -> list[tuple[str, str, str]]:
    """Actions that wrap the text with the opening and closing syntax."""
    return [
        (BOLD_STR_ID, "<b>", "</b>"),
        (ITALIC_STR_ID, "<i>", "</i>"),
        (BOLD_ITALIC_STR_ID, "<b><i>", "</i></b>"),
        (UNDERLINE_STR_ID, "<u>", "</u>"),
        (STRIKE_STR_ID, "<strike>", "</strike>"),
        (SUBSCRIPT_STR_ID, "<sub>", "</sub>"),
        (SUPERSCRIPT_STR_ID, "<sup>", "</sup>"),
        (ALIGN_LEFT_STR_ID, '<div align="left">', "</div>"),
        (ALIGN_CENTER_STR_ID, '<div align="center">', "</div>"),
        (ALIGN_RIGHT_STR_ID, '<div align="right">', "</div>"),
        (ALIGN_JUSTIFY_STR_ID, '<div align="justify">', "</div>"),
        (HEADING_1_STR_ID, "<h1>", "</h1>"),
        (HEADING_2_STR_ID, "<h2>", "</h2>"),
        (HEADING_3_STR_ID, "<h3>", "</h3>"),
        (HEADING_4_STR_ID, "<h4>", "</h4>"),
        (HEADING_5_STR_ID, "<h5>", "</h5>"),
        (HEADING_6_STR_ID, "<h6>", "</h6>"),
        (PREFORMAT_STR_ID, "<pre>", "</pre>"),
        (CODE_STR_ID, "<code>", "</code>"),
        (ANCHOR_STR_ID, '<a name="', '"></a>'),
        (QUOTE_STR_ID, "<blockquote>", "</blockquote>"),
        (IMAGE_STR_ID, '<img src="', '"/>'),
    ]


@pytest.fixture
def replace_syntax() -> list[tuple[str, str]]:
    """Actions that replace the selected text."""
    return [
        (HORLINE_STR_ID, "<hr>"),
    ]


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
    Wiki with the test HTML page and the temporary page opened.

    The test page is selected. The application state is reset on teardown.
    """
    factory = HtmlPageFactory()
    factory.create(wikiroot, "HTML-страница", [])
    factory.create(wikiroot, "temp", [])

    application.wikiroot = wikiroot
    application.selectedPage = wikiroot["HTML-страница"]

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def test_page(wiki: WikiDocument) -> WikiPage:
    """Page whose content is changed by the tests."""
    return wiki["HTML-страница"]


@pytest.fixture
def temp_page(wiki: WikiDocument) -> WikiPage:
    """
    Page used to switch away from the test page.

    None could be used instead of the temporary page, but then the program
    would have to destroy and create the toolbars on each switch, which is
    slow.
    """
    return wiki["temp"]


def _get_editor(application: Application) -> TextEditor:
    """Editor of the currently opened page."""
    return application.mainWindow.pagePanel.pageView.codeEditor


def _select_test_page(
    application: Application,
    test_page: WikiPage,
    temp_page: WikiPage,
    content: str,
) -> None:
    """Set the content of the test page and make it current."""
    application.selectedPage = temp_page
    test_page.content = content
    application.selectedPage = test_page


def _run_action(action_controller: ActionController, action_str: str) -> None:
    """Run the action with the given identifier."""
    action_controller.getAction(action_str).run(None)


def test_turn_syntax_empty(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    turn_syntax: list[tuple[str, str, str]],
) -> None:
    """The syntax is inserted into an empty editor."""
    for action_str, begin, end in turn_syntax:
        _select_test_page(application, test_page, temp_page, "")

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == begin + end


def test_turn_syntax_selected_all(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    turn_syntax: list[tuple[str, str, str]],
) -> None:
    """The whole text is wrapped with the syntax."""
    text = "Бла-бла-бла"

    for action_str, begin, end in turn_syntax:
        _select_test_page(application, test_page, temp_page, text)

        _get_editor(application).SetSelection(0, len(text))

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == begin + text + end


def test_turn_syntax_selected_part(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    turn_syntax: list[tuple[str, str, str]],
) -> None:
    """The selected part of the text is wrapped with the syntax."""
    text = "Бла-бла-бла"

    for action_str, begin, end in turn_syntax:
        _select_test_page(application, test_page, temp_page, text)

        _get_editor(application).SetSelection(4, 7)

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == f"Бла-{begin}бла{end}-бла"


def test_replace_syntax_empty(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    replace_syntax: list[tuple[str, str]],
) -> None:
    """The syntax replaces the content of an empty editor."""
    for action_str, syntax in replace_syntax:
        _select_test_page(application, test_page, temp_page, "")

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == syntax


def test_replace_syntax_selected_all(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    replace_syntax: list[tuple[str, str]],
) -> None:
    """The syntax replaces the whole text."""
    text = "Бла-бла-бла"

    for action_str, syntax in replace_syntax:
        _select_test_page(application, test_page, temp_page, text)

        _get_editor(application).SetSelection(0, len(text))

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == syntax


def test_replace_syntax_selected_part(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
    replace_syntax: list[tuple[str, str]],
) -> None:
    """The syntax replaces the selected part of the text."""
    text = "Бла-бла-бла"

    for action_str, syntax in replace_syntax:
        _select_test_page(application, test_page, temp_page, text)

        _get_editor(application).SetSelection(4, 7)

        _run_action(action_controller, action_str)
        assert _get_editor(application).GetText() == f"Бла-{syntax}-бла"


def test_list_bullets_empty(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
) -> None:
    """The bulleted list is inserted into an empty editor."""
    result = """<ul>
<li></li>
</ul>"""

    _select_test_page(application, test_page, temp_page, "")

    _run_action(action_controller, LIST_BULLETS_STR_ID)
    assert _get_editor(application).GetText() == result


def test_list_numbers_empty(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
) -> None:
    """The numbered list is inserted into an empty editor."""
    result = """<ol>
<li></li>
</ol>"""

    _select_test_page(application, test_page, temp_page, "")

    _run_action(action_controller, LIST_NUMBERS_STR_ID)
    assert _get_editor(application).GetText() == result


def test_list_bullets_selected_all(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
) -> None:
    """The whole text is turned into a bulleted list."""
    text = """йцкуйцук
укеуке
ывапвыап
ывапвыапыап
ывапываппа"""

    result = """<ul>
<li>йцкуйцук</li>
<li>укеуке</li>
<li>ывапвыап</li>
<li>ывапвыапыап</li>
<li>ывапываппа</li>
</ul>"""

    _select_test_page(application, test_page, temp_page, text)

    _get_editor(application).SetSelection(0, len(text))

    _run_action(action_controller, LIST_BULLETS_STR_ID)
    assert _get_editor(application).GetText() == result


def test_list_numbers_selected_all(
    application: Application,
    action_controller: ActionController,
    test_page: WikiPage,
    temp_page: WikiPage,
) -> None:
    """The whole text is turned into a numbered list."""
    text = """йцкуйцук
укеуке
ывапвыап
ывапвыапыап
ывапываппа"""

    result = """<ol>
<li>йцкуйцук</li>
<li>укеуке</li>
<li>ывапвыап</li>
<li>ывапвыапыап</li>
<li>ывапываппа</li>
</ol>"""

    _select_test_page(application, test_page, temp_page, text)

    _get_editor(application).SetSelection(0, len(text))

    _run_action(action_controller, LIST_NUMBERS_STR_ID)
    assert _get_editor(application).GetText() == result
