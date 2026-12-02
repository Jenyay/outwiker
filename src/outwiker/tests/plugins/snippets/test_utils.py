"""Tests for the utility functions of the Snippets plugin."""

from pathlib import Path
from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(scope="module")
def snippets_utils(plugin_loader_gui: PluginsLoader) -> Any:
    """Module with the utility functions of the plugin under test."""
    from snippets import utils

    return utils


def test_create_file_01(snippets_utils: Any, tmp_path: Path) -> None:
    """The function creates the file."""
    fname = tmp_path / "Имя файла.txt"

    snippets_utils.createFile(fname)

    assert fname.exists()


def test_create_file_02(snippets_utils: Any, tmp_path: Path) -> None:
    """The function does not fail if the file already exists."""
    fname = tmp_path / "Имя файла.txt"

    snippets_utils.createFile(fname)
    snippets_utils.createFile(fname)

    assert fname.exists()


def test_find_unique_path_01(snippets_utils: Any, tmp_path: Path) -> None:
    """The path to a nonexistent file is returned as is."""
    fname = "Имя файла.txt"

    unique_path = snippets_utils.findUniquePath(tmp_path, fname)

    assert unique_path == str(tmp_path / fname)


def test_find_unique_path_02_invalid(snippets_utils: Any, tmp_path: Path) -> None:
    """The empty file name is rejected."""
    with pytest.raises(ValueError):
        snippets_utils.findUniquePath(tmp_path, "")


def test_find_unique_path_03(snippets_utils: Any, tmp_path: Path) -> None:
    """The index is added to the name of the existing file."""
    fname = "Имя файла"
    (tmp_path / fname).touch()

    unique_path = snippets_utils.findUniquePath(tmp_path, fname)

    assert unique_path == str(tmp_path / (fname + " (1)"))


def test_find_unique_path_04(snippets_utils: Any, tmp_path: Path) -> None:
    """The first free index is added to the name of the existing files."""
    fname = "Имя файла"
    (tmp_path / fname).touch()
    (tmp_path / (fname + " (1)")).touch()
    (tmp_path / (fname + " (2)")).touch()

    unique_path = snippets_utils.findUniquePath(tmp_path, fname)

    assert unique_path == str(tmp_path / (fname + " (3)"))


def test_find_unique_path_05(snippets_utils: Any, tmp_path: Path) -> None:
    """The path to a nonexistent file is returned as is with the extension."""
    fname = "Имя файла.txt"

    unique_path = snippets_utils.findUniquePath(tmp_path, fname, ".txt")

    assert unique_path == str(tmp_path / fname)


def test_find_unique_path_06(snippets_utils: Any, tmp_path: Path) -> None:
    """The index is inserted before the extension of the existing file."""
    fname = "Имя файла.txt"
    (tmp_path / fname).touch()

    unique_path = snippets_utils.findUniquePath(tmp_path, fname, ".txt")

    assert unique_path == str(tmp_path / "Имя файла (1).txt")


def test_find_unique_path_07(snippets_utils: Any, tmp_path: Path) -> None:
    """The first free index is inserted before the extension."""
    fname = "Имя файла.txt"
    (tmp_path / fname).touch()
    (tmp_path / "Имя файла (1).txt").touch()
    (tmp_path / "Имя файла (2).txt").touch()

    unique_path = snippets_utils.findUniquePath(tmp_path, fname, ".txt")

    assert unique_path == str(tmp_path / "Имя файла (3).txt")


def test_find_unique_path_08(snippets_utils: Any, tmp_path: Path) -> None:
    """The extension from the name is kept when another extension is given."""
    fname = "Имя файла.txt"
    (tmp_path / fname).touch()

    unique_path = snippets_utils.findUniquePath(tmp_path, fname, ".dat")

    assert unique_path == str(tmp_path / "Имя файла.txt (1).dat")


def test_move_snippets_to_01(snippets_utils: Any, tmp_path: Path) -> None:
    """Moving a snippet to its own directory keeps it in place."""
    fname = tmp_path / "snippet"
    fname.touch()

    snippets_utils.moveSnippetsTo(str(fname), str(tmp_path))

    assert fname.exists()


