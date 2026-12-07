"""Tests for the highlighting of the attached source files in the Source plugin."""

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
def attached_source(single_wiki_page: WikiPage, sources_path: Path) -> None:
    """Attached Python source file in the utf8 encoding."""
    Attachment(single_wiki_page).attach([sources_path / "source_utf8.py"])


@pytest.fixture
def attached_source_subdir(single_wiki_page: WikiPage, sources_path: Path) -> None:
    """Python source file attached into the nested subdirectory."""
    subdir = "subdir 1/subdir 2/"
    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)
    attach.attach([sources_path / "source_utf8.py"], subdir=subdir)


def test_highlight_file1(config, make_html, attached_source) -> None:
    result = make_html('(:source file="source_utf8.py" lang="text":)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file2(config, make_html, attached_source) -> None:
    result = make_html('(:source file="Attach:source_utf8.py" lang="text":)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file3(config, make_html, attached_source) -> None:
    result = make_html('(:source file="  source_utf8.py  " lang="text":)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file4(config, make_html, attached_source) -> None:
    result = make_html('(:source file="  Attach:source_utf8.py  " lang="text":)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file5(config, make_html, attached_source) -> None:
    result = make_html('(:source file="source_utf8.py" lang="text":)(:sourceend:)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file6(config, make_html, attached_source) -> None:
    result = make_html(
        '(:source file="source_utf8.py" lang="text":)bla-bla-bla(:sourceend:)'
    )

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result
    assert "bla-bla-bla" not in result


def test_highlight_file7(config, make_html, attached_source) -> None:
    """The language for the highlighting is set explicitly."""
    result = make_html('(:source file="source_utf8.py" lang="python":)')

    assert (
        '<span class="kn">import</span><span class="w"> </span>'
        '<span class="nn">os.path</span>' in result
    )
    assert (
        '<span class="bp">self</span><span class="o">.</span>'
        '<span class="n">__correctSysPath</span><span class="p">()</span>' in result
    )


def test_highlight_file8(config, make_html, attached_source) -> None:
    """The language is not set explicitly."""
    result = make_html('(:source file="source_utf8.py":)')

    assert (
        '<span class="kn">import</span><span class="w"> </span>'
        '<span class="nn">os.path</span>' in result
    )
    assert (
        '<span class="bp">self</span><span class="o">.</span>'
        '<span class="n">__correctSysPath</span><span class="p">()</span>' in result
    )


def test_highlight_file9(config, make_html, attached_source) -> None:
    """The explicit language does not match the file extension."""
    result = make_html('(:source file="source_utf8.py" lang="text":)')

    assert (
        '<span class="kn">import</span><span class="w"> </span>'
        '<span class="nn">os.path</span>' not in result
    )
    assert "import os.path" in result

    assert (
        '<span class="bp">self</span><span class="o">.</span>'
        '<span class="n">__correctSysPath</span><span class="p">()</span>' not in result
    )
    assert "__correctSysPath()" in result


def test_highlight_file10(config, make_html) -> None:
    """The attached file with the requested name does not exist."""
    result = make_html('(:source file="source_utf8111.py" lang="text":)')

    assert "source_utf8111.py" in result


def test_highlight_file_subdir_forward_slash(
    config, make_html, attached_source_subdir
) -> None:
    result = make_html('(:source file="subdir 1/subdir 2/source_utf8.py" lang="text":)')

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file_subdir_back_slash(
    config, make_html, attached_source_subdir
) -> None:
    result = make_html(
        r'(:source file="subdir 1\subdir 2\source_utf8.py" lang="text":)'
    )

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file_subdir_forward_slash_with_attach(
    config, make_html, attached_source_subdir
) -> None:
    result = make_html(
        '(:source file="Attach:subdir 1/subdir 2/source_utf8.py" lang="text":)'
    )

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result


def test_highlight_file_subdir_back_slash_with_attach(
    config, make_html, attached_source_subdir
) -> None:
    result = make_html(
        r'(:source file="Attach:subdir 1\subdir 2\source_utf8.py" lang="text":)'
    )

    assert "__correctSysPath()" in result
    assert "Плагин, добавляющий обработку команды (:source:) в википарсер" in result
