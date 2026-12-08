"""Shared fixtures for the Counter plugin tests."""

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """Counter plugin loaded into the application before the tests."""
    return plugin_loader
