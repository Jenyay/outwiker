"""Tests for dropping files to the text page editor."""

import os
from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.gui.editorfilesdroptarget import EditorFilesDropTarget
from outwiker.gui.texteditor import TextEditor
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def testpage(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiPage]:
    """Text page opened and selected in the application."""
    page = TextPageFactory().create(wikiroot, "Страница", [])
    application.wikiroot = wikiroot
    application.selectedPage = page

    yield page

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def editor(main_window: MainWindow, testpage: WikiPage) -> TextEditor:
    """Editor of the selected text page."""
    return main_window.pagePanel.pageView.GetEditor()


@pytest.fixture
def drop_target(editor: TextEditor) -> EditorFilesDropTarget:
    """Drop target of the page editor."""
    return editor.dropTarget


def _image_path(name: str) -> str:
    """Absolute path of the image used in the drag and drop tests."""
    return os.path.abspath(os.path.join("testdata", "images", name))


def test_drop_empty(editor: TextEditor, drop_target: EditorFilesDropTarget) -> None:
    """Dropping an empty list of files does not change the text."""
    files = []
    drop_target.OnDropFiles(0, 0, files)

    expected_text = ""
    assert editor.GetText() == expected_text


def test_drop_single_external(
    editor: TextEditor, drop_target: EditorFilesDropTarget
) -> None:
    """A single external file is inserted as a path."""
    files = [_image_path("icon.png")]
    drop_target.OnDropFiles(0, 0, files)

    expected_text = files[0]
    assert editor.GetText() == expected_text


def test_drop_several_external(
    editor: TextEditor, drop_target: EditorFilesDropTarget
) -> None:
    """Several external files are inserted as space separated paths."""
    files = [_image_path("icon.png"), _image_path("first.png")]
    drop_target.OnDropFiles(0, 0, files)

    expected_text = " ".join(files)
    assert editor.GetText() == expected_text


def test_drop_single_attach(
    editor: TextEditor,
    drop_target: EditorFilesDropTarget,
    testpage: WikiPage,
) -> None:
    """A single attached file is inserted as a file name."""
    attach = Attachment(testpage)
    attach.attach([_image_path("icon.png")])

    files = sorted(attach.attachmentFull)
    drop_target.OnDropFiles(0, 0, files)

    expected_text = "icon.png"
    assert editor.GetText() == expected_text


def test_drop_several_attach(
    editor: TextEditor,
    drop_target: EditorFilesDropTarget,
    testpage: WikiPage,
) -> None:
    """Several attached files are inserted as file names."""
    attach = Attachment(testpage)
    attach.attach([_image_path("icon.png"), _image_path("first.png")])

    files = sorted(attach.attachmentFull)
    drop_target.OnDropFiles(0, 0, files)

    expected_text = "first.png icon.png"
    assert editor.GetText() == expected_text


def test_drop_several_mixed(
    editor: TextEditor,
    drop_target: EditorFilesDropTarget,
    testpage: WikiPage,
) -> None:
    """The attached files and the external files are inserted together."""
    attach = Attachment(testpage)
    attach.attach([_image_path("first.png")])

    files = attach.attachmentFull + [_image_path("icon.png")]
    drop_target.OnDropFiles(0, 0, files)

    expected_text = "first.png " + _image_path("icon.png")
    assert editor.GetText() == expected_text
