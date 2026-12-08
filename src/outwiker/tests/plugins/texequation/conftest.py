"""Shared fixtures for the TeXEquation plugin tests."""

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader_gui: PluginsLoader) -> PluginsLoader:
    """TeXEquation plugin loaded into the application before the tests."""
    return plugin_loader_gui
