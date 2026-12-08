"""Shared fixtures for the TableOfContents plugin tests."""

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """TableOfContents plugin loaded into the application before the tests."""
    return plugin_loader
