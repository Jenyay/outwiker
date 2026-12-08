"""Tests for parsing the command line parameters."""

import pytest

from outwiker.core.commandline import CommandLine, CommandLineException


def test_empty() -> None:
    cl = CommandLine()
    cl.parseParams([])
    assert cl.wikipath is None
    assert not cl.help
    assert not cl.readonly
    assert not cl.version


def test_single() -> None:
    path = "/tmp/wikipath"

    cl = CommandLine()
    cl.parseParams([path])
    assert cl.wikipath == path


def test_over() -> None:
    path = "/tmp/wikipath"
    cl = CommandLine()

    with pytest.raises(CommandLineException):
        cl.parseParams([path, "-abyrvalg"])


def test_help_01() -> None:
    cl = CommandLine()
    cl.parseParams(["-h"])
    assert cl.help


def test_help_02() -> None:
    cl = CommandLine()
    cl.parseParams(["--help"])
    assert cl.help


def test_read_only_01() -> None:
    cl = CommandLine()
    cl.parseParams(["--readonly"])

    assert cl.readonly


def test_read_only_02() -> None:
    cl = CommandLine()
    cl.parseParams(["-r"])

    assert cl.readonly


def test_version_01() -> None:
    cl = CommandLine()
    cl.parseParams(["--version"])

    assert cl.version


def test_version_02() -> None:
    cl = CommandLine()
    cl.parseParams(["-v"])

    assert cl.version


def test_page_id_01() -> None:
    cl = CommandLine()
    cl.parseParams(["--page=Page 1"])

    assert cl.page_id == "Page 1"


def test_page_id_02() -> None:
    cl = CommandLine()
    cl.parseParams(["-p", "Page 1"])

    assert cl.page_id == "Page 1"


def test_page_id_03() -> None:
    cl = CommandLine()
    cl.parseParams([])

    assert cl.page_id is None
