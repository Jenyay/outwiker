"""Tests for the HotKeyParser class."""

from outwiker.gui.hotkey import HotKey
from outwiker.gui.hotkeyparser import HotKeyParser


def test_to_string() -> None:
    assert HotKeyParser.toString(HotKey("A")) == "A"
    assert HotKeyParser.toString(HotKey("F1")) == "F1"

    assert HotKeyParser.toString(HotKey("A", ctrl=True)) == "Ctrl+A"

    assert HotKeyParser.toString(HotKey("A", shift=True)) == "Shift+A"

    assert HotKeyParser.toString(HotKey("A", alt=True)) == "Alt+A"

    assert HotKeyParser.toString(HotKey("A", ctrl=True, alt=True)) == "Ctrl+Alt+A"

    assert HotKeyParser.toString(HotKey("A", ctrl=True, shift=True)) == "Ctrl+Shift+A"

    assert HotKeyParser.toString(HotKey("A", alt=True, shift=True)) == "Shift+Alt+A"

    assert (
        HotKeyParser.toString(HotKey("A", ctrl=True, alt=True, shift=True))
        == "Ctrl+Shift+Alt+A"
    )


def test_parse_1() -> None:
    hotkey = HotKeyParser.fromString("A")

    assert hotkey.key == "A"
    assert not hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_2() -> None:
    hotkey = HotKeyParser.fromString("F1")

    assert hotkey.key == "F1"
    assert not hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_3() -> None:
    hotkey = HotKeyParser.fromString("Shift+A")

    assert hotkey.key == "A"
    assert not hotkey.ctrl
    assert hotkey.shift
    assert not hotkey.alt


def test_parse_4() -> None:
    hotkey = HotKeyParser.fromString("Alt+A")

    assert hotkey.key == "A"
    assert not hotkey.ctrl
    assert not hotkey.shift
    assert hotkey.alt


def test_parse_5() -> None:
    hotkey = HotKeyParser.fromString("Shift+Alt+Ctrl+F1")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert hotkey.shift
    assert hotkey.alt


def test_parse_6() -> None:
    assert HotKeyParser.fromString("") is None


def test_parse_7() -> None:
    hotkey = HotKeyParser.fromString("+")

    assert hotkey.key == "+"
    assert not hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_8() -> None:
    hotkey = HotKeyParser.fromString("Ctrl++")

    assert hotkey.key == "+"
    assert hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_9() -> None:
    hotkey = HotKeyParser.fromString("ShIfT+ALT+ctrl+F1")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert hotkey.shift
    assert hotkey.alt


def test_parse_10() -> None:
    hotkey = HotKeyParser.fromString("Ctrl + F1")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_11() -> None:
    hotkey = HotKeyParser.fromString("Ctrl + Shift + F1")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert hotkey.shift
    assert not hotkey.alt


def test_parse_12() -> None:
    hotkey = HotKeyParser.fromString(" Alt + F1")

    assert hotkey.key == "F1"
    assert not hotkey.ctrl
    assert not hotkey.shift
    assert hotkey.alt


def test_parse_13() -> None:
    hotkey = HotKeyParser.fromString(" Ctrl + F1 ")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_14() -> None:
    assert HotKeyParser.fromString("    ") is None


def test_parse_15() -> None:
    hotkey = HotKeyParser.fromString("Ctrl+F1")

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert not hotkey.shift
    assert not hotkey.alt


def test_parse_invalid_01() -> None:
    assert HotKeyParser.fromString("Ctrl+") is None


def test_parse_invalid_02() -> None:
    assert HotKeyParser.fromString("Ctrl+Shift+") is None


def test_parse_invalid_03() -> None:
    assert HotKeyParser.fromString("Ctrl+Shift+Alt+") is None


def test_parse_invalid_04() -> None:
    assert HotKeyParser.fromString("asdfasd Абырвалг") is None
