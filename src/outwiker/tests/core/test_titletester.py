"""Tests for the page title testers."""

import pytest

from outwiker.core.pagetitletester import (
    LinuxPageTitleTester,
    PageTitleError,
    PageTitleWarning,
    WindowsPageTitleTester,
)


def test_valid_win() -> None:
    title = "Обычный нормальный заголовок %gg"

    tester = WindowsPageTitleTester()
    tester.test(title)


def test_valid_linux() -> None:
    title = "Обычный нормальный заголовок %gg"

    tester = LinuxPageTitleTester()
    tester.test(title)


def test_dot_win() -> None:
    title = " . "

    tester = WindowsPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_dot_linux() -> None:
    title = " . "

    tester = LinuxPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_empty_title_win() -> None:
    title = ""

    tester = WindowsPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_empty_title_linux() -> None:
    title = ""

    tester = LinuxPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_space_title_win() -> None:
    title = "  "

    tester = WindowsPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_space_title_linux() -> None:
    title = "  "

    tester = LinuxPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_invalid_symbols_windows() -> None:
    invalid_characters = '><|?*/\\:"\0'

    template = "Бла-бла-бла {0} И еще текст"
    tester = WindowsPageTitleTester()

    for char in invalid_characters:
        title = template.format(char)
        with pytest.raises(PageTitleError):
            tester.test(title)


def test_invalid_symbols_linux() -> None:
    invalid_characters = "\0\\/"

    template = "Бла-бла-бла {0} И еще текст"
    tester = LinuxPageTitleTester()

    for char in invalid_characters:
        title = template.format(char)
        with pytest.raises(PageTitleError):
            tester.test(title)


def test_warning_symbols_linux() -> None:
    invalid_characters = '><|?*:"'

    template = "Бла-бла-бла {0} И еще текст"
    tester = LinuxPageTitleTester()

    for char in invalid_characters:
        title = template.format(char)
        with pytest.raises(PageTitleWarning):
            tester.test(title)


def test_warning_percent_windows() -> None:
    title_list = [
        "Заголовок %10 бла-бла-бла",
        "Заголовок %aa бла-бла-бла",
        "Заголовок %AA бла-бла-бла",
        "Заголовок %1f бла-бла-бла",
        "Заголовок %1F бла-бла-бла",
    ]

    tester = WindowsPageTitleTester()
    for title in title_list:
        with pytest.raises(PageTitleWarning):
            tester.test(title)


def test_warning_percent_linux() -> None:
    title_list = [
        "Заголовок %10 бла-бла-бла",
        "Заголовок %aa бла-бла-бла",
        "Заголовок %AA бла-бла-бла",
        "Заголовок %1f бла-бла-бла",
        "Заголовок %1F бла-бла-бла",
    ]

    tester = LinuxPageTitleTester()
    for title in title_list:
        with pytest.raises(PageTitleWarning):
            tester.test(title)


def test_underline_linux() -> None:
    title = "__Заголовок с подчеркиванием"

    tester = LinuxPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_underline_windows() -> None:
    title = "__Заголовок с подчеркиванием"

    tester = WindowsPageTitleTester()
    with pytest.raises(PageTitleError):
        tester.test(title)


def test_replace_01() -> None:
    title = 'А>б<ы|р?в\\а:л"г*А/бырвалг'
    tester = WindowsPageTitleTester()

    result = tester.replaceDangerousSymbols(title, "_")
    assert result == "А_б_ы_р_в_а_л_г_А_бырвалг"


def test_replace_02() -> None:
    title = "Абырвалг%aa%12%1a%a1Абырвалг"
    tester = WindowsPageTitleTester()

    result = tester.replaceDangerousSymbols(title, "_")
    assert result == "Абырвалг____Абырвалг"
