"""Tests for showing and hiding the panels of the main window."""

import pytest
import wx.aui

from outwiker.app.actions.showhideattaches import ShowHideAttachesAction
from outwiker.app.actions.showhidetags import ShowHideTagsAction
from outwiker.app.actions.showhidetree import ShowHideTreeAction
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.baseaction import BaseAction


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


@pytest.fixture
def tree_action(application_panels: Application) -> BaseAction:
    """Action showing and hiding the tree panel."""
    return application_panels.actionController.getAction(ShowHideTreeAction.stringId)


@pytest.fixture
def attach_action(application_panels: Application) -> BaseAction:
    """Action showing and hiding the attachments panel."""
    return application_panels.actionController.getAction(
        ShowHideAttachesAction.stringId
    )


@pytest.fixture
def tags_action(application_panels: Application) -> BaseAction:
    """Action showing and hiding the tags panel."""
    return application_panels.actionController.getAction(ShowHideTagsAction.stringId)


def _close_panel(
    application: Application,
    main_window: MainWindow,
    action: BaseAction,
    panel,
) -> None:
    """Closing the panel unchecks the action, checking it shows the panel again."""
    actionInfo = application.actionController.getActionInfo(action.stringId)

    assert actionInfo.menuItem.IsChecked()

    # A little hack generating the event about closing the panel
    event = wx.aui.AuiManagerEvent(wx.aui.wxEVT_AUI_PANE_CLOSE)
    event.SetPane(panel.pane)
    main_window.auiManager.ProcessEvent(event)

    assert not actionInfo.menuItem.IsChecked()
    assert not panel.isShown()

    application.actionController.check(action.stringId, True)

    assert actionInfo.menuItem.IsChecked()
    assert panel.isShown()


def _check_menu_item(application: Application, action: BaseAction) -> None:
    """The menu item of the action is checkable and follows the action state."""
    actionInfo = application.actionController.getActionInfo(action.stringId)

    assert actionInfo.menuItem is not None

    assert actionInfo.menuItem.IsCheckable()
    assert actionInfo.menuItem.IsChecked()

    application.actionController.check(action.stringId, False)
    assert not actionInfo.menuItem.IsChecked()

    application.actionController.check(action.stringId, True)
    assert actionInfo.menuItem.IsChecked()


def test_panes_exists(main_window_panels: MainWindow) -> None:
    """The tree, attachments and tags panels are created."""
    assert main_window_panels.treePanel is not None
    assert main_window_panels.attachPanel is not None
    assert main_window_panels.tagsCloudPanel is not None
    assert main_window_panels._bookmarksPanel is not None


def test_visible_panels(main_window_panels: MainWindow) -> None:
    assert main_window_panels.treePanel.isShown()
    assert main_window_panels.attachPanel.isShown()
    assert main_window_panels.tagsCloudPanel.isShown()
    assert not main_window_panels.bookmarksPanel.isShown()


def test_menu_check(
    application_panels: Application,
    tree_action: BaseAction,
    attach_action: BaseAction,
    tags_action: BaseAction,
) -> None:
    """The menu items of the panels actions are checked at start."""
    _check_menu_item(application_panels, tree_action)
    _check_menu_item(application_panels, attach_action)
    _check_menu_item(application_panels, tags_action)


def test_close(
    application_panels: Application,
    main_window_panels: MainWindow,
    tree_action: BaseAction,
    attach_action: BaseAction,
    tags_action: BaseAction,
) -> None:
    """The panel closed by the user is unchecked and can be shown again."""
    _close_panel(
        application_panels,
        main_window_panels,
        tree_action,
        main_window_panels.treePanel,
    )
    _close_panel(
        application_panels,
        main_window_panels,
        attach_action,
        main_window_panels.attachPanel,
    )
    _close_panel(
        application_panels,
        main_window_panels,
        tags_action,
        main_window_panels.tagsCloudPanel,
    )
