"""Tests for the parameters parsing and the commands of the wiki parser."""

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.pages.wiki.parser.command import Command
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


class ExampleCommand(Command):
    """
    Test command. Handles the commands like
        (:test params... :) content (:testend:)
    and outputs the text:
        Command name: test
        params: params
        content: content
    """

    def __init__(self, parser: Parser):
        """
        Keyword arguments:
        parser -- parser instance
        """
        super().__init__(parser)

    @property
    def name(self) -> str:
        """Name of the command handled by the class."""
        return "test"

    def execute(self, params: str, content: str) -> str:
        """
        Run the command.

        Return the text that will be inserted instead of the command in the
        wiki notation.
        """
        params_result = params if params is not None else ""
        content_result = content if content is not None else ""

        result = f"""Command name: test
params: {params_result.strip()}
content: {content_result.strip()}"""

        return result


class ExceptionCommand(Command):
    """Test command raising the Exception."""

    def __init__(self, parser: Parser):
        """
        Keyword arguments:
        parser -- parser instance
        """
        super().__init__(parser)

    @property
    def name(self) -> str:
        """Name of the command handled by the class."""
        return "exception"

    def execute(self, params: str, content: str) -> str:
        # Raise the generic exception intentionally to test its handling
        raise Exception  # noqa: TRY002


def test_params_parsing_1() -> None:
    params_text = """Параметр1
Параметр2 = 111
Параметр3 = " бла бла бла"
Параметр4
Параметр5="111"
Параметр6=' 222 '
Параметр7 = " проверка 'бла бла бла' проверка"
Параметр8 = ' проверка "bla-bla-bla" тест '
Параметр9 = -1
Параметр10 = -10.5
Параметр11 = 12.5
"""

    params = Command.parseParams(params_text)

    assert len(params) == 11, params
    assert params["Параметр1"] == ""
    assert params["Параметр2"] == "111"
    assert params["Параметр3"] == " бла бла бла"
    assert params["Параметр4"] == ""
    assert params["Параметр5"] == "111"
    assert params["Параметр6"] == " 222 "
    assert params["Параметр7"] == " проверка 'бла бла бла' проверка"
    assert params["Параметр8"] == ' проверка "bla-bla-bla" тест '
    assert params["Параметр9"] == "-1"
    assert params["Параметр10"] == "-10.5"
    assert params["Параметр11"] == "12.5"


def test_params_parsing_2() -> None:
    params_text = ""
    params = Command.parseParams(params_text)

    assert len(params) == 0


def test_params_parsing_3() -> None:
    params_text = """Параметр1.Подпараметр
            Пар_аме_тр2 = 111
            Параметр3.Еще.Подпар_аметр
            Пар.ам.етр4 = " проверка 'бла бла бла' проверка"
            Пар.аме.тр5 = ' проверка "bla-bla-bla" тест ' """

    params = Command.parseParams(params_text)

    assert len(params) == 5
    assert params["Параметр1.Подпараметр"] == ""
    assert params["Пар_аме_тр2"] == "111"
    assert params["Параметр3.Еще.Подпар_аметр"] == ""
    assert params["Пар.ам.етр4"] == " проверка 'бла бла бла' проверка"
    assert params["Пар.аме.тр5"] == ' проверка "bla-bla-bla" тест '


@pytest.mark.parametrize(
    ("params_text", "expected"),
    [
        ("Параметр=-1", "-1"),
        ('Параметр="-1"', "-1"),
        ("Параметр= -1 ", "-1"),
        ("Параметр=Бла-бла-бла", "Бла-бла-бла"),
        ("Параметр= Бла-бла-бла", "Бла-бла-бла"),
        ("Параметр=Бла_бла_бла", "Бла_бла_бла"),
        ("Параметр= Бла_бла_бла", "Бла_бла_бла"),
    ],
)
def test_params_parsing_4(params_text: str, expected: str) -> None:
    params = Command.parseParams(params_text)
    assert params["Параметр"] == expected


def test_command_test_1(wiki_parser: Parser) -> None:
    wiki_parser.addCommand(ExampleCommand(wiki_parser))
    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: Текст внутри
команды"""

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_command_test_2(wiki_parser: Parser) -> None:
    command = ExampleCommand(wiki_parser)
    params = "Параметр1 Параметр2=2 Параметр3=3"
    content = """Текст внутри
команды"""

    assert command.name == "test"

    result = command.execute(params, content)
    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: Текст внутри
команды"""

    assert result_right == result, result


def test_command_test_3(wiki_parser: Parser) -> None:
    wiki_parser.addCommand(ExampleCommand(wiki_parser))
    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_command_test_4(wiki_parser: Parser) -> None:
    wiki_parser.addCommand(ExampleCommand(wiki_parser))
    text = """(:test:)"""

    result_right = """Command name: test
params: 
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_command_test_5(wiki_parser: Parser) -> None:
    wiki_parser.addCommand(ExampleCommand(wiki_parser))
    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_command_test_6(wiki_parser: Parser) -> None:
    wiki_parser.addCommand(ExampleCommand(wiki_parser))
    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)

(: test Параметры :)
Контент
(:testend:)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: Текст внутри
команды

Command name: test
params: Параметры
content: Контент"""

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_command_test_7(application: Application, single_wiki_page: WikiPage) -> None:
    local_parser = ParserFactory().make(single_wiki_page, application)
    local_parser.addCommand(ExampleCommand(local_parser))

    text = """(: test Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)

(: test Параметры :)
Контент
(:testend:)"""

    result_right = """Command name: test
params: Параметр1 Параметр2=2 Параметр3=3
content: Текст внутри
команды

Command name: test
params: Параметры
content: Контент"""

    result = local_parser.toHtml(text)
    assert result_right == result, result


def test_invalid_command_test(wiki_parser: Parser) -> None:
    text = """(: testblabla Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)"""

    result_right = """(: testblabla Параметр1 Параметр2=2 Параметр3=3 :)
Текст внутри
команды
(:testend:)"""

    result = wiki_parser.toHtml(text)
    assert result_right == result, result


def test_exception_command(
    application: Application, single_wiki_page: WikiPage
) -> None:
    local_parser = ParserFactory().make(single_wiki_page, application)
    local_parser.addCommand(ExceptionCommand(local_parser))

    text = """(:exception:)"""

    result = local_parser.toHtml(text)
    # The exception must not be raised but must be printed to the resulting text
    assert "Exception" in result, result


def test_command_remove(wiki_parser: Parser) -> None:
    command = ExampleCommand(wiki_parser)

    wiki_parser.addCommand(command)
    text = """(:test:)"""

    result_right = """Command name: test
params: 
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result

    wiki_parser.removeCommand(command.name)

    result = wiki_parser.toHtml(text)
    assert text == result


def test_command_remove_none(wiki_parser: Parser) -> None:
    command = ExampleCommand(wiki_parser)

    wiki_parser.addCommand(command)
    text = """(:test:)"""

    result_right = """Command name: test
params: 
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result

    wiki_parser.removeCommand(None)

    result = wiki_parser.toHtml(text)
    assert result_right == result


def test_command_remove_invalid(wiki_parser: Parser) -> None:
    command = ExampleCommand(wiki_parser)

    wiki_parser.addCommand(command)
    text = """(:test:)"""

    result_right = """Command name: test
params: 
content: """

    result = wiki_parser.toHtml(text)
    assert result_right == result

    wiki_parser.removeCommand("абырвалг")

    result = wiki_parser.toHtml(text)
    assert result_right == result
