"""Tests for loading of the notes trees and the attached files."""

import os
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree, loadNotesTree
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.config import StringOption
from outwiker.pages.html.defines import PAGE_TYPE_STRING as HTML_TS
from outwiker.pages.search.defines import PAGE_TYPE_STRING as SEARCH_TS
from outwiker.pages.text.defines import PAGE_TYPE_STRING as TEXT_TS
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.defines import PAGE_TYPE_STRING as WIKI_TS

SAMPLE_WIKI_PATH = "testdata/samplewiki"


def _get_full_attach_path(
    wiki: WikiDocument, page_subpath: str, fnames: list[str]
) -> list[str]:
    """
    Build the list of the full paths to the attached files.

    wiki -- the loaded wiki
    pageSubpath -- the path to the page
    fnames -- the file names
    """
    attach_path = os.path.join(Attachment(wiki[page_subpath]).getAttachPath())
    return [os.path.join(attach_path, fname) for fname in fnames]


@pytest.fixture
def root(wiki_copy: Callable[[str], Path]) -> WikiDocument:
    """Wiki loaded from a copy of the testdata/samplewiki directory."""
    return loadNotesTree(wiki_copy(SAMPLE_WIKI_PATH))


def test_load_wiki(root: WikiDocument) -> None:
    assert len(root) == 7


def test_invalid_encoding(root: WikiDocument) -> None:
    # Reading the content triggers loading of the file with the invalid encoding
    _content = root["invalid encoding"].content
    assert len(root["invalid encoding"].tags) == 1


def test_pages_access(root: WikiDocument) -> None:
    """
    Check the access to the separate pages and
    the correctness of the title setting.
    """
    assert root["page 4"].title == "page 4"

    assert root["Страница 1"].title == "Страница 1"

    assert root["стрАниЦа 3"].title == "Страница 3"

    assert root["Страница 1/Страница 2"].title == "Страница 2"

    assert root["СтраНица 1/стРаниЦА 2/СтраНицА 5"].title == "Страница 5"

    assert root["Страница 1"]["Страница 2"].title == "Страница 2"

    assert root["Страница 111"] is None
    assert root["/"] == root


def test_page_access_2(root: WikiDocument) -> None:
    assert root["Страница 1"]["Страница 2"] == root["Страница 1/Страница 2"]

    assert (
        root["СтраНица 1"]["стРаниЦА 2/СтраНицА 5"]
        == root["СтраНица 1/стРаниЦА 2/СтраНицА 5"]
    )


def test_page_access_3(root: WikiDocument) -> None:
    assert root["Страница 1"]["/Страница 1/Страница 2"] == root["Страница 1/Страница 2"]

    assert (
        root["СтраНица 1"]["/СтраНица 1/стРаниЦА 2/СтраНицА 5"]
        == root["СтраНица 1/стРаниЦА 2/СтраНицА 5"]
    )


def test_access_root(root: WikiDocument) -> None:
    assert root["Страница 1"]["/"] == root


def test_page_type(root: WikiDocument) -> None:
    assert root["Типы страниц/HTML-страница"].getTypeString() == HTML_TS

    assert root["Типы страниц/wiki-страница"].getTypeString() == WIKI_TS

    assert root["Типы страниц/Страница поиска"].getTypeString() == SEARCH_TS

    assert root["Типы страниц/Текстовая страница"].getTypeString() == TEXT_TS


def test_pages_parent(root: WikiDocument) -> None:
    """
    Check the access to the separate pages and the correctness
    of the parent setting.
    """
    assert root["page 4"].parent == root
    assert root["Страница 1"].parent == root
    assert root["Страница 1/Страница 2"].parent == root["Страница 1"]
    assert (
        root["Страница 1/Страница 2/Страница 5"].parent == root["Страница 1/Страница 2"]
    )

    assert root.parent is None


def test_pages_path(root: WikiDocument) -> None:
    """
    Check the correctness of the paths to the pages.
    """
    assert root["page 4"].path == os.path.join(root.path, "page 4")
    assert root["Страница 1"].path == os.path.join(root.path, "Страница 1")
    assert root["Страница 3"].path == os.path.join(root.path, "Страница 3")

    fullpath = os.path.join(root.path, "Страница 1")
    fullpath = os.path.join(fullpath, "Страница 2")

    assert root["Страница 1/Страница 2"].path == fullpath


