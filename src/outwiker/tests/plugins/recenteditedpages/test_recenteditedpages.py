"""Tests for the RecentEditedPages plugin."""

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.api.pages.wiki.wikipage import createWikiPage
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def wiki(plugin_loader_gui: PluginsLoader, wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with a single wiki page created. It is not opened."""
    createWikiPage(wikiroot, "Страница 1", [])
    return wikiroot


def test_plugin_load(plugin_loader_gui: PluginsLoader, wiki: WikiDocument) -> None:
    """The only plugin from the directory is loaded."""
    assert len(plugin_loader_gui) == 1
