"""Tests for creating the Markdown links."""

from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(scope="module")
def creator_class(plugin_loader: PluginsLoader) -> Any:
    """Class creating the Markdown links (importable after loading the plugin)."""
    from markdown.links.linkcreator import LinkCreator

    return LinkCreator


def test_empty_01(creator_class: Any) -> None:
    """The empty link and the empty comment produce the empty link."""
    creator = creator_class()

    link, reference = creator.create("", "", "")

    assert link == "[]()"
    assert reference is None


def test_empty_02(creator_class: Any) -> None:
    """The white spaces in the link are stripped."""
    creator = creator_class()

    link, reference = creator.create("   ", "", "")

    assert link == "[]()"
    assert reference is None


def test_empty_03(creator_class: Any) -> None:
    """The white spaces in the comment are kept."""
    creator = creator_class()

    link, reference = creator.create("", "   ", "")

    assert link == "[   ]()"
    assert reference is None


def test_link_01(creator_class: Any) -> None:
    """The link and the comment are inserted into the Markdown link."""
    creator = creator_class()

    link, reference = creator.create("http://jenyay.net", "Комментарий", "")

    assert link == "[Комментарий](http://jenyay.net)"
    assert reference is None


def test_title_01(creator_class: Any) -> None:
    """The title is added to the Markdown link."""
    creator = creator_class()

    link, reference = creator.create("http://jenyay.net", "Комментарий", "Заголовок")

    assert link == '[Комментарий](http://jenyay.net "Заголовок")'
    assert reference is None
