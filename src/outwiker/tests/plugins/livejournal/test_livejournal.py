"""Tests for the Livejournal plugin."""

from collections.abc import Iterator
from typing import Any

import pytest
import wx

from outwiker.api.core.tree import WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture(scope="module")
def user_controller_class(plugin_loader_gui: PluginsLoader) -> Any:
    """Controller of the dialog inserting the (:ljuser:) command."""
    from livejournal.dialogcontroller import UserDialogController

    return UserDialogController


@pytest.fixture(scope="module")
def community_controller_class(plugin_loader_gui: PluginsLoader) -> Any:
    """Controller of the dialog inserting the (:ljcomm:) command."""
    from livejournal.dialogcontroller import CommunityDialogController

    return CommunityDialogController


@pytest.fixture
def lj_config(
    plugin_loader_gui: PluginsLoader, application: Application
) -> Iterator[Any]:
    """Livejournal config cleared before and after the test."""
    from livejournal.ljconfig import LJConfig

    config = LJConfig(application.config)

    def _clear() -> None:
        config.users.value = []
        config.communities.value = []

    _clear()
    Tester.dialogTester.clear()

    yield config

    _clear()
    Tester.dialogTester.clear()


@pytest.fixture
def dialog(plugin_loader_gui: PluginsLoader, main_window: MainWindow) -> Iterator[Any]:
    """Dialog for inserting the user or the community name."""
    from livejournal.comboboxdialog import ComboBoxDialog

    dlg = ComboBoxDialog(main_window, "", "", wx.CB_DROPDOWN | wx.CB_SORT)

    yield dlg

    dlg.Destroy()


@pytest.fixture
def parser(
    plugin_loader_gui: PluginsLoader,
    application: Application,
    single_wiki_page: WikiPage,
) -> Any:
    """Wiki parser with the commands of the plugin under test."""
    return ParserFactory().make(single_wiki_page, application)


def _insert_name(
    controller_class: Any, dialog: Any, application: Application, initial: str
) -> Any:
    """Press OK in the dialog and return its controller."""
    Tester.dialogTester.appendOk()

    controller = controller_class(dialog, application, initial)
    controller.showDialog()

    return controller


def test_plugin_load(plugin_loader_gui: PluginsLoader) -> None:
    """The only plugin from the directory is loaded."""
    assert len(plugin_loader_gui) == 1


def test_user(parser: Any) -> None:
    """The (:ljuser:) command produces the badge of the LiveJournal user."""
    text = "бла-бла-бла (:ljuser  a_str:)"

    result = parser.toHtml(text)

    assert "бла-бла-бла" in result
    assert (
        "<span class='ljuser ljuser-name_a_str' lj:user='a_str' "
        "style='white-space:nowrap'>"
        "<a href='https://a-str.livejournal.com/profile'>"
        "<img src='https://l-stat.livejournal.net/img/userinfo_v8.svg' "
        "alt='[info]' width='16' height='16' "
        "style='vertical-align: bottom; border: 0; padding-right: 1px;'/></a>"
        "<a href='https://a-str.livejournal.com/' "
        "style='text-decoration-line:none;'>"
        "<b style='color: #00a3d9;'>a_str</b></a></span>"
    ) in result


def test_community(parser: Any) -> None:
    """The (:ljcomm:) command produces the badge of the LiveJournal community."""
    text = "бла-бла-бла  (:ljcomm american_gangst:)"

    result = parser.toHtml(text)

    assert "бла-бла-бла" in result
    assert (
        "<span class='ljuser ljuser-name_american_gangst' "
        "lj:user='american_gangst' style='white-space:nowrap'>"
        "<a href='https://american-gangst.livejournal.com/profile'>"
        "<img src='https://l-stat.livejournal.net/img/community.gif' "
        "alt='[info]' width='16' height='16' "
        "style='vertical-align: bottom; border: 0; padding-right: 1px;'/></a>"
        "<a href='https://american-gangst.livejournal.com/' "
        "style='text-decoration-line:none;'>"
        "<b style='color: #00a3d9;'>american_gangst</b></a></span>"
    ) in result


