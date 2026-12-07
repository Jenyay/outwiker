"""Tests for the hot key control."""

import pytest

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.gui.controls.hotkeyctrl import HotkeyCtrl
from outwiker.gui.hotkey import HotKey


@pytest.fixture
def ctrl(main_window: MainWindow) -> HotkeyCtrl:
    return HotkeyCtrl(main_window)


def test_empty(ctrl: HotkeyCtrl) -> None:
    """A new control contains no hot key."""
    assert ctrl.GetText() == ""
    assert ctrl.GetValue() is None


def test_none_01(main_window: MainWindow) -> None:
    """The control created without a hot key contains none."""
    ctrl = HotkeyCtrl(main_window, -1, None)

    assert ctrl.GetText() == ""
    assert ctrl.GetValue() is None


def test_none_02(ctrl: HotkeyCtrl) -> None:
    """Setting None clears the hot key."""
    ctrl.SetValue(None)

    assert ctrl.GetText() == ""
    assert ctrl.GetValue() is None


def test_key_01(ctrl: HotkeyCtrl) -> None:
    """A key without the modifiers."""
    hotkey = HotKey("X")

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "X"
    assert ctrl.GetValue() == hotkey


def test_key_02(ctrl: HotkeyCtrl) -> None:
    """The Ctrl modifier."""
    hotkey = HotKey("X", ctrl=True)

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "Ctrl+X"
    assert ctrl.GetValue() == hotkey


def test_key_03(ctrl: HotkeyCtrl) -> None:
    """The Shift modifier."""
    hotkey = HotKey("X", shift=True)

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "Shift+X"
    assert ctrl.GetValue() == hotkey


def test_key_04(ctrl: HotkeyCtrl) -> None:
    """The Alt modifier."""
    hotkey = HotKey("X", alt=True)

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "Alt+X"
    assert ctrl.GetValue() == hotkey


def test_key_05(ctrl: HotkeyCtrl) -> None:
    """All the modifiers together."""
    hotkey = HotKey("X", ctrl=True, shift=True, alt=True)

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "Ctrl+Shift+Alt+X"
    assert ctrl.GetValue() == hotkey


def test_key_06(ctrl: HotkeyCtrl) -> None:
    """The modifiers together with a named key."""
    hotkey = HotKey("Home", ctrl=True, shift=True, alt=True)

    ctrl.SetValue(hotkey)

    assert ctrl.GetText() == "Ctrl+Shift+Alt+Home"
    assert ctrl.GetValue() == hotkey
