"""Tests for converting a dictionary to a string of HTML attributes."""

from outwiker.api.core.text import dictToStr


def test_dict_to_str_01_empty() -> None:
    params = {}
    result = dictToStr(params)

    validResult = ""

    assert result == validResult


def test_dict_to_str_02() -> None:
    params = {"param1": 10}
    result = dictToStr(params)

    validResult = 'param1="10"'

    assert result == validResult


def test_dict_to_str_03() -> None:
    params = {
        "param1": 10,
        "Параметр2": "абырвалг",
    }
    result = dictToStr(params)

    validResult = 'param1="10", Параметр2="абырвалг"'

    assert result == validResult


def test_dict_to_str_04() -> None:
    params = {
        "param1": 10,
        "Параметр2": "абыр'валг",
    }
    result = dictToStr(params)

    validResult = 'param1="10", Параметр2="абыр\'валг"'

    assert result == validResult


def test_dict_to_str_05() -> None:
    params = {
        "param1": 10,
        "Параметр2": 'абыр"валг',
    }
    result = dictToStr(params)

    validResult = 'param1="10", Параметр2=\'абыр"валг\''

    assert result == validResult


def test_dict_to_str_06() -> None:
    params = {
        "param1": 10,
        "Параметр2": "аб'ыр\"валг",
    }
    result = dictToStr(params)

    validResult = 'param1="10", Параметр2="аб\'ыр\\"валг"'

    assert result == validResult


def test_dict_to_str_07() -> None:
    params = {
        "param1": 10,
        "Параметр2": "",
    }
    result = dictToStr(params)

    validResult = 'param1="10", Параметр2=""'

    assert result == validResult
