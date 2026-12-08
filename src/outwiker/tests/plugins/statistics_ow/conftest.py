"""Shared fixtures for the Statistics plugin tests."""

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """Statistics plugin loaded into the application before the tests."""
    return plugin_loader
