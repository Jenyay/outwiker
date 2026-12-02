"""Tests for the variables panel of the Snippets plugin."""

from collections.abc import Iterator
from typing import Any

import pytest

from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def panel(
    plugin_loader_gui: PluginsLoader, ow_application: OutWikerApplication
) -> Iterator[Any]:
    """Panel with the variables of the plugin under test."""
    from snippets.gui.variablesdialog import VaraiblesPanel

    application = ow_application.application
    variables_panel = VaraiblesPanel(ow_application.getMainWindow(), application.theme)

    yield variables_panel

    variables_panel.Destroy()


def test_empty(panel: Any) -> None:
    """The panel without variables returns the empty dictionary."""
    assert panel.getVarDict() == {}


def test_single_empty(panel: Any) -> None:
    """The added variable has the empty value."""
    panel.addStringVariable("test")

    assert panel.getVarDict() == {"test": ""}


def test_single(panel: Any) -> None:
    """The value of the only variable is returned."""
    panel.addStringVariable("test")
    panel.setVarString("test", "Проверка")

    assert panel.getVarDict() == {"test": "Проверка"}


def test_two_items(panel: Any) -> None:
    """The values of the two variables are returned."""
    panel.addStringVariable("test_1")
    panel.addStringVariable("test_2")

    panel.setVarString("test_1", "Проверка_1")
    panel.setVarString("test_2", "Проверка_2")

    assert panel.getVarDict() == {"test_1": "Проверка_1", "test_2": "Проверка_2"}


def test_no_item(panel: Any) -> None:
    """Setting the value of the missing variable raises an error."""
    with pytest.raises(KeyError):
        panel.setVarString("test", "test")