def test_user_dialog_01(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """OK without the name produces the command with the empty name."""
    controller = _insert_name(user_controller_class, dialog, application, "")

    assert controller.result == "(:ljuser :)"


def test_user_dialog_02(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The new user name is added to the command and to the config."""
    controller = _insert_name(user_controller_class, dialog, application, "jenyay")

    assert controller.result == "(:ljuser jenyay:)"
    assert lj_config.users.value == ["jenyay"]


def test_user_dialog_03(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The user name is not duplicated in the config."""
    _insert_name(user_controller_class, dialog, application, "jenyay")
    _insert_name(user_controller_class, dialog, application, "jenyay")

    assert lj_config.users.value == ["jenyay"]


def test_user_dialog_04(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The different user names are stored in the config."""
    _insert_name(user_controller_class, dialog, application, "jenyay")
    _insert_name(user_controller_class, dialog, application, "jenyay_test")

    assert lj_config.users.value == ["jenyay", "jenyay_test"]
    assert lj_config.communities.value == [""]


def test_user_dialog_05(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The already stored user name is not added to the config again."""
    _insert_name(user_controller_class, dialog, application, "jenyay")
    _insert_name(user_controller_class, dialog, application, "jenyay_test")
    _insert_name(user_controller_class, dialog, application, "jenyay")

    assert lj_config.users.value == ["jenyay", "jenyay_test"]
    assert lj_config.communities.value == [""]


def test_user_dialog_06(
    lj_config: Any,
    dialog: Any,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The stored user names are offered in the dialog combobox."""
    lj_config.users.value = ["jenyay", "jenyay_test"]

    controller = _insert_name(user_controller_class, dialog, application, "")

    assert controller.result == "(:ljuser :)"
    assert dialog.GetStrings() == ["jenyay", "jenyay_test"]


def test_user_dialog_07(
    lj_config: Any,
    dialog: Any,
    main_window: MainWindow,
    user_controller_class: Any,
    application: Application,
) -> None:
    """The user names inserted in one dialog are offered in a new dialog."""
    from livejournal.comboboxdialog import ComboBoxDialog

    _insert_name(user_controller_class, dialog, application, "jenyay")
    _insert_name(user_controller_class, dialog, application, "jenyay_test")

    with ComboBoxDialog(main_window, "", "", wx.CB_DROPDOWN | wx.CB_SORT) as new_dialog:
        _insert_name(user_controller_class, new_dialog, application, "jenyay")

        assert new_dialog.GetStrings() == ["jenyay", "jenyay_test"]


def test_community_dialog_01(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """OK without the name produces the command with the empty name."""
    controller = _insert_name(community_controller_class, dialog, application, "")

    assert controller.result == "(:ljcomm :)"


def test_community_dialog_02(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The new community name is added to the command and to the config."""
    controller = _insert_name(community_controller_class, dialog, application, "jenyay")

    assert controller.result == "(:ljcomm jenyay:)"
    assert lj_config.communities.value == ["jenyay"]
    assert lj_config.users.value == [""]


def test_community_dialog_03(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The community name is not duplicated in the config."""
    _insert_name(community_controller_class, dialog, application, "jenyay")
    _insert_name(community_controller_class, dialog, application, "jenyay")

    assert lj_config.communities.value == ["jenyay"]
    assert lj_config.users.value == [""]


def test_community_dialog_04(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The different community names are stored in the config."""
    _insert_name(community_controller_class, dialog, application, "jenyay")
    _insert_name(community_controller_class, dialog, application, "jenyay_test")

    assert lj_config.communities.value == ["jenyay", "jenyay_test"]
    assert lj_config.users.value == [""]


def test_community_dialog_05(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The already stored community name is not added to the config again."""
    _insert_name(community_controller_class, dialog, application, "jenyay")
    _insert_name(community_controller_class, dialog, application, "jenyay_test")
    _insert_name(community_controller_class, dialog, application, "jenyay")

    assert lj_config.communities.value == ["jenyay", "jenyay_test"]
    assert lj_config.users.value == [""]


def test_community_dialog_06(
    lj_config: Any,
    dialog: Any,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The stored community names are offered in the dialog combobox."""
    lj_config.communities.value = ["jenyay", "jenyay_test"]

    controller = _insert_name(community_controller_class, dialog, application, "")

    assert controller.result == "(:ljcomm :)"
    assert dialog.GetStrings() == ["jenyay", "jenyay_test"]


def test_community_dialog_07(
    lj_config: Any,
    dialog: Any,
    main_window: MainWindow,
    community_controller_class: Any,
    application: Application,
) -> None:
    """The community names inserted in one dialog are offered in a new dialog."""
    from livejournal.comboboxdialog import ComboBoxDialog

    _insert_name(community_controller_class, dialog, application, "jenyay")
    _insert_name(community_controller_class, dialog, application, "jenyay_test")

    with ComboBoxDialog(main_window, "", "", wx.CB_DROPDOWN | wx.CB_SORT) as new_dialog:
        _insert_name(community_controller_class, new_dialog, application, "jenyay")

        assert new_dialog.GetStrings() == ["jenyay", "jenyay_test"]
