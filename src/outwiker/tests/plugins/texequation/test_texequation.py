"""Tests for the equations of the TeXEquation plugin."""

from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.thumbnails import Thumbnails
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def parser(
    plugin_loader_gui: PluginsLoader,
    application: Application,
    single_wiki_page: WikiPage,
) -> Any:
    """Wiki parser with the equation commands of the plugin under test."""
    return ParserFactory().make(single_wiki_page, application)


def _katex_full_path(parser: Any) -> Path:
    """Path to the KaTeX files of the page."""
    from texequation.defines import KATEX_DIR_NAME

    return Path(parser.page.path) / Thumbnails.getRelativeThumbDir() / KATEX_DIR_NAME


def test_plugin_load(plugin_loader_gui: PluginsLoader) -> None:
    assert len(plugin_loader_gui) == 1


def test_inline_01(parser: Any) -> None:
    eqn = "y = f(x)"
    text = f"{{$ {eqn} $}}"

    result_lines = [
        '<span class="texequation-inline" id="texequation-inline-0"></span>',
    ]

    footer_lines = [
        'var element_0 = document.getElementById("texequation-inline-0");',
        f'katex.render("{eqn}",',
    ]

    result = parser.toHtml(text)

    for line in result_lines:
        assert line in result

    for line in footer_lines:
        assert line in parser.footer

    full_path = _katex_full_path(parser)
    assert full_path.exists(), str(full_path)


def test_inline_02(parser: Any) -> None:
    eqn1 = "y = f1(x)"
    eqn2 = "y = f2(x)"
    text = f"{{$ {eqn1} $}} {{$ {eqn2} $}}"

    result_lines = [
        '<span class="texequation-inline" id="texequation-inline-0"></span>',
        '<span class="texequation-inline" id="texequation-inline-1"></span>',
    ]

    footer_lines = [
        'var element_0 = document.getElementById("texequation-inline-0");',
        'var element_1 = document.getElementById("texequation-inline-1");',
        f'katex.render("{eqn1}",',
        f'katex.render("{eqn2}",',
    ]

    result = parser.toHtml(text)

    for line in result_lines:
        assert line in result

    for line in footer_lines:
        assert line in parser.footer

    full_path = _katex_full_path(parser)
    assert full_path.exists(), str(full_path)


def test_inline_03(parser: Any) -> None:
    eqn = "y = f(x)"
    text = f"Это строчная формула. {{$ {eqn} $}} Она не разрывает строку."

    result = parser.toHtml(text)

    assert (
        'Это строчная формула. <span class="texequation-inline" '
        'id="texequation-inline-0"></span> Она не разрывает строку.' in result
    )


def test_block_01(parser: Any) -> None:
    eqn = "y = f(x)"
    text = f"{{$$ {eqn} $$}}"

    result_lines = [
        '<span class="texequation-block" id="texequation-block-0"></span>',
    ]

    footer_lines = [
        'var element_0 = document.getElementById("texequation-block-0");',
        f'katex.render("{eqn}",',
    ]

    result = parser.toHtml(text)

    for line in result_lines:
        assert line in result

    for line in footer_lines:
        assert line in parser.footer

    full_path = _katex_full_path(parser)
    assert full_path.exists(), str(full_path)


def test_block_02(parser: Any) -> None:
    eqn1 = "y = f1(x)"
    eqn2 = "y = f2(x)"

    text = f"{{$$ {eqn1} $$}} {{$$ {eqn2} $$}}"

    result_lines = [
        '<span class="texequation-block" id="texequation-block-0"></span>',
        '<span class="texequation-block" id="texequation-block-1"></span>',
    ]

    footer_lines = [
        'var element_0 = document.getElementById("texequation-block-0");',
        'var element_1 = document.getElementById("texequation-block-1");',
        f'katex.render("{eqn1}",',
        f'katex.render("{eqn2}",',
    ]

    result = parser.toHtml(text)

    for line in result_lines:
        assert line in result

    for line in footer_lines:
        assert line in parser.footer

    full_path = _katex_full_path(parser)
    assert full_path.exists(), str(full_path)


def test_mixed_01(parser: Any) -> None:
    eqn1 = "y = f1(x)"
    eqn2 = "y = f2(x)"

    text = f"{{$$ {eqn1} $$}} {{$ {eqn2} $}}"

    result_lines = [
        '<span class="texequation-block" id="texequation-block-0"></span>',
        '<span class="texequation-inline" id="texequation-inline-0"></span>',
    ]

    footer_lines = [
        'var element_0 = document.getElementById("texequation-block-0");',
        'var element_0 = document.getElementById("texequation-inline-0");',
        f'katex.render("{eqn1}",',
        f'katex.render("{eqn2}",',
    ]

    result = parser.toHtml(text)

    for line in result_lines:
        assert line in result

    for line in footer_lines:
        assert line in parser.footer

    full_path = _katex_full_path(parser)
    assert full_path.exists(), str(full_path)
