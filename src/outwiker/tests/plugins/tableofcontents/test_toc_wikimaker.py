"""Tests for the table of contents wiki maker of the TableOfContents plugin."""

from typing import Any

import pytest

from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikiconfig import WikiConfig


@pytest.fixture
def maker(plugin_loader: PluginsLoader, application: Application) -> Any:
    """Maker of the table of contents from the headings of the wiki text."""
    from tableofcontents.tocwikimaker import TocWikiMaker

    return TocWikiMaker(application.config)


@pytest.fixture
def wiki_config(plugin_loader: PluginsLoader, application: Application) -> Any:
    """Wiki config with the default link style restored after the test."""
    config = WikiConfig(application.config)

    yield config

    config.linkStyleOptions.value = WikiConfig.LINK_STYLE_DEFAULT


def test_empty(maker: Any) -> None:
    text = ""

    result = maker.make(text)

    result_valid = ""

    assert result == result_valid


def test_01(maker: Any) -> None:
    text = """  !! Абырвалг"""

    result = maker.make(text)

    result_valid = ""

    assert result == result_valid


def test_02(maker: Any) -> None:
    text = """!! Абырвалг"""

    result = maker.make(text)

    result_valid = """* Абырвалг"""

    assert result == result_valid


def test_03(maker: Any) -> None:
    text = """!!    Абырвалг    """

    result = maker.make(text)

    result_valid = """* Абырвалг"""

    assert result == result_valid


def test_04(maker: Any) -> None:
    text = """!! Абырвалг\\
 123"""

    result = maker.make(text)

    result_valid = """* Абырвалг 123"""

    assert result == result_valid


def test_05(maker: Any) -> None:
    text = """!! Абырвалг 123
!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* Абырвалг 123
** Абырвалг 234"""

    assert result == result_valid


def test_06(maker: Any) -> None:
    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!! Абырвалг 123

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* Абырвалг 123
** Абырвалг 234"""

    assert result == result_valid


def test_07(maker: Any, wiki_config: WikiConfig) -> None:
    wiki_config.linkStyleOptions.value = 0

    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!! [[#якорь1]]  Абырвалг 123

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* [[Абырвалг 123 -> #якорь1]]
** [[Абырвалг 234 -> #якорь2]]"""

    assert result == result_valid


def test_08(maker: Any, wiki_config: WikiConfig) -> None:
    wiki_config.linkStyleOptions.value = 1

    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!! [[#якорь1]]  Абырвалг 123

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* [[#якорь1 | Абырвалг 123]]
** [[#якорь2 | Абырвалг 234]]"""

    assert result == result_valid


def test_09(maker: Any, wiki_config: WikiConfig) -> None:
    wiki_config.linkStyleOptions.value = 0

    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!! Абырвалг 123 [[#якорь1]]

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* [[Абырвалг 123 -> #якорь1]]
** [[Абырвалг 234 -> #якорь2]]"""

    assert result == result_valid


def test_10(maker: Any, wiki_config: WikiConfig) -> None:
    wiki_config.linkStyleOptions.value = 1

    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!! Абырвалг 123 [[#якорь1]]

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* [[#якорь1 | Абырвалг 123]]
** [[#якорь2 | Абырвалг 234]]"""

    assert result == result_valid


def test_11(maker: Any, wiki_config: WikiConfig) -> None:
    wiki_config.linkStyleOptions.value = 1

    text = """ывп ыфвп ваы

[=
ывп ывап ыва
=]

!!!! Абырвалг 123 [[#якорь1]]

[=
!! Это не заголовок
=]

ывапыва ывп выап
выапывп ываап ывап

[[#якорь2]]
!!!!! Абырвалг 234"""

    result = maker.make(text)

    result_valid = """* [[#якорь1 | Абырвалг 123]]
** [[#якорь2 | Абырвалг 234]]"""

    assert result == result_valid
