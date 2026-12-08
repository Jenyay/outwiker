"""Tests for changes of pages made by external means."""

import os
from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree, loadNotesTree
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot(tmp_path) -> Iterator[WikiDocument]:
    """A wiki created in a temporary directory (a fresh one per test)."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    wikiroot["Страница 1"].content = "1234567"
    wikiroot["Страница 2/Страница 3"].content = "Абырвалг"
    wikiroot["Страница 2/Страница 3/Страница 4"].content = "Тарам-пам-пам"
    wikiroot["Страница 1/Страница 5"].content = "111111"

    wikiroot["Страница 1"].tags = ["метка 1"]
    wikiroot["Страница 2/Страница 3"].tags = ["метка 2", "метка 3"]
    wikiroot["Страница 2/Страница 3/Страница 4"].tags = [
        "метка 1",
        "метка 2",
        "метка 4",
    ]

    wikiroot["Страница 2/Страница 3/Страница 4"].icon = "testdata/images/feed.gif"

    yield wikiroot


def _change_content(page, new_content) -> None:
    page.content = new_content


def test_content_renamed_page(wikiroot: WikiDocument) -> None:
    page = wikiroot["Страница 1"]

    newtitle = "Новый заголовок"
    newpath = os.path.join(page.root.path, newtitle)

    os.renames(page.path, newpath)

    with pytest.raises(OSError):
        _change_content(page, "bla-bla-bla")


def test_tags_renamed_page(wikiroot: WikiDocument) -> None:
    page = wikiroot["Страница 1"]

    newtitle = "Новый заголовок"
    newpath = os.path.join(page.root.path, newtitle)

    os.renames(page.path, newpath)

    page.tags = ["bla-bla-bla"]
    assert os.path.exists(page.path)
    assert wikiroot["Страница 1"] == page


def test_reload_wiki(wikiroot: WikiDocument) -> None:
    page = wikiroot["Страница 1"]

    newtitle = "Новый заголовок"
    newpath = os.path.join(page.root.path, newtitle)

    os.renames(page.path, newpath)

    # Reload the wiki from the disk
    newroot = loadNotesTree(page.root.path)

    assert newroot["Страница 1"] is None
    assert newroot[newtitle] is not None
    assert newroot[newtitle].title == newtitle
