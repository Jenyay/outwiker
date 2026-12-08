"""Shared fixtures for the HackPage plugin tests."""

from collections.abc import Iterator

import pytest

from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader_gui: PluginsLoader) -> PluginsLoader:
    """HackPage plugin loaded into the application before the tests."""
    return plugin_loader_gui


@pytest.fixture(autouse=True)
def reset_dialog_tester() -> Iterator[None]:
    """Dialog tester without the planned results before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()
