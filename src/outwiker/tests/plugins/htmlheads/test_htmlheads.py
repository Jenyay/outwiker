"""Tests for the HtmlHeads plugin."""

from collections.abc import Callable

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def load_plugin(plugin_loader: PluginsLoader) -> PluginsLoader:
    """Plugin under test loaded into the application before the tests."""
    return plugin_loader


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    assert len(plugin_loader) == 1


def test_title_01(make_html: Callable[[str], str]) -> None:
    result = make_html("(:title Бла-бла-бла:)")

    assert "<title>Бла-бла-бла</title>" in result


def test_title_02(make_html: Callable[[str], str]) -> None:
    result = make_html("(:title    Бла-бла-бла бла-бла   :)")

    assert "<title>Бла-бла-бла бла-бла</title>" in result


def test_description_01(make_html: Callable[[str], str]) -> None:
    result = make_html("(:description Бла-бла-бла абырвалг:)")

    assert '<meta name="description" content="Бла-бла-бла абырвалг"/>' in result


def test_description_02(make_html: Callable[[str], str]) -> None:
    result = make_html("(:description    Бла-бла-бла абырвалг   :)")

    assert '<meta name="description" content="Бла-бла-бла абырвалг"/>' in result


def test_description_03(make_html: Callable[[str], str]) -> None:
    result = make_html("(:description:)")

    assert '<meta name="description" content=""/>' in result


def test_keywords_01(make_html: Callable[[str], str]) -> None:
    result = make_html("(:keywords Бла-бла-бла, абырвалг:)")

    assert '<meta name="keywords" content="Бла-бла-бла, абырвалг"/>' in result


def test_keywords_02(make_html: Callable[[str], str]) -> None:
    result = make_html("(:keywords     Бла-бла-бла, абырвалг    :)")

    assert '<meta name="keywords" content="Бла-бла-бла, абырвалг"/>' in result


def test_keywords_03(make_html: Callable[[str], str]) -> None:
    result = make_html("(:keywords:)")

    assert '<meta name="keywords" content=""/>' in result


def test_html_head_01(make_html: Callable[[str], str]) -> None:
    text = """(:htmlhead:)<meta name="keywords" content="Бла-бла-бла, абырвалг"/>(:htmlheadend:)"""

    result = make_html(text)

    assert '<meta name="keywords" content="Бла-бла-бла, абырвалг"/>' in result
    assert "(:htmlhead:)" not in result


def test_html_head_02(make_html: Callable[[str], str]) -> None:
    text = """(:htmlhead:)
        <meta name="keywords" content="Бла-бла-бла, абырвалг"/>
        <meta name="description" content="Бла-бла-бла абырвалг"/>
(:htmlheadend:)"""

    result = make_html(text)

    assert '<meta name="keywords" content="Бла-бла-бла, абырвалг"/>' in result
    assert '<meta name="description" content="Бла-бла-бла абырвалг"/>' in result
    assert "(:htmlhead:)" not in result


def test_html_head_03(make_html: Callable[[str], str]) -> None:
    result = make_html("""(:htmlhead:)(:htmlheadend:)""")

    assert "(:htmlhead:)" not in result


def test_style_01(make_html: Callable[[str], str]) -> None:
    result = make_html("(:style:)body {color: blue};(:styleend:)")

    assert "<style>body {color: blue};</style>" in result
    assert "(:style:)" not in result


def test_style_02(make_html: Callable[[str], str]) -> None:
    result = make_html("(:style:)   body {color: blue};   (:styleend:)")

    assert "<style>body {color: blue};</style>" in result
    assert "(:style:)" not in result
