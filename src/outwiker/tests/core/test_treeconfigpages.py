"""Tests for the parameters of the pages and of the wiki as a whole."""

import os.path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree, loadNotesTree
from outwiker.core.config import StringOption
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the tree of pages used in the configuration tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    return wikiroot


def test_set_root_params(wikiroot_with_pages: WikiDocument) -> None:
    param = StringOption(wikiroot_with_pages.params, "TestSection_1", "value1", "")
    param.value = "Значение 1"

    assert param.value == "Значение 1"

    # Read the wiki again and check the assigned parameter
    wiki = createNotesTree(wikiroot_with_pages.path)

    param_new = StringOption(wiki.params, "TestSection_1", "value1", "")
    assert param_new.value == "Значение 1"


def test_set_page_params(wikiroot_with_pages: WikiDocument) -> None:
    param = StringOption(
        wikiroot_with_pages["Страница 1"].params, "TestSection_1", "value1", ""
    )
    param.value = "Значение 1"

    param2 = StringOption(
        wikiroot_with_pages["Страница 1"].params, "TestSection_1", "value1", ""
    )
    assert param.value == "Значение 1"
    assert param2.value == "Значение 1"

    # Read the wiki again and check the assigned parameter
    wiki = loadNotesTree(wikiroot_with_pages.path)
    param3 = StringOption(wiki["Страница 1"].params, "TestSection_1", "value1", "")

    assert param3.value == "Значение 1"


def test_subwiki_params(wikiroot_with_pages: WikiDocument) -> None:
    """
    Check that setting the page parameters as a full-fledged wiki
    does not break the initial parameters.
    """
    param = StringOption(
        wikiroot_with_pages["Страница 1"].params, "TestSection_1", "value1", ""
    )
    param.value = "Значение 1"

    path = os.path.join(wikiroot_with_pages.path, "Страница 1")
    subwiki = loadNotesTree(path)

    subwikiparam = StringOption(subwiki.params, "TestSection_1", "value1", "")
    assert subwikiparam.value == "Значение 1"

    # Add a new parameter
    subwikiparam1 = StringOption(subwiki.params, "TestSection_1", "value1", "")
    subwikiparam2 = StringOption(subwiki.params, "TestSection_2", "value2", "")
    subwikiparam2.value = "Значение 2"

    assert subwikiparam1.value == "Значение 1"
    assert subwikiparam2.value == "Значение 2"

    # Read the wiki once more just in case
    wiki = loadNotesTree(wikiroot_with_pages.path)

    wikiparam1 = StringOption(
        wiki["Страница 1"].params, "TestSection_1", "value1", ""
    )
    wikiparam2 = StringOption(
        wiki["Страница 1"].params, "TestSection_2", "value2", ""
    )

    assert wikiparam1.value == "Значение 1"
    assert wikiparam2.value == "Значение 2"