def test_tags(root: WikiDocument) -> None:
    assert "тест" in root["Страница 1"].tags
    assert "test" in root["Страница 1"].tags, root["Страница 1"].tags
    assert "двойной тег" in root["Страница 1"].tags
    assert len(root["Страница 1"].tags) == 3

    assert "test" in root["Страница 1/Страница 2"].tags
    assert len(root["Страница 1/Страница 2"].tags) == 1

    assert "test" in root["Страница 3"].tags
    assert "тест" in root["Страница 3"].tags
    assert len(root["Страница 3"].tags) == 2

    assert len(root["page 4"].tags) == 0
    assert len(root["page 5"].tags) == 0


def test_types(root: WikiDocument) -> None:
    assert root["Страница 1"].getTypeString() == HTML_TS
    assert root["Страница 1/Страница 2"].getTypeString() == TEXT_TS
    assert root["Страница 3"].getTypeString() == HTML_TS
    assert root["page 4"].getTypeString() == TEXT_TS
    assert root["Страница 1/Страница 2/Страница 5"].getTypeString() == TEXT_TS


def test_children(root: WikiDocument) -> None:
    assert len(root["Страница 1"].children) == 1
    assert root["Страница 1"].children[0] == root["Страница 1/Страница 2"]

    assert len(root["Страница 1/Страница 2"].children) == 2
    assert len(root["Страница 3"].children) == 0
    assert len(root["page 4"].children) == 0


def test_icons(root: WikiDocument) -> None:
    assert os.path.basename(root["Страница 1"].icon) == "__icon.png"
    assert os.path.basename(root["Страница 1/Страница 2"].icon) == "__icon.gif"
    assert root["Страница 3"].icon is None


def test_params(root: WikiDocument) -> None:
    type_option = StringOption(root["Страница 1"].params, "General", "type", "")
    tags_option = StringOption(root["Страница 1"].params, "General", "tags", "")

    assert type_option.value == "html"
    assert tags_option.value == "Тест, test, двойной тег"


def test_get_root(root: WikiDocument) -> None:
    assert root["Страница 1"].root == root
    assert root["Страница 1/Страница 2/Страница 5"].root == root


def test_subpath_01(root: WikiDocument) -> None:
    assert root["Страница 1"].subpath == "Страница 1"

    assert (
        root["Страница 1/Страница 2/Страница 5"].subpath
        == "Страница 1/Страница 2/Страница 5"
    )


def test_subpath_02(root: WikiDocument) -> None:
    page = root["Страница 1"]
    assert page[""] is None


def test_subpath_parent_01(root: WikiDocument) -> None:
    page = root["Страница 1/Страница 2/Страница 5"]
    assert page[".."] == root["Страница 1/Страница 2"]


def test_subpath_parent_02(root: WikiDocument) -> None:
    page = root["Страница 1/Страница 2"]
    assert page[".."] == root["Страница 1"]


def test_subpath_parent_03(root: WikiDocument) -> None:
    page = root["Страница 1"]
    assert page[".."] == root


def test_subpath_parent_04(root: WikiDocument) -> None:
    page = root
    assert page[".."] is None


def test_subpath_parent_05(root: WikiDocument) -> None:
    page = root["Страница 1"]
    assert page["../.."] is None


def test_subpath_parent_06(root: WikiDocument) -> None:
    page = root
    assert page["../.."] is None


def test_is_child_1(root: WikiDocument) -> None:
    assert root.isChild(root["Страница 1"])


def test_is_child_2(root: WikiDocument) -> None:
    assert root.isChild(root)


def test_is_child_3(root: WikiDocument) -> None:
    assert root["Страница 1"].isChild(root["Страница 1/Страница 2/Страница 5"])


def test_sub_wiki_as_root(wiki_copy: Callable[[str], Path]) -> None:
    """Open a subpage of the wiki as a full wiki."""
    path = os.path.join(wiki_copy(SAMPLE_WIKI_PATH), "Страница 1")
    root = loadNotesTree(path)

    assert len(root) == 1
    assert root["Страница 2"].title == "Страница 2"


