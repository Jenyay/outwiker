"""Shared fixtures for the RecentEditedPages plugin tests."""

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader_gui: PluginsLoader) -> PluginsLoader:
    """RecentEditedPages plugin loaded into the application before the tests."""
    return plugin_loader_gui
