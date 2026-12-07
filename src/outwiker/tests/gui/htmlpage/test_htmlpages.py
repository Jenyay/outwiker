"""Tests for the HTML pages."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.pages.html.htmlpage import HtmlPageFactory


@pytest.fixture
def html_wiki(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with two HTML pages."""
    factory = HtmlPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])

    return wikiroot


@pytest.fixture
def page_updates(html_wiki: WikiDocument) -> Iterator[list]:
    """Senders of the page update events of the wiki."""
    senders: list = []

    def _on_page_update(sender, **kwargs) -> None:
        senders.append(sender)

    html_wiki.onPageUpdate += _on_page_update

    yield senders

    html_wiki.onPageUpdate -= _on_page_update


def test_auto_line_wrap(html_wiki: WikiDocument):
    factory = HtmlPageFactory()
    page = html_wiki["Страница 1"]
    page_adapter = factory.createPageAdapter(page)
    assert page_adapter.autoLineWrap

    page_adapter.autoLineWrap = False
    assert not page_adapter.autoLineWrap


def test_auto_line_wrap_reload(html_wiki: WikiDocument):
    factory = HtmlPageFactory()
    page = html_wiki["Страница 1"]
    page_adapter = factory.createPageAdapter(page)
    page_adapter.autoLineWrap = False
    assert not page_adapter.autoLineWrap

    wiki = loadNotesTree(html_wiki.path)
    page2 = wiki["Страница 1"]
    page_adapter2 = factory.createPageAdapter(page2)
    assert not page_adapter2.autoLineWrap


def test_auto_line_wrap_rename(html_wiki: WikiDocument):
    factory = HtmlPageFactory()
    page = html_wiki["Страница 1"]
    page_adapter = factory.createPageAdapter(page)
    page_adapter.autoLineWrap = False

    html_wiki["Страница 1"].title = "Страница 666"
    page2 = html_wiki["Страница 666"]
    page_adapter2 = factory.createPageAdapter(page2)
    assert not page_adapter2.autoLineWrap

    wiki = loadNotesTree(html_wiki.path)
    page3 = wiki["Страница 666"]
    page_adapter3 = factory.createPageAdapter(page3)
    assert not page_adapter3.autoLineWrap


def test_line_wrap_event(html_wiki: WikiDocument, page_updates: list):
    page = html_wiki["Страница 1"]
    page_adapter = HtmlPageFactory().createPageAdapter(page)
    page_adapter.autoLineWrap = False

    assert len(page_updates) == 1
    assert page_updates[0] == html_wiki["Страница 1"]
