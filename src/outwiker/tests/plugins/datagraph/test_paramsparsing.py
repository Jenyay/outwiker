"""Tests for parsing of the (:plot:) command parameters of the DataGraph plugin."""

from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def plot_command(plugin_loader: PluginsLoader) -> Any:
    """PlotCommand of the plugin (importable only after loading the plugin)."""
    from datagraph.commands import PlotCommand

    return PlotCommand


def test_params_parsing_01(plot_command: Any) -> None:
    params_text = """Параметр1
        Параметр2 = 111
        Параметр3 = " бла бла бла"
        Параметр4
        Параметр5="111"
        Параметр6=' 222 '
        Параметр7 = " проверка 'бла бла бла' проверка"
        Параметр8 = ' проверка "bla-bla-bla" тест ' """

    params = plot_command.parseGraphParams(params_text)

    assert len(params) == 8
    assert params["Параметр1"] == ""
    assert params["Параметр2"] == "111"
    assert params["Параметр3"] == " бла бла бла"
    assert params["Параметр4"] == ""
    assert params["Параметр5"] == "111"
    assert params["Параметр6"] == " 222 "
    assert params["Параметр7"] == " проверка 'бла бла бла' проверка"
    assert params["Параметр8"] == ' проверка "bla-bla-bla" тест '


def test_params_parsing_02(plot_command: Any) -> None:
    params_text = ""
    params = plot_command.parseGraphParams(params_text)

    assert len(params) == 0


def test_params_parsing_03(plot_command: Any) -> None:
    params_text = """Параметр=-1"""
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "-1"


def test_params_parsing_04(plot_command: Any) -> None:
    params_text = 'Параметр="-1"'
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "-1"


def test_params_parsing_05(plot_command: Any) -> None:
    params_text = "Параметр= -1 "
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "-1"


def test_params_parsing_06(plot_command: Any) -> None:
    params_text = "Параметр=Бла-бла-бла"
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "Бла-бла-бла"


def test_params_parsing_07(plot_command: Any) -> None:
    params_text = "Параметр= Бла-бла-бла"
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "Бла-бла-бла"


def test_params_parsing_08(plot_command: Any) -> None:
    params_text = "Параметр=Бла_бла_бла"
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "Бла_бла_бла"


def test_params_parsing_09(plot_command: Any) -> None:
    params_text = "Параметр= Бла_бла_бла"
    params = plot_command.parseGraphParams(params_text)
    assert params["Параметр"] == "Бла_бла_бла"


def test_params_parsing_10(plot_command: Any) -> None:
    params_text = """Параметр1.Подпараметр
        Пар_аме_тр2 = 111
        Параметр3.Еще.Подпар_аметр
        Пар.ам.етр4 = " проверка 'бла бла бла' проверка"
        Пар.аме.тр5 = ' проверка "bla-bla-bla" тест ' """

    params = plot_command.parseGraphParams(params_text)

    assert len(params) == 5
    assert params["Параметр1.Подпараметр"] == ""
    assert params["Пар_аме_тр2"] == "111"
    assert params["Параметр3.Еще.Подпар_аметр"] == ""
    assert params["Пар.ам.етр4"] == " проверка 'бла бла бла' проверка"
    assert params["Пар.аме.тр5"] == ' проверка "bla-bla-bla" тест '
