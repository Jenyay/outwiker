"""Tests for the page factories."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import loadNotesTree
from outwiker.core.factory import PageFactory
from outwiker.core.factoryselector import FactorySelector
from outwiker.core.init import init_page_factories
from outwiker.core.tree import PageAdapter
from outwiker.gui.unknownpagetype import UnknownPageTypeFactory
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.text.textpanel import TextPanel
from outwiker.pages.wiki.wikipage import WikiPageFactory

TEST_PAGE_TYPE_STRING = "testpage"

SAMPLE_WIKI_PATH = "testdata/samplewiki"


class ExamplePageAdapter(PageAdapter):
    """Class of the test pages."""

    def getTypeString(self):
        return TEST_PAGE_TYPE_STRING


class ExamplePageFactory(PageFactory):
    """
    Class of the factory for testing.

    This factory is used to create the "testedPage" page type which is
    actually the same text page as TextWikiPage.
    """

    @property
    def title(self):
        """Page title shown to the user."""
        return "Test Page"

    def getPageView(self, parent, application):
        """Return the control that displays and edits the page."""
        return TextPanel(parent, application)

    def getPrefPanels(self, parent):
        return []

    def getPageTypeString(self):
        return TEST_PAGE_TYPE_STRING

    def createPageAdapter(self, page):
        return ExamplePageAdapter(page)


@pytest.fixture(autouse=True)
def page_factories() -> Iterator[None]:
    """Initialize the page factories before each test and reset them after."""
    init_page_factories()

    yield

    FactorySelector.reset()


def test_selection(wiki_copy: Callable[[str], Path]) -> None:
    wikiroot = loadNotesTree(wiki_copy(SAMPLE_WIKI_PATH))

    html_page = wikiroot["Типы страниц/HTML-страница"]
    assert (
        type(FactorySelector.getFactory(html_page.getTypeString())) is HtmlPageFactory
    )

    text_page = wikiroot["Типы страниц/Текстовая страница"]
    assert (
        type(FactorySelector.getFactory(text_page.getTypeString())) is TextPageFactory
    )

    wiki_page = wikiroot["Типы страниц/wiki-страница"]
    assert (
        type(FactorySelector.getFactory(wiki_page.getTypeString())) is WikiPageFactory
    )

    search_page = wikiroot["Типы страниц/Страница поиска"]
    assert (
        type(FactorySelector.getFactory(search_page.getTypeString()))
        is SearchPageFactory
    )

    test_page = wikiroot["Типы страниц/TestPage"]
    assert (
        type(FactorySelector.getFactory(test_page.getTypeString()))
        is UnknownPageTypeFactory
    )


def test_add_factory(wiki_copy: Callable[[str], Path]) -> None:
    FactorySelector.addFactory(ExamplePageFactory())

    wikiroot = loadNotesTree(wiki_copy(SAMPLE_WIKI_PATH))

    test_page = wikiroot["Типы страниц/TestPage"]
    assert (
        type(FactorySelector.getFactory(test_page.getTypeString()))
        is ExamplePageFactory
    )


def test_remove_factory_01(wiki_copy: Callable[[str], Path]) -> None:
    FactorySelector.removeFactory(WikiPageFactory().getPageTypeString())

    wikiroot = loadNotesTree(wiki_copy(SAMPLE_WIKI_PATH))

    wiki_page = wikiroot["Типы страниц/wiki-страница"]
    assert (
        type(FactorySelector.getFactory(wiki_page.getTypeString()))
        is UnknownPageTypeFactory
    )


def test_remove_factory_02(wiki_copy: Callable[[str], Path]) -> None:
    wikiroot = loadNotesTree(wiki_copy(SAMPLE_WIKI_PATH))

    FactorySelector.removeFactory(WikiPageFactory().getPageTypeString())

    wiki_page = wikiroot["Типы страниц/wiki-страница"]
    assert (
        type(FactorySelector.getFactory(wiki_page.getTypeString()))
        is UnknownPageTypeFactory
    )
