"""Tests for the dialog inserting the (:exec:) command of the ExternalTools plugin."""

from collections.abc import Iterator
from typing import Any

import pytest
import wx

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester


@pytest.fixture
def config(plugin_loader_gui: PluginsLoader, application: Application) -> Iterator[Any]:
    """ExternalTools config cleared before and after the test."""
    from externaltools.config import ExternalToolsConfig

    plugin_config = ExternalToolsConfig(application.config)
    plugin_config.clearAll()

    yield plugin_config

    plugin_config.clearAll()


@pytest.fixture
def dialog(config: Any, main_window: MainWindow) -> Iterator[Any]:
    """Dialog for inserting the (:exec:) command, OK is pressed when it is shown."""
    from externaltools.commandexec.execdialog import ExecDialog

    dlg = ExecDialog(main_window)

    Tester.dialogTester.clear()
    Tester.dialogTester.appendOk()

    yield dlg

    dlg.Destroy()
    Tester.dialogTester.clear()


def _make_controller(dialog: Any, application: Application) -> Any:
    """Controller of the (:exec:) dialog under test."""
    from externaltools.commandexec.execdialogcontroller import ExecDialogController

    return ExecDialogController(dialog, application)


def test_default(dialog: Any, application: Application) -> None:
    """The default dialog parameters produce the command without parameters."""
    controller = _make_controller(dialog, application)

    result = controller.showDialog()
    begin, end = controller.getResult()

    assert result == wx.ID_OK
    assert begin == "(:exec:)"
    assert end == "(:execend:)"


def test_title(dialog: Any, application: Application) -> None:
    """The title is added to the command."""
    controller = _make_controller(dialog, application)

    dialog.title = "Заголовок команды"

    result = controller.showDialog()
    begin, end = controller.getResult()

    assert result == wx.ID_OK
    assert begin == '(:exec title="Заголовок команды":)'
    assert end == "(:execend:)"


def test_format(dialog: Any, application: Application) -> None:
    """The button format is added to the command."""
    controller = _make_controller(dialog, application)

    dialog.format = 1

    result = controller.showDialog()
    begin, end = controller.getResult()

    assert result == wx.ID_OK
    assert begin == '(:exec format="button":)'
    assert end == "(:execend:)"


def test_title_format(dialog: Any, application: Application) -> None:
    """The title and the button format are added to the command."""
    controller = _make_controller(dialog, application)

    dialog.title = "Заголовок команды"
    dialog.format = 1

    result = controller.showDialog()
    begin, end = controller.getResult()

    assert result == wx.ID_OK
    assert begin == '(:exec title="Заголовок команды" format="button":)'
    assert end == "(:execend:)"
