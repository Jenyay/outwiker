"""Tests for the (:date:) and (:editingdate:) wiki commands."""

from collections.abc import Iterator
from datetime import datetime

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.pages.wiki.parser.commands.dates import (
    CommandDateCreation,
    CommandDateEdition,
)
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def page(single_wiki_page: WikiPage) -> WikiPage:
    """Wiki page with the fixed creation and modification dates."""
    single_wiki_page.creationdatetime = datetime(2014, 8, 20, 11, 59, 1)
    single_wiki_page.datetime = datetime(2015, 9, 21, 12, 10, 20)

    return single_wiki_page


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Parser:
    """Wiki parser of the page with the known dates."""
    return ParserFactory().make(page, application)


@pytest.fixture
def config(application: Application) -> Iterator[GeneralGuiConfig]:
    """GUI configuration with the date format restored after the test."""
    config = GeneralGuiConfig(application.config)
    source_format = config.dateTimeFormat.value

    yield config

    config.dateTimeFormat.value = source_format


@pytest.mark.parametrize(
    "config_format, params, expected",
    [
        pytest.param(
            "%d.%m.%Y",
            "",
            "20.08.2014",
        ),
        pytest.param(
            "%d.%m",
            "",
            "20.08",
        ),
        pytest.param(
            "%c",
            'format="%d.%m.%Y"',
            "20.08.2014",
        ),
        pytest.param(
            "%c",
            'format = ""',
            "",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг"',
            "20.08 Абырвалг",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг 😁"',
            "20.08 Абырвалг 😁",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг \\u1234"',
            "20.08 Абырвалг \\u1234",
        ),
    ],
)
def test_date_creation(
    config: GeneralGuiConfig,
    parser: Parser,
    config_format: str,
    params: str,
    expected: str,
) -> None:
    config.dateTimeFormat.value = config_format

    command = CommandDateCreation(parser)

    result = command.execute(params, "")

    assert expected == result


@pytest.mark.parametrize(
    "config_format, params, expected",
    [
        pytest.param(
            "%d.%m.%Y",
            "",
            "21.09.2015",
        ),
        pytest.param(
            "%d.%m",
            "",
            "21.09",
        ),
        pytest.param(
            "%c",
            'format="%d.%m.%Y"',
            "21.09.2015",
        ),
        pytest.param(
            "%c",
            'format = ""',
            "",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг"',
            "21.09 Абырвалг",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг 😁"',
            "21.09 Абырвалг 😁",
        ),
        pytest.param(
            "%c",
            'format="%d.%m Абырвалг \\u1234"',
            "21.09 Абырвалг \\u1234",
        ),
    ],
)
def test_date_edition(
    config: GeneralGuiConfig,
    parser: Parser,
    config_format: str,
    params: str,
    expected: str,
) -> None:
    config.dateTimeFormat.value = config_format

    command = CommandDateEdition(parser)

    result = command.execute(params, "")

    assert expected == result
