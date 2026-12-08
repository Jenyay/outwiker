"""Tests for searching the spell checker dictionaries in the folders."""

from pathlib import Path

from outwiker.core.spellchecker.dictsfinder import DictsFinder


def _create_dict(path: str, lang: str) -> None:
    """Create empty dictionary files for the language in the folder."""
    for extension in DictsFinder.dictExtensions:
        (Path(path) / (lang + extension)).touch()


def _make_temp_dir(tmp_path: Path, name: str) -> str:
    """Create a folder inside the test temporary directory."""
    folder = tmp_path / name
    folder.mkdir()
    return str(folder)


def test_get_lang_empty() -> None:
    finder = DictsFinder([])
    assert finder.getLangList() == []


def test_get_lang_single_empty(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell")]
    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == []


def test_get_lang_single_01(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell")]
    _create_dict(temp_dir_list[0], "ru_RU")

    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == ["ru_RU"]


def test_get_lang_single_02(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")

    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == ["ru_RU"]


def test_get_lang_single_03(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")
    _create_dict(temp_dir_list[1], "ru_RU")

    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == ["ru_RU"]


def test_get_lang_single_invalid_01(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell")]

    (Path(temp_dir_list[0]) / ("ru_RU" + DictsFinder.dictExtensions[0])).touch()

    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == []


def test_get_lang_single_invalid_02(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell")]

    (Path(temp_dir_list[0]) / ("ru_RU" + DictsFinder.dictExtensions[1])).touch()

    finder = DictsFinder(temp_dir_list)

    assert finder.getLangList() == []


def test_get_lang_several_01(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell")]
    _create_dict(temp_dir_list[0], "ru_RU")
    _create_dict(temp_dir_list[0], "en_US")

    finder = DictsFinder(temp_dir_list)

    langs = finder.getLangList()
    langs.sort()

    assert langs == ["en_US", "ru_RU"]


def test_get_lang_several_02(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[1], "ru_RU")
    _create_dict(temp_dir_list[1], "en_US")

    finder = DictsFinder(temp_dir_list)

    langs = finder.getLangList()
    langs.sort()

    assert langs == ["en_US", "ru_RU"]


def test_get_lang_several_03(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")
    _create_dict(temp_dir_list[1], "en_US")

    finder = DictsFinder(temp_dir_list)

    langs = finder.getLangList()
    langs.sort()

    assert langs == ["en_US", "ru_RU"]


def test_get_lang_several_04(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")
    _create_dict(temp_dir_list[1], "ru_RU")
    _create_dict(temp_dir_list[1], "en_US")

    finder = DictsFinder(temp_dir_list)

    langs = finder.getLangList()
    langs.sort()

    assert langs == ["en_US", "ru_RU"]


def test_get_folders_empty_01() -> None:
    finder = DictsFinder([])
    assert finder.getFoldersForLang("ru_RU") == []


def test_get_folders_empty_02(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == []


def test_get_folders_empty_03_invalid(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell 1")]

    (Path(temp_dir_list[0]) / ("ru_RU" + DictsFinder.dictExtensions[0])).touch()

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == []


def test_get_folders_01(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell 1")]
    _create_dict(temp_dir_list[0], "ru_RU")

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == [temp_dir_list[0]]


def test_get_folders_02(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == [temp_dir_list[0]]


def test_get_folders_03(tmp_path: Path) -> None:
    temp_dir_list = [
        _make_temp_dir(tmp_path, "Абырвалг spell 1"),
        _make_temp_dir(tmp_path, "Абырвалг spell 2"),
    ]
    _create_dict(temp_dir_list[0], "ru_RU")
    _create_dict(temp_dir_list[1], "ru_RU")

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == [
        temp_dir_list[0],
        temp_dir_list[1],
    ]


def test_get_folders_04(tmp_path: Path) -> None:
    temp_dir_list = [_make_temp_dir(tmp_path, "Абырвалг spell 1")]
    _create_dict(temp_dir_list[0], "ru_RU")

    temp_dir_list.append(_make_temp_dir(tmp_path, "Абырвалг spell 2"))
    _create_dict(temp_dir_list[1], "ru_RU")
    _create_dict(temp_dir_list[1], "en_US")

    finder = DictsFinder(temp_dir_list)
    assert finder.getFoldersForLang("ru_RU") == [
        temp_dir_list[0],
        temp_dir_list[1],
    ]
    assert finder.getFoldersForLang("en_US") == [temp_dir_list[1]]
