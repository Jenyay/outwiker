"""Tests for the custom wiki styles utilities."""

from pathlib import Path

from outwiker.api.core.tree import WikiPage
from outwiker.pages.wiki.wikistyleutils import (
    getCustomStylesNames,
    loadCustomStyles,
    loadCustomStylesFromConfig,
    saveCustomStylesToConfig,
)
from outwiker.utilites.textfile import writeTextFile


def test_get_custom_styles_names_empty() -> None:
    styles = getCustomStylesNames([])
    assert styles == []


def test_get_custom_styles_names_empty_dirs(tmp_path: Path) -> None:
    dirs = []
    for n in range(5):
        dirname = tmp_path / f"style-dir-{n}"
        dirname.mkdir()
        dirs.append(dirname)

    styles = getCustomStylesNames(dirs)
    assert styles == []


def test_get_custom_styles_names_single_dir(tmp_path: Path) -> None:
    dirname = tmp_path / "style-dir"
    dirname.mkdir()

    writeTextFile(dirname / "style-1.css", "")
    writeTextFile(dirname / "style-2.css", "")
    writeTextFile(dirname / "style-3.css", "")

    styles = sorted(getCustomStylesNames([dirname]))
    assert styles == ["style-1", "style-2", "style-3"]


def test_get_custom_styles_names_more_dirs(tmp_path: Path) -> None:
    dirname_1 = tmp_path / "style-dir-1"
    dirname_2 = tmp_path / "style-dir-2"
    dirname_1.mkdir()
    dirname_2.mkdir()

    writeTextFile(dirname_1 / "style-1.css", "")
    writeTextFile(dirname_1 / "style-2.css", "")
    writeTextFile(dirname_1 / "style-3.css", "")

    writeTextFile(dirname_2 / "style-4.css", "")
    writeTextFile(dirname_2 / "style-5.css", "")

    styles = sorted(getCustomStylesNames([dirname_1, dirname_2]))
    assert styles == ["style-1", "style-2", "style-3", "style-4", "style-5"]


def test_get_custom_styles_names_more_dirs_repeat_names(tmp_path: Path) -> None:
    dirname_1 = tmp_path / "style-dir-1"
    dirname_2 = tmp_path / "style-dir-2"
    dirname_1.mkdir()
    dirname_2.mkdir()

    writeTextFile(dirname_1 / "style-1.css", "")
    writeTextFile(dirname_1 / "style-2.css", "")
    writeTextFile(dirname_1 / "style-3.css", "")

    writeTextFile(dirname_2 / "style-1.css", "")
    writeTextFile(dirname_2 / "style-5.css", "")

    styles = sorted(getCustomStylesNames([dirname_1, dirname_2]))
    assert styles == ["style-1", "style-2", "style-3", "style-5"]


def test_load_custom_styles_empty() -> None:
    styles = loadCustomStyles([])
    assert styles == {}


def test_load_custom_styles_empty_dirs(tmp_path: Path) -> None:
    dirs = []
    for n in range(5):
        dirname = tmp_path / f"style-dir-{n}"
        dirname.mkdir()
        dirs.append(dirname)

    styles = loadCustomStyles(dirs)
    assert styles == {}


def test_load_custom_styles_single_dir(tmp_path: Path) -> None:
    dirname = tmp_path / "style-dir"
    dirname.mkdir()

    writeTextFile(dirname / "style-1.css", "test-1")
    writeTextFile(dirname / "style-2.css", "test-2")
    writeTextFile(dirname / "style-3.css", "test-3")

    styles = loadCustomStyles([dirname])
    assert styles == {
        "style-1": "test-1",
        "style-2": "test-2",
        "style-3": "test-3",
    }


def test_load_custom_styles_more_dirs(tmp_path: Path) -> None:
    dirname_1 = tmp_path / "style-dir-1"
    dirname_2 = tmp_path / "style-dir-2"
    dirname_1.mkdir()
    dirname_2.mkdir()

    writeTextFile(dirname_1 / "style-1.css", "test-1")
    writeTextFile(dirname_1 / "style-2.css", "test-2")
    writeTextFile(dirname_1 / "style-3.css", "test-3")

    writeTextFile(dirname_2 / "style-4.css", "test-4")
    writeTextFile(dirname_2 / "style-5.css", "test-5")

    styles = loadCustomStyles([dirname_1, dirname_2])
    assert styles == {
        "style-1": "test-1",
        "style-2": "test-2",
        "style-3": "test-3",
        "style-4": "test-4",
        "style-5": "test-5",
    }


def test_load_custom_styles_more_dirs_repeat_names(tmp_path: Path) -> None:
    dirname_1 = tmp_path / "style-dir-1"
    dirname_2 = tmp_path / "style-dir-2"
    dirname_1.mkdir()
    dirname_2.mkdir()

    writeTextFile(dirname_1 / "style-1.css", "test-1")
    writeTextFile(dirname_1 / "style-2.css", "test-2")
    writeTextFile(dirname_1 / "style-3.css", "test-3")

    writeTextFile(dirname_2 / "style-1.css", "test-1-new")
    writeTextFile(dirname_2 / "style-5.css", "test-5")

    styles = loadCustomStyles([dirname_1, dirname_2])
    assert styles == {
        "style-1": "test-1-new",
        "style-2": "test-2",
        "style-3": "test-3",
        "style-5": "test-5",
    }


def test_load_styles_from_config_01(single_wiki_page: WikiPage) -> None:
    styles = {"text": "test: div.test {}"}
    section_name = "wiki"
    option_name = "styles"

    saveCustomStylesToConfig(single_wiki_page.params, section_name, option_name, styles)

    loaded_styles = loadCustomStylesFromConfig(
        single_wiki_page.params, section_name, option_name
    )

    assert loaded_styles == styles


def test_load_styles_from_config_02_invalid(single_wiki_page: WikiPage) -> None:
    section_name = "wiki"
    option_name = "styles"

    styles = None
    saveCustomStylesToConfig(single_wiki_page.params, section_name, option_name, styles)

    loaded_styles = loadCustomStylesFromConfig(
        single_wiki_page.params, section_name, option_name
    )

    assert loaded_styles == {}


def test_load_styles_from_config_03_empty(single_wiki_page: WikiPage) -> None:
    section_name = "wiki"
    option_name = "styles"

    styles = {}
    saveCustomStylesToConfig(single_wiki_page.params, section_name, option_name, styles)

    loaded_styles = loadCustomStylesFromConfig(
        single_wiki_page.params, section_name, option_name
    )

    assert loaded_styles == {}