@pytest.fixture
def application() -> Iterator[Application]:
    """Bare application without initialization, isolated per test."""
    application = Application()
    application.wikiroot = None

    yield application

    application.wikiroot = None


@pytest.fixture
def wiki(application: Application, tmp_path: Path) -> Iterator[WikiDocument]:
    """Wiki with a tree of text pages, isolated per test."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    application.wikiroot = wikiroot

    yield wikiroot

    application.wikiroot = None


def test_event(
    application: Application, wiki: WikiDocument, samplefiles_path: Path
) -> None:
    senders = []

    def on_attach_list_changed(sender, params):
        senders.append(sender)

    application.onAttachListChanged += on_attach_list_changed

    page1 = "Страница 1"
    page3 = "Страница 2/Страница 3"

    files = ["accept.png", "add.png", "anchor.png"]
    full_files_path = [str(samplefiles_path / fname) for fname in files]

    # Attach the files to two pages
    Attachment(wiki[page1]).attach(full_files_path)

    assert len(senders) == 1
    assert senders[-1] == wiki[page1]

    Attachment(wiki[page3]).attach([full_files_path[0], full_files_path[1]])

    assert len(senders) == 2
    assert senders[-1] == wiki[page3]

    application.onAttachListChanged -= on_attach_list_changed


def test_attach(
    application: Application, wiki: WikiDocument, samplefiles_path: Path
) -> None:
    page1 = "Страница 1"
    page3 = "Страница 2/Страница 3"

    files = ["accept.png", "add.png", "anchor.png"]
    full_files_path = [str(samplefiles_path / fname) for fname in files]

    # Attach the files to two pages
    Attachment(wiki[page1]).attach(full_files_path)
    Attachment(wiki[page3]).attach([full_files_path[0], full_files_path[1]])

    # Reload the wiki
    loaded_wiki = loadNotesTree(wiki.path)

    # Check that the files are attached to the pages they were attached to
    assert len(Attachment(loaded_wiki[page1]).attachmentFull) == 3
    assert len(Attachment(loaded_wiki[page3]).attachmentFull) == 2
    assert len(Attachment(loaded_wiki["Страница 2"]).attachmentFull) == 0

    # Check the paths to the attached files
    attach_path_page1 = _get_full_attach_path(loaded_wiki, page1, files)
    attach_path_page3 = _get_full_attach_path(loaded_wiki, page3, files)

    assert attach_path_page1[0] in Attachment(loaded_wiki[page1]).attachmentFull
    assert attach_path_page1[1] in Attachment(loaded_wiki[page1]).attachmentFull
    assert attach_path_page1[2] in Attachment(loaded_wiki[page1]).attachmentFull

    assert attach_path_page3[0] in Attachment(loaded_wiki[page3]).attachmentFull
    assert attach_path_page3[1] in Attachment(loaded_wiki[page3]).attachmentFull


def test_attach_2(
    application: Application, wiki: WikiDocument, samplefiles_path: Path
) -> None:
    page1 = "Страница 1"
    page3 = "Страница 2/Страница 3"

    files = ["accept.png", "add.png", "anchor.png"]
    full_files_path = [str(samplefiles_path / fname) for fname in files]

    # Attach the files to two pages
    Attachment(wiki[page1]).attach(full_files_path)
    Attachment(wiki[page3]).attach([full_files_path[0], full_files_path[1]])

    # Check that the files are attached to the pages they were attached to
    assert len(Attachment(wiki[page1]).attachmentFull) == 3
    assert len(Attachment(wiki[page3]).attachmentFull) == 2
    assert len(Attachment(wiki["Страница 2"]).attachmentFull) == 0

    # Check the paths to the attached files
    attach_path_page1 = _get_full_attach_path(wiki, page1, files)
    attach_path_page3 = _get_full_attach_path(wiki, page3, files)

    assert attach_path_page1[0] in Attachment(wiki[page1]).attachmentFull
    assert attach_path_page1[1] in Attachment(wiki[page1]).attachmentFull
    assert attach_path_page1[2] in Attachment(wiki[page1]).attachmentFull

    assert attach_path_page3[0] in Attachment(wiki[page3]).attachmentFull
    assert attach_path_page3[1] in Attachment(wiki[page3]).attachmentFull