def test_move_snippets_to_02(snippets_utils: Any, tmp_path: Path) -> None:
    """The snippet is moved to the subdirectory."""
    fname = tmp_path / "snippet"
    fname.touch()
    dest = tmp_path / "Поддиректория"
    dest.mkdir()

    result = snippets_utils.moveSnippetsTo(str(fname), str(dest))

    assert result == str(dest / "snippet")
    assert not fname.exists()
    assert (dest / "snippet").exists()


def test_move_snippets_to_03(snippets_utils: Any, tmp_path: Path) -> None:
    """The existing snippet in the destination directory is not overwritten."""
    fname = tmp_path / "snippet"
    fname.touch()
    dest = tmp_path / "Поддиректория"
    dest.mkdir()
    (dest / "snippet").touch()

    result = snippets_utils.moveSnippetsTo(str(fname), str(dest))

    assert result == str(dest / "snippet (1)")
    assert (dest / "snippet").exists()
    assert not fname.exists()
    assert (dest / "snippet (1)").exists()


def test_move_snippets_to_04(snippets_utils: Any, tmp_path: Path) -> None:
    """The first free name is chosen in the destination directory."""
    fname = tmp_path / "snippet"
    fname.touch()
    dest = tmp_path / "Поддиректория"
    dest.mkdir()
    (dest / "snippet").touch()
    (dest / "snippet (1)").touch()

    result = snippets_utils.moveSnippetsTo(str(fname), str(dest))

    assert result == str(dest / "snippet (2)")
    assert (dest / "snippet").exists()
    assert (dest / "snippet (1)").exists()
    assert not fname.exists()
    assert (dest / "snippet (2)").exists()


def test_move_snippets_to_05(snippets_utils: Any, tmp_path: Path) -> None:
    """The directory with the same name in the destination is not overwritten."""
    fname = tmp_path / "snippet"
    fname.touch()
    dest = tmp_path / "Поддиректория"
    dest.mkdir()
    (dest / "snippet").mkdir()

    result = snippets_utils.moveSnippetsTo(str(fname), str(dest))

    assert result == str(dest / "snippet (1)")
    assert (dest / "snippet").exists()
    assert not fname.exists()
    assert (dest / "snippet (1)").exists()


def test_move_snippets_to_06(snippets_utils: Any, tmp_path: Path) -> None:
    """The snippet is moved from the nested directory."""
    dirname = tmp_path / "дир_1" / "дир_2" / "дир_3"
    dirname.mkdir(parents=True)
    fname = dirname / "snippet"
    fname.touch()
    dest = tmp_path / "дир_1"

    result = snippets_utils.moveSnippetsTo(str(fname), str(dest))

    assert result == str(dest / "snippet")
    assert (dest / "snippet").exists()
    assert not fname.exists()


def test_move_snippets_to_07(snippets_utils: Any, tmp_path: Path) -> None:
    """The snippet is moved to the subdirectory created beforehand."""
    fname = tmp_path / "snippet"
    dirname = tmp_path / "subdir"
    dirname.mkdir()
    fname.touch()

    result = snippets_utils.moveSnippetsTo(str(fname), str(dirname))

    assert result == str(dirname / "snippet")
    assert (dirname / "snippet").exists()
    assert not fname.exists()


def test_move_snippets_to_08(snippets_utils: Any, tmp_path: Path) -> None:
    """Moving a directory to its own parent keeps it in place."""
    dirname = tmp_path / "subdir"
    dirname.mkdir()

    snippets_utils.moveSnippetsTo(str(dirname), str(tmp_path))

    assert dirname.exists()


def test_move_snippets_to_09(snippets_utils: Any, tmp_path: Path) -> None:
    """The directory with snippets is moved with its content."""
    dirname_1 = tmp_path / "subdir_1"
    fname = dirname_1 / "snippet"
    dirname_2 = tmp_path / "subdir_2"
    dirname_1.mkdir()
    dirname_2.mkdir()
    fname.touch()

    result = snippets_utils.moveSnippetsTo(str(dirname_1), str(dirname_2))

    assert result == str(dirname_2 / "subdir_1")
    assert (dirname_2 / "subdir_1").exists()
    assert (dirname_2 / "subdir_1" / "snippet").exists()
    assert not fname.exists()
