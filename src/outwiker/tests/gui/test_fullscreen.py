"""Tests for the full screen mode of the main window."""

import pytest

from outwiker.app.actions.fullscreen import FullScreenAction
from outwiker.app.actions.showhideattaches import ShowHideAttachesAction
from outwiker.app.actions.showhidetags import ShowHideTagsAction
from outwiker.app.actions.showhidetree import ShowHideTreeAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.system import getOS


@pytest.fixture(scope="module")
def ow_application_panels(ow_application_factory) -> OutWikerApplication:
    """Application with the actions and all the panels created."""
    return ow_application_factory(
        enableActionsGui=True,
        createTreePanel=True,
        createAttachPanel=True,
        createTagsPanel=True,
        createBookmarksPanel=True,
    )


@pytest.fixture
def application_panels(ow_application_panels: OutWikerApplication) -> Application:
    application = ow_application_panels.application
    assert application is not None
    return application


@pytest.fixture
def main_window_panels(ow_application_panels: OutWikerApplication) -> MainWindow:
    window = ow_application_panels.getMainWindow()
    assert window is not None
    return window


def test_full_screen_start(
    application_panels: Application, main_window_panels: MainWindow
) -> None:
    """The full screen mode is off and all the panels are shown at start."""
    fullScreenActionInfo = application_panels.actionController.getActionInfo(
        FullScreenAction.stringId
    )

    if getOS().name == "windows":
        assert not main_window_panels.IsFullScreen()

    assert not fullScreenActionInfo.menuItem.IsChecked()
    assert main_window_panels.treePanel.isShown()
    assert main_window_panels.attachPanel.isShown()
    assert main_window_panels.tagsCloudPanel.isShown()


def test_full_screen(
    application_panels: Application, main_window_panels: MainWindow
) -> None:
    """Switching the full screen mode hides and shows the panels."""
    showHideTreeActionInfo = application_panels.actionController.getActionInfo(
        ShowHideTreeAction.stringId
    )
    showHideAttachesActionInfo = application_panels.actionController.getActionInfo(
        ShowHideAttachesAction.stringId
    )
    showHideTagsActionInfo = application_panels.actionController.getActionInfo(
        ShowHideTagsAction.stringId
    )

    application_panels.actionController.check(FullScreenAction.stringId, True)

    if getOS().name == "windows":
        assert main_window_panels.IsFullScreen()

    assert not main_window_panels.treePanel.isShown()
    assert not main_window_panels.attachPanel.isShown()
    assert not main_window_panels.tagsCloudPanel.isShown()

    assert not showHideTreeActionInfo.menuItem.IsChecked()
    assert not showHideAttachesActionInfo.menuItem.IsChecked()
    assert not showHideTagsActionInfo.menuItem.IsChecked()

    application_panels.actionController.check(FullScreenAction.stringId, False)

    if getOS().name == "windows":
        assert not main_window_panels.IsFullScreen()

    assert main_window_panels.treePanel.isShown()
    assert main_window_panels.attachPanel.isShown()
    assert main_window_panels.tagsCloudPanel.isShown()

    assert showHideTreeActionInfo.menuItem.IsChecked()
    assert showHideAttachesActionInfo.menuItem.IsChecked()
    assert showHideTagsActionInfo.menuItem.IsChecked()
