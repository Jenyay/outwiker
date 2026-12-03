"""Tests for the CommandController of the ExternalTools plugin."""

from collections.abc import Iterator

import pytest

from outwiker.core.application import Application
from outwiker.core.events import LinkClickParams
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester


@pytest.fixture
def controller(plugin_loader: PluginsLoader, application: Application) -> Iterator:
    """CommandController of the plugin, bound to the current application."""
    from externaltools.commandexec.commandcontroller import CommandController
    from externaltools.config import ExternalToolsConfig

    controller = CommandController(application)
    controller.initialize()
    ExternalToolsConfig(application.config).clearAll()
    Tester.dialogTester.clear()

    yield controller

    ExternalToolsConfig(application.config).clearAll()
    controller.destroy()
    Tester.dialogTester.clear()


def test_status_01(controller) -> None:
    """The status title shows the command only."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [ExecInfo("gvim", [])]
    title = controller.getStatusTitle(commands)

    assert title == ">>> gvim"


def test_status_02(controller) -> None:
    """The status title ends with '...' for several commands."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [
        ExecInfo("gvim", []),
        ExecInfo("krusader", []),
    ]

    title = controller.getStatusTitle(commands)

    assert title == ">>> gvim ..."


def test_status_03(controller) -> None:
    """The status title shows the command params."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [ExecInfo("gvim", ["abyrvalg"])]
    title = controller.getStatusTitle(commands)

    assert title == ">>> gvim abyrvalg"


def test_status_04(controller) -> None:
    """The status title shows all the command params."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [ExecInfo("gvim", ["abyrvalg", "glavryba"])]
    title = controller.getStatusTitle(commands)

    assert title == ">>> gvim abyrvalg glavryba"


def test_status_05(controller) -> None:
    """The status title quotes a param containing a space."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [ExecInfo("gvim", ["abyrvalg glavryba"])]
    title = controller.getStatusTitle(commands)

    assert title == '>>> gvim "abyrvalg glavryba"'


def test_status_06(controller) -> None:
    """The status title quotes the param and ends with '...' for several commands."""
    from externaltools.commandexec.execinfo import ExecInfo

    commands = [
        ExecInfo("gvim", ["abyrvalg glavryba"]),
        ExecInfo("gvim", ["abyrvalg glavryba"]),
    ]
    title = controller.getStatusTitle(commands)

    assert title == '>>> gvim "abyrvalg glavryba" ...'


def test_commands_list_01(controller) -> None:
    """No commands are returned for an empty url."""
    commands = controller.getCommandsList({})

    assert len(commands) == 0


def test_commands_list_02(controller) -> None:
    """The command without params is returned."""
    commands = controller.getCommandsList({"com1": ["gvim"]})

    assert len(commands) == 1
    assert commands[0].command == "gvim"
    assert commands[0].params == []


def test_commands_list_03(controller) -> None:
    """The command with params is returned."""
    commands = controller.getCommandsList({"com1": ["gvim", "abyrvalg"]})

    assert len(commands) == 1
    assert commands[0].command == "gvim"
    assert commands[0].params == ["abyrvalg"]


def test_commands_list_04(controller) -> None:
    """Only the com1 command is returned when the next command is missing."""
    urlparams = {
        "com1": ["gvim", "abyrvalg"],
        "com3": ["gvim", "abyrvalg"],
    }
    commands = controller.getCommandsList(urlparams)

    assert len(commands) == 1
    assert commands[0].command == "gvim"
    assert commands[0].params == ["abyrvalg"]


def test_commands_list_05(controller) -> None:
    """Several commands are returned."""
    urlparams = {
        "com1": ["gvim", "abyrvalg"],
        "com2": ["krusader", "glavryba"],
    }
    commands = controller.getCommandsList(urlparams)

    assert len(commands) == 2
    assert commands[0].command == "gvim"
    assert commands[0].params == ["abyrvalg"]

    assert commands[1].command == "krusader"
    assert commands[1].params == ["glavryba"]


def test_on_link_click_01(controller) -> None:
    """The link with a command is processed after the warning dialog."""
    params = LinkClickParams("exec://exec/?com1=sometools")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 0
    assert params.process


def test_on_link_click_02(controller) -> None:
    """The link with another protocol is not processed."""
    params = LinkClickParams("other://exec/?com1=sometools")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 1
    assert not params.process


def test_on_link_click_03(controller) -> None:
    """The link with another command is not processed."""
    params = LinkClickParams("exec://other/?com1=sometools")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 1
    assert not params.process


def test_on_link_click_04(controller) -> None:
    """The link without params is not processed."""
    params = LinkClickParams("exec://exec/")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 1
    assert not params.process


def test_on_link_click_05(controller) -> None:
    """The link with the title param is processed after the warning dialog."""
    params = LinkClickParams("exec://exec/?title=qqq")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 0
    assert params.process


def test_warning_01(controller, application: Application) -> None:
    """The warning is shown before running the commands."""
    from externaltools.config import ExternalToolsConfig

    config = ExternalToolsConfig(application.config)
    config.execWarning = True

    params = LinkClickParams("exec://exec/?com1=sometools")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 0
    assert params.process


def test_warning_02(controller, application: Application) -> None:
    """The warning is not shown when disabled in the settings."""
    from externaltools.config import ExternalToolsConfig

    config = ExternalToolsConfig(application.config)
    config.execWarning = False

    params = LinkClickParams("exec://exec/?com1=sometools")

    Tester.dialogTester.appendOk()
    assert Tester.dialogTester.count == 1

    controller.onLinkClick(None, params)

    assert Tester.dialogTester.count == 1
    assert params.process
