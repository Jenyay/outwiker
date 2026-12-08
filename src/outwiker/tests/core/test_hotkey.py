"""Tests for the HotKey class."""

from outwiker.gui.hotkey import HotKey


def test_hot_key_1() -> None:
    hotkey = HotKey("F1")

    assert hotkey.key == "F1"
    assert not hotkey.ctrl
    assert not hotkey.alt
    assert not hotkey.shift


def test_hot_key_2() -> None:
    hotkey = HotKey("F1", ctrl=True)

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert not hotkey.alt
    assert not hotkey.shift


def test_hot_key_3() -> None:
    hotkey = HotKey("F1", alt=True)

    assert hotkey.key == "F1"
    assert not hotkey.ctrl
    assert hotkey.alt
    assert not hotkey.shift


def test_hot_key_4() -> None:
    hotkey = HotKey("F1", shift=True)

    assert hotkey.key == "F1"
    assert not hotkey.ctrl
    assert not hotkey.alt
    assert hotkey.shift


def test_hot_key_5() -> None:
    hotkey = HotKey("F1", ctrl=True, alt=True, shift=True)

    assert hotkey.key == "F1"
    assert hotkey.ctrl
    assert hotkey.alt
    assert hotkey.shift


def test_equal_1() -> None:
    hotkey1 = HotKey("F1", ctrl=True, alt=True)
    hotkey2 = HotKey("F1", ctrl=True, alt=True)

    assert hotkey1 == hotkey2


def test_not_equal_1() -> None:
    hotkey1 = HotKey("F1", ctrl=True, alt=True, shift=True)
    hotkey2 = HotKey("F1", ctrl=True, alt=True)

    assert hotkey1 != hotkey2


def test_not_equal_2() -> None:
    hotkey1 = HotKey("F1", ctrl=True, alt=True, shift=True)
    hotkey2 = HotKey("F1", ctrl=True, shift=True)

    assert hotkey1 != hotkey2


def test_not_equal_3() -> None:
    hotkey1 = HotKey("F1", ctrl=True, alt=True, shift=True)
    hotkey2 = HotKey("F1", alt=True, shift=True)

    assert hotkey1 != hotkey2


def test_not_equal_4() -> None:
    hotkey1 = HotKey("F1", ctrl=True, alt=True)
    hotkey2 = None

    assert hotkey1 != hotkey2


def test_not_equal_5() -> None:
    hotkey1 = None
    hotkey2 = HotKey("F1", ctrl=True, alt=True)

    assert hotkey1 != hotkey2


def test_hash_01() -> None:
    hotkey1 = HotKey("F1")
    hotkey2 = HotKey("F1")

    assert hash(hotkey1) == hash(hotkey2)


def test_hash_02() -> None:
    hotkey1 = HotKey("F1")
    hotkey2 = HotKey("F1", ctrl=True)

    assert hash(hotkey1) != hash(hotkey2)


def test_hash_03() -> None:
    hotkey1 = HotKey("F1", ctrl=True, shift=True)
    hotkey2 = HotKey("F1", ctrl=True, shift=True)

    assert hash(hotkey1) == hash(hotkey2)


def test_hash_04() -> None:
    hotkey1 = HotKey("F1")
    hotkey2 = HotKey("F2")

    assert hash(hotkey1) != hash(hotkey2)
