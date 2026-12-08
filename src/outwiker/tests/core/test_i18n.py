"""Tests for the localization helpers."""

import pytest

import outwiker.core.i18n


def test_get_lang() -> None:
    langs = outwiker.core.i18n.getLanguages()
    assert len(langs) == 5
    langs.index("de")
    langs.index("en")
    langs.index("ru")
    langs.index("sv")
    langs.index("uk")

    with pytest.raises(ValueError):
        langs.index("test")


def test_is_lang() -> None:
    path = "testdata/locale"

    assert outwiker.core.i18n.isLangDir(path, "ru")
    assert not outwiker.core.i18n.isLangDir(path, "test")
    assert outwiker.core.i18n.isLangDir(path, "test2")
