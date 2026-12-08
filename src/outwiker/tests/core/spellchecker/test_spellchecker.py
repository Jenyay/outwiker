"""Tests for the SpellChecker class."""

import shutil
from pathlib import Path

import pytest

from outwiker.core.spellchecker.dictsfinder import DictsFinder
from outwiker.core.spellchecker.spellchecker import SpellChecker
from outwiker.core.spellchecker.spellcheckersfactory import SpellCheckersFactory


@pytest.fixture
def dicts_path(tmp_path: Path) -> Path:
    """Empty folder for the spell checker dictionaries."""
    path = tmp_path / "dicts"
    path.mkdir()
    return path


@pytest.fixture
def checker_factory(dicts_path: Path) -> SpellCheckersFactory:
    """Factory of the spell checkers over the temporary dictionaries folder."""
    return SpellCheckersFactory([str(dicts_path)])


def _copy_dict_from(lang: str, src_dict_path: Path, dicts_path: Path) -> None:
    for extension in (".dic", ".aff"):
        shutil.copy(src_dict_path / (lang + extension), dicts_path)


def _copy_dict(lang: str, dicts_path: Path) -> None:
    _copy_dict_from(lang, Path("src", "outwiker", "data", "spell"), dicts_path)


def test_empty_01(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker([], use_custom_dict=False)
    assert checker.check("ывпаывапыв")


def test_ru_01(dicts_path: Path, checker_factory: SpellCheckersFactory) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    assert checker.check("Проверка")
    assert not checker.check("ывпывапыяа")


def test_en_01(dicts_path: Path, checker_factory: SpellCheckersFactory) -> None:
    _copy_dict("en_US", dicts_path)
    checker = checker_factory.getSpellChecker(["en_US"], use_custom_dict=False)
    assert checker.check("test")
    assert not checker.check("asdfasfffadsf")


def test_en_02(dicts_path: Path, checker_factory: SpellCheckersFactory) -> None:
    _copy_dict("en_US", dicts_path)
    checker = checker_factory.getSpellChecker(["en_US"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True

    errors = checker.findErrors("  test   ")
    assert errors == []


def test_numbers_01(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True
    assert checker.check("ыяаывфафыа123")


def test_numbers_02(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = False
    assert not checker.check("ыяаывфафыа123")


def test_ru_yo_01(dicts_path: Path, checker_factory: SpellCheckersFactory) -> None:
    _copy_dict("ru_YO", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_YO"], use_custom_dict=False)
    assert checker.check("ёж")


def test_ru_en_01(dicts_path: Path, checker_factory: SpellCheckersFactory) -> None:
    _copy_dict("ru_RU", dicts_path)
    _copy_dict("en_US", dicts_path)
    checker = checker_factory.getSpellChecker(
        ["ru_RU", "en_US"], use_custom_dict=False
    )
    assert checker.check("Проверка")
    assert checker.check("cat")
    assert not checker.check("ывпывапыяа")
    assert not checker.check("adfasdfasd")

    finder = DictsFinder([str(dicts_path)])
    langs = sorted(finder.getLangList())

    assert langs == ["en_US", "ru_RU"]


def test_user_dict_01(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    word = "ывпывапыяа"

    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=True)
    assert checker.check("Проверка")
    assert not checker.check(word)

    checker.addToCustomDict(word)
    assert checker.check(word)

    checker2 = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=True)
    assert checker2.check(word)


def test_user_dict_no_lang(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    word = "ывпывапыяа"

    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker([], use_custom_dict=True)

    assert not checker.check(word)

    checker.addToCustomDict(word)
    assert checker.check(word)

    checker2 = checker_factory.getSpellChecker([], use_custom_dict=True)
    assert checker2.check(word)


def test_find_errors_01(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True
    errors = checker.findErrors("")
    assert errors == []


def test_find_errors_02(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True

    errors = checker.findErrors("  проверка   ")
    assert errors == []


def test_find_errors_03(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True

    errors = checker.findErrors("ййй")
    assert errors == [("ййй", 0, 3)]


def test_find_errors_04(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True

    errors = checker.findErrors("ййй12")
    assert errors == []


def test_find_errors_05(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = False

    errors = checker.findErrors("ййй12")
    assert errors == [("ййй12", 0, 5)]


def test_find_errors_06(
    dicts_path: Path, checker_factory: SpellCheckersFactory
) -> None:
    _copy_dict("ru_RU", dicts_path)
    checker = checker_factory.getSpellChecker(["ru_RU"], use_custom_dict=False)
    checker.skipWordsWithNumbers = True

    errors = checker.findErrors("проверка ййй ээээ тест")
    assert errors == [("ййй", 9, 12), ("ээээ", 13, 17)]
