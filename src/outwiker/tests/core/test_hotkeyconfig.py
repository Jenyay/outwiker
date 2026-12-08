"""Tests for storing the hot keys in the configuration."""

from pathlib import Path

import pytest

from outwiker.core.config import Config
from outwiker.gui.hotkey import HotKey
from outwiker.gui.hotkeyoption import HotKeyOption


@pytest.fixture
def config_path(tmp_path: Path) -> str:
    return str(tmp_path / "testconfig.ini")


def test_hot_key_option_empty_config(config_path: str) -> None:
    config = Config(config_path)
    hotKeyDefault = HotKey("F11", ctrl=True)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, hotKeyDefault)
    assert option.value == hotKeyDefault


def test_read_option_1(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey=Ctrl+T""")

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    result = option.value

    assert result is not None
    assert result.key == "T"
    assert result.ctrl
    assert not result.alt
    assert not result.shift


def test_read_option_2(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey = Ctrl + F11

""")

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    result = option.value

    assert result is not None
    assert result.key == "F11"
    assert result.ctrl
    assert not result.alt
    assert not result.shift


def test_read_option_3(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey=Ctrl+""")

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    result = option.value

    assert result is None


def test_read_option_4(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey=Ctrl+DEL""")

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey2"
    hotKeyDefault = HotKey("F11", ctrl=True)

    option = HotKeyOption(config, section, paramName, hotKeyDefault)
    result = option.value

    assert result == hotKeyDefault


def test_read_option_none_01(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey=""")

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    result = option.value

    assert result is None


def test_read_option_none_02(config_path: str) -> None:
    with open(config_path, "w") as fp:
        fp.write("""[TestHotKey]
MyHotKey= """)

    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    result = option.value

    assert result is None


def test_hot_key_write_1(config_path: str) -> None:
    config = Config(config_path)
    hotkey = HotKey("F11", ctrl=True)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    option.value = hotkey

    with open(config_path) as fp:
        resultFile = fp.read()

    assert "[TestHotKey]" in resultFile
    assert "myhotkey = Ctrl+F11" in resultFile


def test_hot_key_write_2(config_path: str) -> None:
    config = Config(config_path)
    section = "TestHotKey"
    paramName = "MyHotKey"

    option = HotKeyOption(config, section, paramName, None)
    option.value = None

    with open(config_path) as fp:
        resultFile = fp.read()

    assert "[TestHotKey]" in resultFile
    assert "myhotkey =" in resultFile
