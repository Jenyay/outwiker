"""Tests for the Template plugin."""

from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def template_plugin(
    main_window: MainWindow, plugins_loader: Callable[..., PluginsLoader]
) -> PluginsLoader:
    """Template plugin loaded from the plugins directory."""
    return plugins_loader("plugins/template")


@pytest.fixture
def wiki(template_plugin: PluginsLoader, wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with a single page created. It is not opened."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    return wikiroot


def test_plugin_load(template_plugin: PluginsLoader, wiki: WikiDocument) -> None:
    """The only plugin from the directory is loaded."""
    assert len(template_plugin) == 1
