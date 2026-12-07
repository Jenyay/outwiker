"""Tests for the plugin adding the (:test:) command to the wiki parser."""

from collections.abc import Callable
from typing import Any

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def parser(
    application: Application,
    wikiroot: WikiDocument,
    plugins_loader: Callable[..., PluginsLoader],
) -> Any:
    """Parser with the (:test:) command of the plugin under test."""
    plugins_loader("testdata/plugins/testwikicommand")

    WikiPageFactory().create(wikiroot, "Page 1", [])
    return ParserFactory().make(wikiroot["Page 1"], application)


def test_command_test(parser: Any) -> None:
    """The (:test:) command passes its parameters and the content."""
    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: Текст внутри
команды"""

    result = parser.toHtml(text)
    assert result_right == result, result
