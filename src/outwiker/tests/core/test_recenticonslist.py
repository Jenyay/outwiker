"""Tests for the list of the recently used icons."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.core.application import Application
from outwiker.core.config import Config
from outwiker.core.defines import RECENT_ICONS_SECTION
from outwiker.core.recenticonslist import RecentIconsList


@pytest.fixture
def config(application: Application) -> Iterator[Config]:
    """Application configuration without the list of the recent icons."""
    application.config.remove_section(RECENT_ICONS_SECTION)

    yield application.config

    application.config.remove_section(RECENT_ICONS_SECTION)


def _add_icons(
    controller: RecentIconsList,
    tmp_path: Path,
    count: int,
    suffix_fname: str = "",
) -> None:
    """Create the icon files and add them to the list."""
    for number in range(count):
        fname = f"icon_{number}_{suffix_fname}"
        icon_path = tmp_path / fname
        icon_path.touch()
        controller.add(str(icon_path))


def _add_invalid_icons(
    controller: RecentIconsList,
    tmp_path: Path,
    count: int,
    suffix_fname: str = "",
) -> None:
    """Add the paths of the missing files to the list."""
    for number in range(count):
        fname = f"icon_{number}_{suffix_fname}"
        icon_path = tmp_path / fname
        controller.add(str(icon_path))


def test_empty_01(config: Config, tmp_path: Path) -> None:
    controller = RecentIconsList(10, config, tmp_path)
    icons_list = controller.getRecentIcons()

    assert icons_list == []


def test_empty_02(config: Config, tmp_path: Path) -> None:
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    icons_list = controller.getRecentIcons()

    assert icons_list == []


def test_add_icons_01(config: Config, tmp_path: Path) -> None:
    count = 1
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 1


def test_add_icons_02(config: Config, tmp_path: Path) -> None:
    count = 2
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 2


def test_add_icons_03_limit(config: Config, tmp_path: Path) -> None:
    count = 2
    controller = RecentIconsList(1, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 1


def test_add_icons_04_limit(config: Config, tmp_path: Path) -> None:
    count = 1
    controller = RecentIconsList(1, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 1


def test_add_icons_05_limit(config: Config, tmp_path: Path) -> None:
    count = 10
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 10


def test_add_icons_06_limit(config: Config, tmp_path: Path) -> None:
    count = 11
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()
    assert len(icons_list) == 10


def test_add_icons_07(config: Config, tmp_path: Path) -> None:
    count = 1
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()

    controller2 = RecentIconsList(10, config, tmp_path)
    controller2.load()
    icons_list2 = controller2.getRecentIcons()

    assert icons_list == icons_list2


def test_add_icons_08(config: Config, tmp_path: Path) -> None:
    count = 10
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, count)
    icons_list = controller.getRecentIcons()

    controller2 = RecentIconsList(10, config, tmp_path)
    controller2.load()
    icons_list2 = controller2.getRecentIcons()

    assert icons_list == icons_list2


def test_add_icons_09(config: Config, tmp_path: Path) -> None:
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, 2, "xxx")
    _add_icons(controller, tmp_path, 2, "yyy")
    icons_list = controller.getRecentIcons()

    controller2 = RecentIconsList(10, config, tmp_path)
    controller2.load()
    icons_list2 = controller2.getRecentIcons()

    assert len(icons_list) == 4
    assert icons_list == icons_list2


def test_add_icons_10(config: Config, tmp_path: Path) -> None:
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_invalid_icons(controller, tmp_path, 2)
    icons_list = controller.getRecentIcons()

    controller2 = RecentIconsList(10, config, tmp_path)
    controller2.load()
    icons_list2 = controller2.getRecentIcons()

    assert len(icons_list) == 2
    assert len(icons_list2) == 0


def test_add_icons_11(config: Config, tmp_path: Path) -> None:
    controller = RecentIconsList(10, config, tmp_path)
    controller.load()
    _add_icons(controller, tmp_path, 2, "xxx")
    _add_invalid_icons(controller, tmp_path, 2, "yyy")
    icons_list = controller.getRecentIcons()

    controller2 = RecentIconsList(10, config, tmp_path)
    controller2.load()
    icons_list2 = controller2.getRecentIcons()

    assert len(icons_list) == 4
    assert len(icons_list2) == 2
