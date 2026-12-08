"""Tests for loading a wiki with errors."""

import datetime
import os
import shutil
from pathlib import Path

import pytest

from outwiker.api.core.tree import createNotesTree, loadNotesTree
from outwiker.core.attachment import Attachment
from outwiker.pages.text.textpage import TextPageFactory

INVALID_WIKI_PATH = "testdata/invalidwiki"


# Date used to restore the wiki pages after the tests
_DATE_DEFAULT = datetime.datetime(2020, 1, 1)


def test_invalid_wiki_root1(tmp_path: Path) -> None:
    """Test the handling of an error in the __page.opt file of the wiki root."""
    # Here the wiki will be created
    rootwiki = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(rootwiki, "Страница 1", [])
    factory.create(rootwiki["Страница 1"], "Страница 2", [])

    # Break the __page.opt file
    with open(os.path.join(rootwiki.path, "__page.opt"), "w") as fp:
        fp.write("wsfsdf sdf sdfasdfdsf \nasfasdsadf")

    loadNotesTree(tmp_path)


def test_invalid_wiki_root2(tmp_path: Path) -> None:
    """Test the handling of an error in the __page.opt file of the wiki root."""
    # Create the wiki in a folder that does not exist yet,
    # so the folder is created on the fly
    wiki_path = tmp_path / "wiki"
    rootwiki = createNotesTree(wiki_path)

    factory = TextPageFactory()
    factory.create(rootwiki, "Страница 1", [])
    factory.create(rootwiki["Страница 1"], "Страница 2", [])

    # Break the __page.opt file
    with open(os.path.join(rootwiki.path, "__page.opt"), "w") as fp:
        fp.write("[General]\naaa=xxx\n<<<<<<<<wsfsdf sdf sdfasdfdsf \nasfasdsadf")

    loadNotesTree(wiki_path)


def test_not_page() -> None:
    """Test the folders that are not pages."""
    wiki = loadNotesTree(INVALID_WIKI_PATH)
    page = wiki["Просто папка"]
    assert page is None


def test_empty_attaches() -> None:
    """Test the page without the folder with attaches."""
    wiki = loadNotesTree(INVALID_WIKI_PATH)
    page = wiki["Страница без аттачей"]
    assert len(Attachment(page).attachmentFull) == 0
    page.datetime = _DATE_DEFAULT


def test_empty_attaches_2(samplefiles_path: Path) -> None:
    """Attempt to attach files to a page without the __attach folder."""
    files = ["accept.png", "add.png", "anchor.png"]
    attaches = [str(samplefiles_path / fname) for fname in files]

    wiki = loadNotesTree(INVALID_WIKI_PATH)
    Attachment(wiki["Страница без аттачей"]).attach(attaches)

    assert len(Attachment(wiki["Страница без аттачей"]).attachmentFull) == 3

    # Remove the attached files
    attachPath = Attachment(wiki["Страница без аттачей"]).getAttachPath()
    shutil.rmtree(attachPath)
    wiki["Страница без аттачей"].datetime = _DATE_DEFAULT


def test_empty_content() -> None:
    """Test the page without the content file."""
    wiki = loadNotesTree(INVALID_WIKI_PATH)
    page = wiki["Страница без контента"]
    assert page.content == ""


def test_invalid_content() -> None:
    """Test the page with the broken content."""
    wiki = loadNotesTree(INVALID_WIKI_PATH)
    page = wiki["Испорченный content"]
    assert page.content == ""


def test_invalid_path() -> None:
    """Test the attempt to open a wiki that does not exist."""
    invalidpath = "../testsss/invalidwiki"
    with pytest.raises(OSError):
        loadNotesTree(invalidpath)
