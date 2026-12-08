"""Tests for the Version and StatusSet classes."""

import pytest

from outwiker.core.version import Status, StatusSet, Version


def test_equal() -> None:
    assert StatusSet.DEV == StatusSet.DEV
    assert StatusSet.BETA == StatusSet.BETA


def test_not_equal() -> None:
    assert StatusSet.DEV != StatusSet.BETA
    assert StatusSet.RELEASE != StatusSet.BETA


def test_custom_compare() -> None:
    assert StatusSet.DEV > Status("custom", -1)
    assert StatusSet.BETA < Status("custom", 10000)

    assert StatusSet.DEV >= Status("custom", -1)
    assert StatusSet.BETA <= Status("custom", 10000)


def test_less() -> None:
    assert StatusSet.BETA < StatusSet.RELEASE
    assert StatusSet.DEV < StatusSet.ALPHA
    assert StatusSet.ALPHA < StatusSet.ALPHA2
    assert StatusSet.ALPHA2 < StatusSet.BETA
    assert StatusSet.BETA < StatusSet.BETA2
    assert StatusSet.BETA2 < StatusSet.RC
    assert StatusSet.RC < StatusSet.RC2
    assert StatusSet.RC2 < StatusSet.RELEASE


def test_less_equal() -> None:
    assert StatusSet.BETA <= StatusSet.RELEASE
    assert StatusSet.DEV <= StatusSet.ALPHA
    assert StatusSet.ALPHA <= StatusSet.ALPHA2
    assert StatusSet.ALPHA2 <= StatusSet.BETA
    assert StatusSet.BETA <= StatusSet.BETA2
    assert StatusSet.BETA2 <= StatusSet.RC
    assert StatusSet.RC <= StatusSet.RC2
    assert StatusSet.RC2 <= StatusSet.RELEASE


def test_great_equal() -> None:
    assert StatusSet.BETA >= StatusSet.ALPHA
    assert StatusSet.ALPHA >= StatusSet.DEV


def test_to_string_1() -> None:
    ver = Version(1)
    assert str(ver) == "1"


def test_to_string_2() -> None:
    ver = Version(1, 0, 3)
    assert str(ver) == "1.0.3"


def test_to_string_3() -> None:
    ver = Version(1, 0, 6, status=StatusSet.BETA)
    assert str(ver) == "1.0.6 beta"


def test_to_string_4() -> None:
    ver = Version(1, 0, 6)
    assert str(ver) == "1.0.6"


def test_compare_other_types() -> None:
    assert Version(1, 0) is not None
    assert Version(1, 0) != "1.0"


def test_compare_equal() -> None:
    assert Version(1) == Version(1)
    assert Version(1, 2, 3) == Version(1, 2, 3)
    assert Version(1, 2, 3, status=StatusSet.BETA) == Version(
        1, 2, 3, status=StatusSet.BETA
    )


def test_compare_not_equal() -> None:
    assert Version(1) != Version(2)
    assert Version(1, 2, 3) != Version(1, 2, 4)
    assert Version(1, 2, 3, status=StatusSet.BETA) != Version(
        1, 2, 3, status=StatusSet.ALPHA
    )


def test_compare_great() -> None:
    assert Version(2) > Version(1)
    assert Version(1, 2, 4) > Version(1, 2, 3)
    assert Version(2, 2, 4) > Version(1, 2, 3)
    assert Version(1, 2, 3, status=StatusSet.RELEASE) > Version(
        1, 2, 3, status=StatusSet.BETA
    )
    assert Version(2, 2, 3, status=StatusSet.ALPHA) > Version(
        1, 2, 3, status=StatusSet.BETA
    )


def test_compare_great_equal() -> None:
    assert Version(2) >= Version(1)
    assert Version(1, 2, 4) >= Version(1, 2, 3)
    assert Version(2, 2, 4) >= Version(1, 2, 3)
    assert Version(1, 2, 3, status=StatusSet.RELEASE) >= Version(
        1, 2, 3, status=StatusSet.BETA
    )
    assert Version(2, 2, 3, status=StatusSet.ALPHA) >= Version(
        1, 2, 3, status=StatusSet.BETA
    )


def test_compare_less() -> None:
    assert Version(1) < Version(2)
    assert Version(1, 2, 2) < Version(1, 2, 3)
    assert Version(2, 2, 4) < Version(2, 6, 3)
    assert Version(1, 2, 3, status=StatusSet.ALPHA) < Version(
        1, 2, 3, status=StatusSet.BETA
    )
    assert Version(1, 2, 3, status=StatusSet.BETA) < Version(
        2, 2, 3, status=StatusSet.ALPHA
    )


def test_compare_less_equal() -> None:
    assert Version(1) <= Version(2)
    assert Version(1, 2, 2) <= Version(1, 2, 3)
    assert Version(2, 2, 4) <= Version(2, 6, 3)
    assert Version(1, 2, 3, status=StatusSet.ALPHA) <= Version(
        1, 2, 3, status=StatusSet.BETA
    )
    assert Version(1, 2, 3, status=StatusSet.BETA) <= Version(
        2, 2, 3, status=StatusSet.ALPHA
    )


def test_parse_1() -> None:
    assert Version.parse("1") == Version(1)


def test_parse_2() -> None:
    assert Version.parse("1.2.3") == Version(1, 2, 3), str(Version.parse("1.2.3"))


def test_parse_3() -> None:
    assert Version.parse("1.2.3 beta") == Version(1, 2, 3, status=StatusSet.BETA)
    assert Version.parse(" 1.2.3 dev") == Version(1, 2, 3, status=StatusSet.DEV)
    assert Version.parse("1.2.3  release ") == Version(
        1, 2, 3, status=StatusSet.RELEASE
    )
    assert Version.parse("1.2.3") == Version(1, 2, 3, status=StatusSet.RELEASE)


def test_parse_4() -> None:
    with pytest.raises(ValueError):
        Version.parse("abyrvalg")

    with pytest.raises(ValueError):
        Version.parse(".10.2.0")


def test_items_01() -> None:
    version = Version(1, 2, 3, 4)
    assert version[0] == 1
    assert version[1] == 2
    assert version[2] == 3
    assert version[3] == 4
    assert version[-1] == 4
    assert version[:2] == [1, 2]
    assert version[:-1] == [1, 2, 3]


def test_items_02() -> None:
    version = Version(1, 2, 3, 4)
    version[0] = 10
    version[1] = 11
    version[2] = 12
    version[3] = 13
    assert version[0] == 10
    assert version[1] == 11
    assert version[2] == 12
    assert version[3] == 13
