"""Tests for the equation extraction of the TeXEquation tools window."""

from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(scope="module")
def tools_window_controller_class(plugin_loader_gui: PluginsLoader) -> Any:
    """Controller of the tools pane with the equation editor."""
    from texequation.toolswindowcontroller import ToolsWindowController

    return ToolsWindowController


def test_equation_extract_empty(tools_window_controller_class: Any) -> None:
    text = ""
    position = 0

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == ""
    assert not block_mode


def test_equation_extract_miss_01(tools_window_controller_class: Any) -> None:
    text = "{$a=b$}"
    position = 0

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == ""
    assert not block_mode


def test_equation_extract_inline_01(tools_window_controller_class: Any) -> None:
    text = "{$a=b$}"
    position = 2

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == "a=b"
    assert not block_mode


def test_equation_extract_block_01(tools_window_controller_class: Any) -> None:
    text = "{$$a=b$$}"
    position = 3

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == "a=b"
    assert block_mode


def test_equation_extract_block_02(tools_window_controller_class: Any) -> None:
    text = "{$$a=b$$}"
    position = 6

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == "a=b"
    assert block_mode


def test_equation_extract_block_03(tools_window_controller_class: Any) -> None:
    text = "{$$a=b$$}"
    position = 7

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == "a=b"
    assert block_mode


def test_equation_extract_block_miss_02(tools_window_controller_class: Any) -> None:
    text = "{$$a=b$$}"
    position = 9

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == ""
    assert not block_mode


def test_equation_extract_inline_02(tools_window_controller_class: Any) -> None:
    text = "{$...$} {$a=b$} {$...$}"
    position = 10

    equation, block_mode = tools_window_controller_class.extractEquation(text, position)

    assert equation == "a=b"
    assert not block_mode
