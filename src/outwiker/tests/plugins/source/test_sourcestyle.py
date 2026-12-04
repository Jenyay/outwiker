"""Tests for the highlighting styles of the (:source:) command."""

from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator


@pytest.fixture
def config(plugin_loader: PluginsLoader, application: Application) -> Iterator[Any]:
    """Source plugin configuration with an empty config section."""
    plugin_config = plugin_loader["Source"].config

    application.config.remove_section(plugin_config.section)

    yield plugin_config

    application.config.remove_section(plugin_config.section)


@pytest.fixture
def make_html(
    application: Application,
    plugin_loader: PluginsLoader,
    single_wiki_page: WikiPage,
) -> Callable[[str], str]:
    """Function generating the page HTML for the given wiki notation."""

    def _make_html(text: str) -> str:
        single_wiki_page.content = text
        generator = HtmlGenerator(single_wiki_page, application)
        return generator.makeHtml(Style().getPageStyle(single_wiki_page))

    return _make_html


@pytest.fixture
def python_source() -> str:
    """Example of the Python source code inserted into the page."""
    return '''import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
'''


@pytest.fixture
def source_file(single_wiki_page: WikiPage, samplefiles_path: Path) -> str:
    """Name of the attached file with the Python source code."""
    path = samplefiles_path / "sources" / "source_utf8.py"
    Attachment(single_wiki_page).attach([str(path)])
    return path.name


def _assert_highlighted_python(result: str) -> None:
    """Markup of the highlighted source code common for all the styles."""
    assert (
        '        <span class="nb">print</span> <span class="s2">"Hello world!!!"</span>'
        in result
    )
    assert (
        '<span class="kn">import</span><span class="w"> </span><span class="nn">os</span>'
        in result
    )


def _assert_default_style(result: str) -> None:
    """CSS rules of the default highlighting style."""
    assert ".highlight-default .c" in result
    assert (
        ".highlight-default .c { color: #3D7B7B; font-style: italic } /* Comment */"
        in result
    )


def _assert_vim_style(result: str) -> None:
    """CSS rules of the vim highlighting style."""
    assert ".highlight-vim .c" in result
    assert ".highlight-vim .c { color: #000080 } /* Comment */" in result


def _assert_parent_bg_style(result: str) -> None:
    """CSS rules and markup of the style using the page background."""
    assert (
        ".highlight-vim-parentbg pre {padding: 0px; border: none; "
        "color: inherit; background-color: inherit; margin:0px; }" in result
    )
    assert (
        ".highlight-vim-parentbg {color: inherit; background-color: inherit }" in result
    )
    assert '<div class="highlight-vim-parentbg">' in result


def test_default_style(make_html, python_source) -> None:
    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_default_style(result)
    _assert_highlighted_python(result)


def test_default_invalid_style(config, make_html, python_source) -> None:
    config.defaultStyle.value = "invalid_blablabla"

    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_default_style(result)
    _assert_highlighted_python(result)


def test_default_empty_style(config, make_html, python_source) -> None:
    config.defaultStyle.value = ""

    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_default_style(result)
    _assert_highlighted_python(result)


def test_default_style_vim(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_vim_style(result)
    _assert_highlighted_python(result)


def test_invalid_style(make_html, python_source) -> None:
    text = (
        f'(:source lang="python" tabwidth=4 style="invalid_bla-bla-bla":)'
        f"{python_source}(:sourceend:)"
    )

    result = make_html(text)

    _assert_default_style(result)
    _assert_highlighted_python(result)


def test_style_vim(make_html, python_source) -> None:
    text = (
        f'(:source lang="python" tabwidth=4 style="vim":){python_source}(:sourceend:)'
    )

    result = make_html(text)

    _assert_vim_style(result)
    _assert_highlighted_python(result)


def test_several_styles(make_html, python_source) -> None:
    text = f"""(:source lang="python" tabwidth=4 style="vim":){python_source}(:sourceend:)

(:source lang="python" tabwidth=4:){python_source}(:sourceend:)"""

    result = make_html(text)

    _assert_vim_style(result)
    _assert_default_style(result)
    _assert_highlighted_python(result)
    assert '<div class="highlight-default">' in result
    assert '<div class="highlight-vim">' in result


def test_default_style_file(make_html, python_source, source_file) -> None:
    text = (
        f'(:source lang="python" tabwidth=4 file="{source_file}":)'
        f"{python_source}(:sourceend:)"
    )

    result = make_html(text)

    _assert_default_style(result)


def test_default_invalid_style_file(
    config, make_html, python_source, source_file
) -> None:
    config.defaultStyle.value = "invalid_blablabla"

    text = (
        f'(:source lang="python" tabwidth=4 file="{source_file}":)'
        f"{python_source}(:sourceend:)"
    )

    result = make_html(text)

    _assert_default_style(result)


def test_default_empty_style_file(
    config, make_html, python_source, source_file
) -> None:
    config.defaultStyle.value = ""

    text = (
        f'(:source lang="python" tabwidth=4 file="{source_file}":)'
        f"{python_source}(:sourceend:)"
    )

    result = make_html(text)

    _assert_default_style(result)


def test_default_style_vim_file(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_vim_style(result)


def test_parent_bg_1(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    result = make_html(
        f'(:source lang="python" tabwidth=4:){python_source}(:sourceend:)'
    )

    assert (
        ".highlight-vim pre {padding: 0px; border: none; "
        "color: inherit; background-color: inherit; margin:0px; }" in result
    )
    assert ".highlight-vim {color: inherit; background-color: inherit }" not in result


def test_parent_bg_2(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    result = make_html(
        f'(:source lang="python" tabwidth=4 parentbg:){python_source}(:sourceend:)'
    )

    _assert_parent_bg_style(result)
    assert ".highlight-vim {color: inherit; background-color: inherit }" not in result
    assert '<div class="highlight-vim">' not in result


def test_parent_bg_3(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    result = make_html(
        f'(:source lang="python" parentbg tabwidth=4:){python_source}(:sourceend:)'
    )

    _assert_parent_bg_style(result)
    assert ".highlight-vim {color: inherit; background-color: inherit }" not in result
    assert '<div class="highlight-vim">' not in result


def test_parent_bg_4(config, make_html, python_source) -> None:
    config.defaultStyle.value = "vim"

    text = f"""(:source lang="python" tabwidth=4:){python_source}(:sourceend:)

        (:source lang="python" tabwidth=4 parentbg:){python_source}(:sourceend:)"""

    result = make_html(text)

    _assert_parent_bg_style(result)
    assert ".highlight-vim {color: inherit; background-color: inherit }" not in result
    assert '<div class="highlight-vim">' in result
