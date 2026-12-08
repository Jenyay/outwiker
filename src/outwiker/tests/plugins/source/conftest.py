"""Shared fixtures for the Source plugin tests."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """Source plugin loaded into the application before the tests."""
    return plugin_loader


@pytest.fixture
def sources_path(samplefiles_path: Path) -> Path:
    """Directory with the sample source files in different encodings."""
    return samplefiles_path / "sources"


@pytest.fixture
def config(plugin_loader: PluginsLoader, application: Application) -> Iterator[Any]:
    """Source plugin configuration with an empty config section."""
    plugin_config = plugin_loader["Source"].config

    application.config.remove_section(plugin_config.section)

    yield plugin_config

    application.config.remove_section(plugin_config.section)
