"""Tests for the variables dialog of the Snippets plugin."""

from collections.abc import Iterator
from typing import Any

import pytest

from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def dialog(
    plugin_loader_gui: PluginsLoader, ow_application: OutWikerApplication
) -> Iterator[Any]:
    """Variables dialog of the plugin under test."""
    from snippets.gui.variablesdialog import VariablesDialog

    application = ow_application.application
    variables_dialog = VariablesDialog(ow_application.getMainWindow(), application)

    yield variables_dialog

    variables_dialog.Destroy()


def test_empty(dialog: Any) -> None:
    """The dialog without variables returns the empty dictionary."""
    assert dialog.getVarDict() == {}


def test_single_empty(dialog: Any) -> None:
    """The added variable has the empty value."""
    dialog.addStringVariable("test")

    assert dialog.getVarDict() == {"test": ""}


def test_single(dialog: Any) -> None:
    """The value of the only variable is returned."""
    dialog.addStringVariable("test")
    dialog.setStringVariable("test", "Проверка")

    assert dialog.getVarDict() == {"test": "Проверка"}


def test_two_items(dialog: Any) -> None:
    """The values of the two variables are returned."""
    dialog.addStringVariable("test_1")
    dialog.addStringVariable("test_2")

    dialog.setStringVariable("test_1", "Проверка_1")
    dialog.setStringVariable("test_2", "Проверка_2")

    assert dialog.getVarDict() == {"test_1": "Проверка_1", "test_2": "Проверка_2"}


def test_no_item(dialog: Any) -> None:
    """Setting the value of the missing variable raises an error."""
    with pytest.raises(KeyError):
        dialog.setStringVariable("test", "test")
