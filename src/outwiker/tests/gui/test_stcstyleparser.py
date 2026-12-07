"""Tests for the parsing of the styles of the StyledTextCtrl."""

from outwiker.gui.stcstyle import StcStyle


def test_default_style():
    style = StcStyle()
    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#000000"
    assert style.back == "#FFFFFF"


def test_create_style_01():
    style = StcStyle(fore="#556677")
    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#556677"
    assert style.back == "#FFFFFF"


def test_create_style_02():
    style = StcStyle(bold=True)
    assert style.bold is True
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#000000"
    assert style.back == "#FFFFFF"


def test_to_string_01():
    style = StcStyle()
    assert style.tostr() == "fore:#000000,back:#FFFFFF"


def test_to_string_02():
    style = StcStyle(bold=True)
    assert style.tostr() == "fore:#000000,back:#FFFFFF,bold"


def test_to_string_03():
    style = StcStyle(bold=True, italic=True)
    assert style.tostr() == "fore:#000000,back:#FFFFFF,bold,italic"


def test_to_string_04():
    style = StcStyle(bold=True, italic=True, underline=True)
    assert style.tostr() == "fore:#000000,back:#FFFFFF,bold,italic,underline"


def test_to_string_05():
    style = StcStyle(fore="#AAAAAA", back="#BBBBBB", bold=True)
    assert style.tostr() == "fore:#AAAAAA,back:#BBBBBB,bold"


def test_to_string_06():
    style = StcStyle(fore="", back="", bold=True)
    assert style.tostr() == "bold"


def test_to_string_07():
    style = StcStyle(fore="", back="", bold=True, italic=True)
    assert style.tostr() == "bold,italic"


def test_parse_01():
    style = StcStyle.parse("")

    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#000000"
    assert style.back == "#FFFFFF"


def test_parse_02():
    style = StcStyle.parse("fore:#000000")

    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#000000"
    assert style.back == "#FFFFFF"


def test_parse_03():
    style = StcStyle.parse("fore:#000000,bold")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#000000"
    assert style.back == "#FFFFFF"


def test_parse_04():
    style = StcStyle.parse("fore:#AAAAAA")

    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#FFFFFF"


def test_parse_05():
    style = StcStyle.parse("FORE:#AAAAAA")

    assert style.bold is False
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#FFFFFF"


def test_parse_06():
    style = StcStyle.parse("fore:#AAAAAA,bold")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#FFFFFF"


def test_parse_07():
    style = StcStyle.parse(" fore:#AAAAAA, bold ")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#FFFFFF"


def test_parse_08():
    style = StcStyle.parse("fore:#AAAAAA,back:#222222,bold")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#222222"


def test_parse_09():
    style = StcStyle.parse("fore:#AAAAAA,back:#222222,bold,italic")

    assert style.bold is True
    assert style.italic is True
    assert style.underline is False
    assert style.fore == "#AAAAAA"
    assert style.back == "#222222"


def test_parse_10():
    style = StcStyle.parse("fore:#AAAAAA,back:#222222,bold,italic,underline")

    assert style.bold is True
    assert style.italic is True
    assert style.underline is True
    assert style.fore == "#AAAAAA"
    assert style.back == "#222222"


def test_parse_11():
    style = StcStyle.parse(" fore:#AAAAAA , back:#222222 , bold,italic , underline ")

    assert style.bold is True
    assert style.italic is True
    assert style.underline is True
    assert style.fore == "#AAAAAA"
    assert style.back == "#222222"


def test_parse_12():
    style = StcStyle.parse("fore:#AAAAAA,back:#222222,bold,underline")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is True
    assert style.fore == "#AAAAAA"
    assert style.back == "#222222"


def test_parse_13():
    style = StcStyle.parse("back:#222222,bold,underline")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is True
    assert style.fore == "#000000"
    assert style.back == "#222222"


def test_parse_14():
    style = StcStyle.parse("back:#222222,bold,,,underline")

    assert style.bold is True
    assert style.italic is False
    assert style.underline is True
    assert style.fore == "#000000"
    assert style.back == "#222222"


def test_parse_invalid():
    assert StcStyle.parse("sdgsgd") is None
    assert StcStyle.parse("fore:#AAAAAA,back:#222222,boldasdfa") is None


def test_check_color_string():
    assert StcStyle.checkColorString("#000000")
    assert StcStyle.checkColorString(" #000000 ")
    assert StcStyle.checkColorString("#AA00FF")
    assert StcStyle.checkColorString("#aa00ff")

    assert not StcStyle.checkColorString("AA00FF")
    assert not StcStyle.checkColorString("#AA00FF0")
    assert not StcStyle.checkColorString("#AA00GG")
    assert not StcStyle.checkColorString("#A0F")
