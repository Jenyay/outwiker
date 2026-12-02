"""Tests for the Snippets plugin wiki command."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage, createNotesTree
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory
from outwiker.utilites.textfile import writeTextFile


@pytest.fixture
def snippets_dir(tmp_path: Path) -> Path:
    """Temporary snippets directory used instead of the user profile one."""
    path = tmp_path / "snippets"
    path.mkdir()
    return path


@pytest.fixture
def test_page(tmp_path: Path) -> WikiPage:
    """Wiki page for which the snippets are processed."""
    wikipath = tmp_path / "wiki"
    wikipath.mkdir()
    return WikiPageFactory().create(createNotesTree(wikipath), "Страница 1", [])


@pytest.fixture
def create_snippet(snippets_dir: Path) -> Callable[[str, str], Path]:
    """Factory writing a snippet file to the temporary snippets directory."""

    def _create(name: str, text: str) -> Path:
        fname = snippets_dir / name
        writeTextFile(fname, text)
        return fname

    return _create


@pytest.fixture
def parser(
    application: Application,
    plugin_loader_gui: PluginsLoader,
    test_page: WikiPage,
    snippets_dir: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> Any:
    """
    Wiki parser with the snippet command of the plugin under test.

    The plugin creates wx objects while loading, so the main window (the
    plugin_loader_gui fixture) is required.

    The plugin takes the snippets directory from the user profile, so it is
    replaced with the temporary one created by the snippets_dir fixture.
    """
    import snippets.controller

    monkeypatch.setattr(
        snippets.controller, "getSnippetsDir", lambda: str(snippets_dir)
    )

    return ParserFactory().make(test_page, application)


def test_empty(parser: Any) -> None:
    """The empty snippet produces the empty result."""
    text = "(:snip:)(:snipend:)"

    result = parser.toHtml(text)

    assert result == ""


def test_content_simple(parser: Any) -> None:
    """The snippet text is returned as is."""
    text = "(:snip:)Шаблон(:snipend:)"

    result = parser.toHtml(text)

    assert result == "Шаблон"


def test_content_global_var_title(parser: Any) -> None:
    """The __title variable is replaced with the page title."""
    text = "(:snip:){{__title}}(:snipend:)"

    result = parser.toHtml(text)

    assert result == "Страница 1"


def test_content_var_01(parser: Any) -> None:
    """The variable from the command parameters is substituted."""
    text = '(:snip var="Переменная":){{var}}(:snipend:)'

    result = parser.toHtml(text)

    assert result == "Переменная"


def test_content_var_02(parser: Any) -> None:
    """The missing variable is replaced with the empty string."""
    text = "(:snip:){{var}}(:snipend:)"

    result = parser.toHtml(text)

    assert result == ""


def test_content_var_03(parser: Any) -> None:
    """The variable with another name is not substituted."""
    text = '(:snip var2="Переменная":){{var}}(:snipend:)'

    result = parser.toHtml(text)

    assert result == ""


def test_content_include(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The template included by the snippet is processed."""
    text = '(:snip:){% include "included" %}(:snipend:)'
    create_snippet("included", "Включенный текст")

    result = parser.toHtml(text)

    assert result == "Включенный текст"


def test_content_invalid_01(parser: Any) -> None:
    """The syntax error is reported without a traceback."""
    text = "(:snip:){% if %}(:snipend:)"

    result = parser.toHtml(text)

    assert "Traceback" not in result
    assert "<div class='__error'>" in result


def test_content_invalid_02(parser: Any) -> None:
    """The empty included template name is reported without a traceback."""
    text = "(:snip:){% include '' %}(:snipend:)"

    result = parser.toHtml(text)

    assert "Traceback" not in result
    assert "<div class='__error'>" in result


def test_content_invalid_03(parser: Any) -> None:
    """The missing included template is reported without a traceback."""
    text = "(:snip:){% include 'invalid' %}(:snipend:)"

    result = parser.toHtml(text)

    assert "Traceback" not in result
    assert "<div class='__error'>" in result


def test_file_empty_01(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The empty snippet file produces the empty result."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "")

    result = parser.toHtml(text)

    assert result == ""


def test_file_empty_02(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The empty snippet file produces the empty result."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "")

    result = parser.toHtml(text)

    assert result == ""


def test_file_simple(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The snippet from the file is returned as is."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "Текст шаблона")

    result = parser.toHtml(text)

    assert result == "Текст шаблона"


def test_file_global_var_title_01(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The __title variable in the snippet file is replaced with the page title."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "{{__title}}")

    result = parser.toHtml(text)

    assert result == "Страница 1"


def test_file_global_var_title_02(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The __title variable in the snippet file is replaced with the page title."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "{{__title}}")

    result = parser.toHtml(text)

    assert result == "Страница 1"


def test_file_global_var_title_alias(
    parser: Any, test_page: WikiPage, create_snippet: Callable[[str, str], Path]
) -> None:
    """The __title variable takes the page alias into account."""
    test_page.alias = "Псевдоним"
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "{{__title}}")

    result = parser.toHtml(text)

    assert result == "Псевдоним"


def test_file_var_01(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The variable from the command parameters is substituted into the file snippet."""
    text = '(:snip file="testsnip" varname="Переменная":)(:snipend:)'
    create_snippet("testsnip", "{{varname}}")

    result = parser.toHtml(text)

    assert result == "Переменная"


def test_file_var_02(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The missing variable in the file snippet is replaced with the empty string."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", "{{varname}}")

    result = parser.toHtml(text)

    assert result == ""


def test_file_var_03(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The __text variable is replaced with the command content."""
    text = '(:snip file="testsnip":)Текст(:snipend:)'
    create_snippet("testsnip", "{{__text}}")

    result = parser.toHtml(text)

    assert result == "Текст"


def test_file_invalid(parser: Any) -> None:
    """The missing snippet file is reported without a traceback."""
    text = '(:snip file="invalid":)(:snipend:)'

    result = parser.toHtml(text)

    assert "Traceback" not in result
    assert "<div class='__error'>" in result


def test_file_include_01(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The template included by the file snippet is processed."""
    text = '(:snip file="testsnip":)(:snipend:)'
    create_snippet("testsnip", '{% include "included" %}')
    create_snippet("included", "Включение")

    result = parser.toHtml(text)

    assert result == "Включение"


def test_file_include_02(
    parser: Any, create_snippet: Callable[[str, str], Path]
) -> None:
    """The variables are passed to the template included by the file snippet."""
    text = '(:snip file="testsnip" var="Переменная":)(:snipend:)'
    create_snippet("testsnip", '{% include "included" %}')
    create_snippet("included", "{{var}}")

    result = parser.toHtml(text)

    assert result == "Переменная"
