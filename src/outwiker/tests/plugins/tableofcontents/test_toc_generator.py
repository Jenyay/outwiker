"""Tests for the table of contents generator of the TableOfContents plugin."""

from collections.abc import Iterator
from typing import Any

import pytest

from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikiconfig import WikiConfig


@pytest.fixture
def generator(plugin_loader: PluginsLoader, application: Application) -> Any:
    """Generator of the table of contents in the wiki notation."""
    from tableofcontents.tocwikigenerator import TOCWikiGenerator

    return TOCWikiGenerator(application.config)


@pytest.fixture
def section_class(plugin_loader: PluginsLoader) -> Any:
    """Section of the table of contents."""
    from tableofcontents.contentsparser import Section

    return Section


@pytest.fixture
def wiki_config(
    plugin_loader: PluginsLoader, application: Application
) -> Iterator[WikiConfig]:
    """Wiki config with the default link style restored after the test."""
    config = WikiConfig(application.config)

    yield config

    config.linkStyleOptions.value = WikiConfig.LINK_STYLE_DEFAULT


def test_empty(generator: Any) -> None:
    items = []

    result = generator.make(items)

    result_valid = ""

    assert result == result_valid


def test_toc_01(generator: Any, section_class: Any) -> None:
    items = [section_class("Абырвалг 123", 1, "")]

    result = generator.make(items)

    result_valid = """* Абырвалг 123"""

    assert result == result_valid


def test_toc_02(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 123", 1, ""),
        section_class("Абырвалг 12345", 1, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 123
* Абырвалг 12345"""

    assert result == result_valid


def test_toc_03(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 123", 1, ""),
        section_class("Абырвалг 12345", 2, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 123
** Абырвалг 12345"""

    assert result == result_valid


def test_toc_04(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 123", 1, ""),
        section_class("Абырвалг 12345", 5, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 123
***** Абырвалг 12345"""

    assert result == result_valid


def test_toc_05(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 1", 1, ""),
        section_class("Абырвалг 2", 2, ""),
        section_class("Абырвалг 3", 3, ""),
        section_class("Абырвалг 1", 1, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 1
** Абырвалг 2
*** Абырвалг 3
* Абырвалг 1"""

    assert result == result_valid


def test_toc_06(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 123", 2, ""),
        section_class("Абырвалг 12345", 3, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 123
** Абырвалг 12345"""

    assert result == result_valid


def test_toc_07(generator: Any, section_class: Any) -> None:
    items = [
        section_class("Абырвалг 123", 5, ""),
        section_class("Абырвалг 12345", 5, ""),
    ]

    result = generator.make(items)

    result_valid = """* Абырвалг 123
* Абырвалг 12345"""

    assert result == result_valid


def test_anchors_01(
    generator: Any, section_class: Any, wiki_config: WikiConfig
) -> None:
    wiki_config.linkStyleOptions.value = 0

    items = [
        section_class("Абырвалг 1", 1, "якорь1"),
        section_class("Абырвалг 2", 2, "якорь2"),
    ]

    result = generator.make(items)

    result_valid = """* [[Абырвалг 1 -> #якорь1]]
** [[Абырвалг 2 -> #якорь2]]"""

    assert result == result_valid


def test_anchors_02(
    generator: Any, section_class: Any, wiki_config: WikiConfig
) -> None:
    wiki_config.linkStyleOptions.value = 1

    items = [
        section_class("Абырвалг 1", 1, "якорь1"),
        section_class("Абырвалг 2", 2, "якорь2"),
    ]

    result = generator.make(items)

    result_valid = """* [[#якорь1 | Абырвалг 1]]
** [[#якорь2 | Абырвалг 2]]"""

    assert result == result_valid


def test_anchors_03(
    generator: Any, section_class: Any, wiki_config: WikiConfig
) -> None:
    wiki_config.linkStyleOptions.value = 2

    items = [
        section_class("Абырвалг 1", 1, "якорь1"),
        section_class("Абырвалг 2", 2, "якорь2"),
    ]

    result = generator.make(items)

    result_valid = """* [[Абырвалг 1 -> #якорь1]]
** [[Абырвалг 2 -> #якорь2]]"""

    assert result == result_valid
