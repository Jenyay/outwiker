"""Tests for checking the plugin API versions."""

import outwiker.core.packageversion as pv


def test_equal() -> None:
    current_api_version = (1, 1)
    required = (1, 1)
    assert pv.checkSingleVersion(current_api_version, required) == pv.VERSION_OK


def test_great_minor() -> None:
    current_api_version = (1, 10)
    required = (1, 1)
    assert pv.checkSingleVersion(current_api_version, required) == pv.VERSION_OK


def test_less_minor() -> None:
    current_api_version = (1, 1)
    required = (1, 10)
    assert (
        pv.checkSingleVersion(current_api_version, required)
        == pv.OUTWIKER_MUST_BE_UPGRADED
    )


def test_great_major() -> None:
    current_api_version = (2, 10)
    required = (1, 1)
    assert (
        pv.checkSingleVersion(current_api_version, required)
        == pv.PLUGIN_MUST_BE_UPGRADED
    )


def test_less_major() -> None:
    current_api_version = (1, 10)
    required = (2, 1)
    assert (
        pv.checkSingleVersion(current_api_version, required)
        == pv.OUTWIKER_MUST_BE_UPGRADED
    )


def test_ok_empty() -> None:
    current_api_version = (1, 1)
    required = []
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_01() -> None:
    current_api_version = (1, 1)
    required = [(1, 1)]
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_02() -> None:
    current_api_version = (1, 1)
    required = [(1, 1), (2, 0)]
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_03() -> None:
    current_api_version = (2, 0)
    required = [(1, 1), (2, 0)]
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_04() -> None:
    current_api_version = (2, 0)
    required = []
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_05() -> None:
    current_api_version = (2, 0)
    required = None
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_ok_06() -> None:
    current_api_version = (2, 10)
    required = [(2, 0)]
    assert pv.checkVersion(current_api_version, required) == pv.VERSION_OK


def test_fail_01() -> None:
    current_api_version = (2, 0)
    required = [(1, 1), (3, 0)]
    assert pv.checkVersion(current_api_version, required) != pv.VERSION_OK


def test_fail_02() -> None:
    current_api_version = (2, 10)
    required = [(2, 15)]
    assert (
        pv.checkVersion(current_api_version, required) == pv.OUTWIKER_MUST_BE_UPGRADED
    )


def test_fail_03() -> None:
    current_api_version = (2, 0)
    required = [(1, 0)]
    assert pv.checkVersion(current_api_version, required) == pv.PLUGIN_MUST_BE_UPGRADED
