import pytest

from outwiker.api.core.tree import loadNotesTree
from outwiker.core.tree import WikiDocument
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages used by the tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Page 1", [])
    factory.create(wikiroot, "Page 2", [])
    factory.create(wikiroot["Page 2"], "Page 3", [])
    factory.create(wikiroot["Page 2/Page 3"], "Page 4", [])
    return wikiroot


def test_default(wikiroot_with_pages: WikiDocument):
    assert not wikiroot_with_pages.isExpanded()
    assert not wikiroot_with_pages["Page 1"].isExpanded()
    assert not wikiroot_with_pages["Page 2"].isExpanded()
    assert not wikiroot_with_pages["Page 2/Page 3"].isExpanded()
    assert not wikiroot_with_pages["Page 2/Page 3/Page 4"].isExpanded()


def test_toggle_expand(wikiroot_with_pages: WikiDocument):
    pages = [
        wikiroot_with_pages,
        wikiroot_with_pages["Page 1"],
        wikiroot_with_pages["Page 2"],
        wikiroot_with_pages["Page 2/Page 3"],
        wikiroot_with_pages["Page 2/Page 3/Page 4"],
    ]
    for page in pages:
        assert not page.isExpanded()

        page.expand(True)
        assert page.isExpanded()

        page.expand(False)
        assert not page.isExpanded()


def test_expand_load(wikiroot_with_pages: WikiDocument):
    wikiroot_with_pages["Page 1"].expand(True)
    wikiroot_with_pages["Page 2"].expand(True)
    wikiroot_with_pages["Page 2/Page 3/Page 4"].expand(True)
    wikiroot_with_pages.save()

    loaded_wiki = loadNotesTree(wikiroot_with_pages.path)

    assert loaded_wiki["Page 1"].isExpanded()
    assert loaded_wiki["Page 2"].isExpanded()
    assert not loaded_wiki["Page 2/Page 3"].isExpanded()
    assert loaded_wiki["Page 2/Page 3/Page 4"].isExpanded()


def test_expand_loaded(wikiroot_with_pages: WikiDocument):
    loaded_wiki = loadNotesTree(wikiroot_with_pages.path)

    loaded_wiki["Page 1"].expand(True)
    loaded_wiki["Page 2"].expand(True)
    loaded_wiki["Page 2/Page 3/Page 4"].expand(True)
    loaded_wiki.save()

    loaded_wiki_2 = loadNotesTree(wikiroot_with_pages.path)

    assert loaded_wiki_2["Page 1"].isExpanded()
    assert loaded_wiki_2["Page 2"].isExpanded()
    assert not loaded_wiki_2["Page 2/Page 3"].isExpanded()
    assert loaded_wiki_2["Page 2/Page 3/Page 4"].isExpanded()


def test_expand_readonly(wikiroot_with_pages: WikiDocument):
    loaded_wiki = loadNotesTree(wikiroot_with_pages.path, readonly=True)

    loaded_wiki["Page 1"].expand(True)
    loaded_wiki["Page 2"].expand(True)
    loaded_wiki["Page 2/Page 3/Page 4"].expand(True)

    assert loaded_wiki["Page 1"].isExpanded()
    assert loaded_wiki["Page 2"].isExpanded()
    assert not loaded_wiki["Page 2/Page 3"].isExpanded()
    assert loaded_wiki["Page 2/Page 3/Page 4"].isExpanded()
    loaded_wiki.save()

    loaded_wiki_2 = loadNotesTree(wikiroot_with_pages.path)

    assert not loaded_wiki_2["Page 1"].isExpanded()
    assert not loaded_wiki_2["Page 2"].isExpanded()
    assert not loaded_wiki_2["Page 2/Page 3"].isExpanded()
    assert not loaded_wiki_2["Page 2/Page 3/Page 4"].isExpanded()
