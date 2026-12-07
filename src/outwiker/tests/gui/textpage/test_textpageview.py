"""Tests for the text page view."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.rootpagepanel import RootPagePanel
from outwiker.gui.texteditor import TextEditor
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.text.textpanel import TextPanel


@pytest.fixture
def wiki(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiDocument]:
    """Wiki with two text pages. It is not opened in the application."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница", [])
    factory.create(wikiroot, "Страница 2", [])

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


def _get_page_view(application: Application):
    return application.mainWindow.pagePanel.pageView


def _get_editor(application: Application) -> TextEditor:
    return _get_page_view(application).textEditor


def test_type(application: Application, wiki: WikiDocument):
    """The page view depends on the selected page."""
    application.wikiroot = wiki
    assert isinstance(_get_page_view(application), RootPagePanel)

    application.selectedPage = wiki["Страница"]
    assert isinstance(_get_page_view(application), TextPanel)

    application.selectedPage = wiki["Страница 2"]
    assert isinstance(_get_page_view(application), TextPanel)

    application.selectedPage = None
    assert isinstance(_get_page_view(application), RootPagePanel)


def test_cursor_position_01(application: Application, wiki: WikiDocument):
    """The cursor position is restored when the page is selected again."""
    application.wikiroot = wiki
    application.selectedPage = None

    wiki["Страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["Страница"]
    _get_editor(application).SetSelection(3, 3)

    application.selectedPage = None
    application.selectedPage = wiki["Страница"]
    assert _get_editor(application).GetCurrentPosition() == 3


def test_cursor_position_02(application: Application, wiki: WikiDocument):
    """The cursor position at the beginning of the page is restored."""
    application.wikiroot = wiki
    application.selectedPage = None

    wiki["Страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["Страница"]
    _get_editor(application).SetSelection(0, 0)

    application.selectedPage = None
    application.selectedPage = wiki["Страница"]
    assert _get_editor(application).GetCurrentPosition() == 0


def test_cursor_position_readonly_01(application: Application, wiki: WikiDocument):
    """The cursor position is not changed for a read-only wiki."""
    application.wikiroot = wiki
    application.selectedPage = None

    # Set the cursor to the third position in the source file
    wiki["Страница"].content = "Бла-бла-бла"
    application.selectedPage = wiki["Страница"]
    _get_editor(application).SetSelection(3, 3)
    application.selectedPage = None

    # Load the wiki in the read-only mode and change the cursor position
    wikiroot_ro = loadNotesTree(wiki.path, readonly=True)
    application.wikiroot = wikiroot_ro
    application.selectedPage = wikiroot_ro["Страница"]
    assert _get_editor(application).GetCurrentPosition() == 3
    _get_editor(application).SetSelection(0, 0)

    # The cursor position must not change after the return to the page
    application.selectedPage = None
    application.selectedPage = wikiroot_ro["Страница"]
    assert _get_editor(application).GetCurrentPosition() == 3
