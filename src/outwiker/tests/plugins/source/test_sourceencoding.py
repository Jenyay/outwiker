"""Tests for the source files in different encodings in the Source plugin."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def config(plugin_loader: PluginsLoader, application: Application) -> Iterator[Any]:
    """Source plugin configuration with an empty config section."""
    plugin_config = plugin_loader["Source"].config

    application.config.remove_section(plugin_config.section)

    yield plugin_config

    application.config.remove_section(plugin_config.section)


@pytest.fixture
def sources_path(samplefiles_path: Path) -> Path:
    """Directory with the sample source files in different encodings."""
    return samplefiles_path / "sources"


@pytest.fixture
def cp1251_source(single_wiki_page: WikiPage, sources_path: Path) -> None:
    """Attached C# source file in the cp1251 encoding."""
    Attachment(single_wiki_page).attach([sources_path / "source_cp1251.cs"])


@pytest.fixture
def utf8_source(single_wiki_page: WikiPage, sources_path: Path) -> None:
    """Attached Python source file in the utf8 encoding."""
    Attachment(single_wiki_page).attach([sources_path / "source_utf8.py"])


def test_highlight_file_encoding1(config, make_html, cp1251_source) -> None:
    """The encoding is set explicitly."""
    result = make_html('(:source file="source_cp1251.cs"  encoding="cp1251":)')

    assert (
        '<span class="k">using</span><span class="w"> </span>'
        '<span class="nn">System.Collections.Generic</span><span class="p">;</span>'
        in result
    )
    assert "Ошибка соединения с сервером" in result


def test_highlight_file_encoding2(config, make_html, cp1251_source) -> None:
    """A wrong encoding is set explicitly."""
    result = make_html('(:source file="source_cp1251.cs"  encoding="utf8":)')

    not_highlighted = (
        '<span class="k">using</span> <span class="nn">System.Collections.Generic</span>'
        '<span class="p">;</span>'
    )

    assert not_highlighted not in result
    assert "Ошибка соединения с сервером" not in result

    assert "Source" in result


def test_highlight_file_encoding3(config, make_html, cp1251_source) -> None:
    """A wrong encoding absent from the encodings list is set explicitly."""
    result = make_html('(:source file="source_cp1251.cs"  encoding="blablabla":)')

    not_highlighted = (
        '<span class="k">using</span> <span class="nn">System.Collections.Generic</span>'
        '<span class="p">;</span>'
    )

    assert not_highlighted not in result
    assert "Ошибка соединения с сервером" not in result

    assert "Source" in result


def test_highlight_file_encoding4(config, make_html, utf8_source) -> None:
    """A wrong encoding absent from the encodings list is set explicitly."""
    result = make_html('(:source file="source_utf8.py"  encoding="blablabla":)')

    assert (
        '<span class="kn">import</span> <span class="nn">os.path</span>' not in result
    )

    assert (
        '<span class="bp">self</span><span class="o">.</span>'
        '<span class="n">__correctSysPath</span><span class="p">()</span>' not in result
    )

    assert "Уничтожение(выгрузка) плагина." not in result

    assert "Source" in result
