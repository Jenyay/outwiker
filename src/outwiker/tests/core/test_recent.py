"""Tests for the list of the recently opened wikis."""

from pathlib import Path

import pytest

from outwiker.core.config import Config
from outwiker.core.recent import RecentWiki


@pytest.fixture
def config_path(tmp_path: Path) -> str:
    """Path to the configuration file"""
    return str(tmp_path / "testconfig.ini")


def test_add_1(config_path: str) -> None:
    config = Config(config_path)
    recent = RecentWiki(config)

    assert len(recent) == 0

    recent.add("path1")
    assert len(recent) == 1
    assert recent[0] == "path1"

    recent.add("path2")
    assert len(recent) == 2
    assert recent[0] == "path2"
    assert recent[1] == "path1"

    recent.add("path3")
    assert len(recent) == 3
    assert recent[0] == "path3"
    assert recent[1] == "path2"
    assert recent[2] == "path1"


def test_add_2(config_path: str) -> None:
    config = Config(config_path)
    recent = RecentWiki(config)

    assert len(recent) == 0

    recent.add("path1")
    recent.add("path2")
    recent.add("path3")

    recent2 = RecentWiki(config)

    assert len(recent2) == 3
    assert recent2[0] == "path3"
    assert recent2[1] == "path2"
    assert recent2[2] == "path1"


def test_save(config_path: str) -> None:
    config = Config(config_path)
    recent = RecentWiki(config)
    recent.add("path1")
    recent.add("path2")
    recent.add("path3")

    config2 = Config(config_path)
    recent2 = RecentWiki(config2)

    assert len(recent2) == 3
    assert recent2[0] == "path3"
    assert recent2[1] == "path2"
    assert recent2[2] == "path1"


def test_repeat_1(config_path: str) -> None:
    """Check the case when the same file is opened several times."""
    config = Config(config_path)
    recent = RecentWiki(config)
    recent.add("path1")
    recent.add("path2")
    recent.add("path3")
    recent.add("path3")

    assert len(recent) == 3
    assert recent[0] == "path3"
    assert recent[1] == "path2"
    assert recent[2] == "path1"


def test_repeat_2(config_path: str) -> None:
    """Check the case when the same file is opened several times."""
    config = Config(config_path)
    recent = RecentWiki(config)
    recent.add("path1")
    recent.add("path2")
    recent.add("path3")
    recent.add("path1")

    assert len(recent) == 3
    assert recent[0] == "path1"
    assert recent[1] == "path3"
    assert recent[2] == "path2"


def test_repeat_3(config_path: str) -> None:
    """Check the case when the same file is opened several times."""
    config = Config(config_path)
    recent = RecentWiki(config)
    recent.add("path1")
    recent.add("path2")
    recent.add("path3")
    recent.add("path2")

    assert len(recent) == 3
    assert recent[0] == "path2"
    assert recent[1] == "path3"
    assert recent[2] == "path1"


def test_length_1(config_path: str) -> None:
    """Tests related to the length of the list of the recently opened wikis."""
    config = Config(config_path)
    recent = RecentWiki(config)

    # The default value
    assert recent.maxlen == 5

    recent.add("path1")
    recent.add("path2")
    recent.add("path3")
    recent.add("path4")
    recent.add("path5")
    recent.add("path6")

    assert len(recent) == recent.maxlen
    assert recent[0] == "path6"
    assert recent[1] == "path5"
    assert recent[2] == "path4"
    assert recent[3] == "path3"
    assert recent[4] == "path2"
