"""Tests for the snippets loader of the Snippets plugin."""

from pathlib import Path
from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(scope="module")
def snippets_loader_class(plugin_loader_gui: PluginsLoader) -> Any:
    """Class of the snippets loader from the plugin under test."""
    from snippets.snippetsloader import SnippetsLoader

    return SnippetsLoader


def test_empty_01(snippets_loader_class: Any, tmp_path: Path) -> None:
    """The empty directory contains no snippets and no subdirectories."""
    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert snippets.name == tmp_path.name
    assert len(snippets) == 0
    assert snippets.dirs == []
    assert snippets.snippets == []


def test_empty_02_invalid(snippets_loader_class: Any) -> None:
    """The nonexistent directory contains no snippets and no subdirectories."""
    snippets = snippets_loader_class("Invalid dir").getSnippets()

    assert snippets.name == "Invalid dir"
    assert len(snippets) == 0
    assert snippets.dirs == []
    assert snippets.snippets == []


def test_snippets_01(snippets_loader_class: Any, tmp_path: Path) -> None:
    """The file is loaded as a snippet."""
    (tmp_path / "Шаблон").touch()

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert snippets.dirs == []
    assert snippets.snippets == [str(tmp_path / "Шаблон")]
    assert len(snippets) == 1


def test_snippets_02(snippets_loader_class: Any, tmp_path: Path) -> None:
    """All the files are loaded as snippets."""
    (tmp_path / "Шаблон 01").touch()
    (tmp_path / "Шаблон 02").touch()
    (tmp_path / "Шаблон 03.txt").touch()

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert snippets.dirs == []
    assert str(tmp_path / "Шаблон 01") in snippets.snippets
    assert str(tmp_path / "Шаблон 02") in snippets.snippets
    assert str(tmp_path / "Шаблон 03.txt") in snippets.snippets
    assert len(snippets) == 3


def test_subdir_01(snippets_loader_class: Any, tmp_path: Path) -> None:
    """The subdirectory is loaded as an empty collection of snippets."""
    (tmp_path / "Поддиректория 01").mkdir()

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert len(snippets.dirs) == 1

    subdir = snippets.dirs[0]
    assert len(subdir) == 0
    assert subdir.name == "Поддиректория 01"


def test_subdir_02(snippets_loader_class: Any, tmp_path: Path) -> None:
    """All the subdirectories are loaded."""
    (tmp_path / "Поддиректория 01").mkdir()
    (tmp_path / "Поддиректория 02").mkdir()

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert len(snippets) == 2
    assert len(snippets.dirs) == 2
    assert len(snippets.dirs[0]) == 0
    assert len(snippets.dirs[1]) == 0


def test_subdir_03(snippets_loader_class: Any, tmp_path: Path) -> None:
    """The nested subdirectories are loaded."""
    subdir_2 = tmp_path / "Поддиректория 01" / "Поддиректория 02"
    subdir_2.mkdir(parents=True)

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert len(snippets) == 1
    assert len(snippets.dirs) == 1
    assert len(snippets.dirs[0]) == 1
    assert len(snippets.dirs[0].dirs[0]) == 0


def test_full_01(snippets_loader_class: Any, tmp_path: Path) -> None:
    """The tree of the snippets and subdirectories is loaded."""
    subdir_1 = tmp_path / "Поддиректория 01"
    subdir_2 = subdir_1 / "Поддиректория 02"
    subdir_2.mkdir(parents=True)

    (tmp_path / "root_01").touch()
    (tmp_path / "root_02").touch()
    (subdir_1 / "dir_01_01").touch()
    (subdir_1 / "dir_01_02").touch()
    (subdir_2 / "dir_02_01").touch()
    (subdir_2 / "dir_02_02").touch()

    snippets = snippets_loader_class(str(tmp_path)).getSnippets()

    assert len(snippets.snippets) == 2
    assert len(snippets.dirs) == 1
    assert len(snippets) == 3

    assert len(snippets.dirs[0].snippets) == 2
    assert len(snippets.dirs[0].dirs) == 1
    assert len(snippets.dirs[0]) == 3

    assert len(snippets.dirs[0].dirs[0].snippets) == 2
    assert len(snippets.dirs[0].dirs[0].dirs) == 0
    assert len(snippets.dirs[0].dirs[0]) == 2
