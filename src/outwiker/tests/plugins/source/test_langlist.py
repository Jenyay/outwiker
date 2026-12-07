"""Tests for the language list of the Source plugin."""

from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def langlist(plugin_loader: PluginsLoader) -> Any:
    """Language list of the Source plugin."""
    from source.langlist import LangList

    return LangList()


def test_all(langlist) -> None:
    assert "Ada" in langlist.allNames()
    assert "HTML + Angular2" in langlist.allNames()
    assert "1S" in langlist.allNames()


def test_get_all_designations(langlist) -> None:
    assert langlist.getAllDesignations("Ada") == ("ada", "ada95", "ada2005")
    assert langlist.getAllDesignations("ANTLR") == ("antlr",)


def test_get_all_designations_invalid(langlist) -> None:
    assert langlist.getAllDesignations("adsfa asdfadf") is None


def test_get_designation(langlist) -> None:
    assert langlist.getDesignation("Ada") == "ada"
    assert langlist.getDesignation("ANTLR") == "antlr"
    assert langlist.getDesignation("C++") == "cpp"


def test_get_designation_invalid(langlist) -> None:
    assert langlist.getDesignation("adfasdfaf") is None


def test_get_lang_name(langlist) -> None:
    assert langlist.getLangName("ada") == "Ada"
    assert langlist.getLangName("ada2005") == "Ada"
    assert langlist.getLangName("html+spitfire") == "HTML+Cheetah"


def test_get_lang_name_invalid(langlist) -> None:
    assert langlist.getLangName("asdfadsfads") is None
