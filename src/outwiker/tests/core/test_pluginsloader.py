"""Tests for the PluginsLoader class."""

import os
import shutil
from collections.abc import Iterator
from time import sleep

import pytest

from outwiker.core.appinfo import AppInfo
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.guiconfig import PluginsConfig


@pytest.fixture
def config(application: Application) -> Iterator[PluginsConfig]:
    """Plugins configuration without the disabled plugins before and after the test."""
    plugins_config = PluginsConfig(application.config)
    plugins_config.disabledPlugins.value = []

    yield plugins_config

    plugins_config.disabledPlugins.value = []


def test_loaded_plugins(application: Application, config: PluginsConfig) -> None:
    # Test for remove plugin
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    # Disable TestEmpty2
    config.disabledPlugins.value = ["TestEmpty2"]
    loader.updateDisableList()

    assert len(loader.loadedPlugins) == 3
    assert "TestEmpty1" in loader.loadedPlugins
    assert "TestEmpty2" in loader.loadedPlugins
    assert "TestWikiCommand" in loader.loadedPlugins


def test_disabled_plugins(application: Application, config: PluginsConfig) -> None:
    # Add the TestEmpty1 plugin to the black list
    config.disabledPlugins.value = ["TestEmpty1"]

    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 2
    assert loader["TestEmpty2"].name == "TestEmpty2"
    assert loader["TestEmpty2"].version == "0.1"
    assert loader["TestEmpty2"].description == "This plugin is empty"

    assert loader["TestWikiCommand"].name == "TestWikiCommand"
    assert loader["TestWikiCommand"].version == "0.1"

    assert len(loader.disabledPlugins) == 1
    assert loader.disabledPlugins["TestEmpty1"].name == "TestEmpty1"
    assert loader.disabledPlugins["TestEmpty1"].version == "0.1"
    assert loader.disabledPlugins["TestEmpty1"].description == "This plugin is empty"


def test_remove(application: Application, config: PluginsConfig) -> None:
    # Test for remove plugin
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    # Disable TestEmpty2
    config.disabledPlugins.value = ["TestEmpty2"]
    loader.updateDisableList()

    # pre-check
    assert len(loader) == 2
    assert len(loader.disabledPlugins) == 1

    # remove "TestEmpty1" (enabled)
    assert loader.remove("TestEmpty1")

    assert len(loader) == 1
    assert len(loader.disabledPlugins) == 1

    # remove "TestEmpty2" (disabled)
    assert loader.remove("TestEmpty2")

    assert len(loader) == 1
    assert len(loader.disabledPlugins) == 0

    # remove "TestEmpty3" (None)
    assert loader.remove("TestEmpty3") is None

    assert len(loader) == 1
    assert len(loader.disabledPlugins) == 0


def test_on_off_plugins_1(application: Application, config: PluginsConfig) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0

    # Disable the TestEmpty1 plugin
    config.disabledPlugins.value = ["TestEmpty1"]
    loader.updateDisableList()

    assert len(loader) == 2
    assert len(loader.disabledPlugins) == 1

    assert loader["TestEmpty2"].name == "TestEmpty2"
    assert loader.disabledPlugins["TestEmpty1"].name == "TestEmpty1"


def test_on_off_plugins_2(application: Application) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0

    # Update the black list without changes
    loader.updateDisableList()

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0


def test_on_off_plugins_3(application: Application, config: PluginsConfig) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0

    # Add the nonexistent plugins to the black list
    config.disabledPlugins.value = ["TestEmpty1111"]
    loader.updateDisableList()

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0


def test_on_off_plugins_4(application: Application, config: PluginsConfig) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    # Block all the plugins at once
    config.disabledPlugins.value = [
        "TestEmpty1",
        "TestEmpty2",
        "TestWikiCommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.disabledPlugins) == 3

    # Update the plugins without changes
    loader.updateDisableList()

    assert len(loader) == 0
    assert len(loader.disabledPlugins) == 3


def test_on_off_plugins_5(application: Application, config: PluginsConfig) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    # Block all the plugins at once
    config.disabledPlugins.value = [
        "TestEmpty1",
        "TestEmpty2",
        "TestWikiCommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.disabledPlugins) == 3

    # Enable all the plugins
    config.disabledPlugins.value = []
    loader.updateDisableList()

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0


def test_on_off_plugins_6(application: Application, config: PluginsConfig) -> None:
    # Test enabling and disabling the plugins
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
    ]

    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 3
    assert len(loader.disabledPlugins) == 0
    assert loader["TestEmpty1"].enabled

    # Disable the TestEmpty1 plugin
    config.disabledPlugins.value = ["TestEmpty1"]
    loader.updateDisableList()

    assert not loader.disabledPlugins["TestEmpty1"].enabled

    # Enable the TestEmpty1 plugin again
    config.disabledPlugins.value = []
    loader.updateDisableList()

    assert loader["TestEmpty1"].enabled


def test_disable(application: Application) -> None:
    dirlist = ["testdata/plugins/testempty1", "testdata/plugins/testempty2"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader.loadedPlugins) == 2

    loader.disable("TestEmpty1")

    assert len(loader.disabledPlugins) == 1


def test_double_disable(application: Application) -> None:
    dirlist = ["testdata/plugins/testempty1", "testdata/plugins/testempty2"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader.loadedPlugins) == 2

    loader.disable("TestEmpty1")
    loader.disable("TestEmpty1")

    assert len(loader.disabledPlugins) == 1


def test_enable(application: Application, config: PluginsConfig) -> None:
    config.disabledPlugins.value = ["TestEmpty1", "TestEmpty2"]

    dirlist = ["testdata/plugins/testempty1", "testdata/plugins/testempty2"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader.disabledPlugins) == 2

    loader.enable("TestEmpty1")

    assert len(loader) == 1
    assert len(loader.disabledPlugins) == 1

    loader.enable("TestEmpty2")
    loader.enable("TestEmpty2")

    assert len(loader) == 2
    assert len(loader.disabledPlugins) == 0


def test_empty(application: Application) -> None:
    loader = PluginsLoader(application)
    assert len(loader) == 0


def test_load(application: Application) -> None:
    dirlist = [
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        "testdata/plugins/testempty2",
    ]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 2
    assert loader["TestEmpty1"].name == "TestEmpty1"
    assert loader["TestEmpty1"].version == "0.1"
    assert loader["TestEmpty1"].description == "This plugin is empty"
    assert loader["TestEmpty1"].application == application

    assert loader["TestEmpty2"].name == "TestEmpty2"
    assert loader["TestEmpty2"].version == "0.1"
    assert loader["TestEmpty2"].description == "This plugin is empty"

    # Check the iteration
    for plugin in loader:
        assert plugin == loader["TestEmpty1"] or plugin == loader["TestEmpty2"]

    loader.clear()
    assert len(loader) == 0


def test_import(application: Application) -> None:
    dirlist = ["testdata/plugins/testimport"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 1


def test_reload(application: Application) -> None:

    tmp_plugin_dir = "testdata/plugins/testreload"

    # init test
    shutil.copyfile(
        "testdata/plugins/testreload/testreload/testreload.v1",
        "testdata/plugins/testreload/testreload/plugin.py",
    )

    dirlist = [tmp_plugin_dir]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    # pre-observation
    assert len(loader) == 1
    assert loader["TestReload"].name == "TestReload"
    assert loader["TestReload"].version == "0.1"

    # replace plugin file to ver 0.2
    os.remove("testdata/plugins/testreload/testreload/plugin.py")
    sleep(1)
    shutil.copyfile(
        "testdata/plugins/testreload/testreload/testreload.v2",
        "testdata/plugins/testreload/testreload/plugin.py",
    )

    # observation
    loader.reload("TestReload")
    assert len(loader) == 1
    assert loader["TestReload"].name == "TestReload"
    assert loader["TestReload"].version == "0.2"

    # restore
    os.remove("testdata/plugins/testreload/testreload/plugin.py")


def test_version_01(application: Application) -> None:
    dirlist = ["testdata/plugins/testempty3"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 1
    assert loader["TestEmpty3"].name == "TestEmpty3"
    assert loader["TestEmpty3"].version == "0.5"


def test_version_02(application: Application) -> None:
    dirlist = ["testdata/plugins/testempty4"]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 1
    assert loader["TestEmpty4"].name == "TestEmpty4"
    assert loader["TestEmpty4"].version == None


def test_load_invalid_01(application: Application) -> None:
    dirlist = [
        "testdata/plugins/testinvalid",  # There is no such directory
        "testdata/plugins/testinvalid1",
        "testdata/plugins/testinvalid2",
        "testdata/plugins/testinvalid4",
        "testdata/plugins/testinvalid5",
        "testdata/plugins/testinvalid6",
        "testdata/plugins/testinvalid7",
        # no plugin.py file in the packages
        "testdata/plugins/testinvalid8",
        "testdata/plugins/testempty1",
        "testdata/plugins/testempty2",
        # The link to the testempty2 plugin is repeated once more
        "testdata/plugins/testempty2",
        "testdata/plugins/testwikicommand",
        "testdata/plugins/testoutdated",
        "testdata/plugins/testfromfuture",
    ]

    loader = PluginsLoader(application)
    loader.enableOutput = False
    loader.load(dirlist)

    assert len(loader) == 3
    assert loader["TestEmpty1"].name == "TestEmpty1"
    assert loader["TestEmpty1"].version == "0.1"
    assert loader["TestEmpty1"].description == "This plugin is empty"

    assert loader["TestEmpty2"].name == "TestEmpty2"
    assert loader["TestEmpty2"].version == "0.1"
    assert loader["TestEmpty2"].description == "This plugin is empty"

    assert loader["TestWikiCommand"].name == "TestWikiCommand"
    assert loader["TestWikiCommand"].version == "0.1"


def test_load_invalid_02(application: Application) -> None:
    dirlist = ["testdata/plugins/testinvalid1"]

    loader = PluginsLoader(application)
    loader.enableOutput = False
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.invalidPlugins) == 1

    assert "TypeError" in loader.invalidPlugins[0].description


def test_load_invalid_03(application: Application) -> None:
    dirlist = ["testdata/plugins/testfromfuture"]

    loader = PluginsLoader(application)
    loader.enableOutput = False
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.invalidPlugins) == 1


def test_load_invalid_04(application: Application) -> None:
    dirlist = ["testdata/plugins/testoutdated"]

    loader = PluginsLoader(application)
    loader.enableOutput = False
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.invalidPlugins) == 1


def test_get_info(application: Application) -> None:
    dirlist = [
        "testdata/plugins/testempty1",
    ]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 1
    assert loader["TestEmpty1"].name == "TestEmpty1"
    assert loader["TestEmpty1"].version == "0.1"

    plugInfo = loader.getInfo("TestEmpty1")
    assert isinstance(plugInfo, AppInfo)


def test_get_info_disabled(application: Application, config: PluginsConfig) -> None:
    # Add the TestEmpty1 plugin to the black list
    config.disabledPlugins.value = ["TestEmpty1"]

    dirlist = [
        "testdata/plugins/testempty1",
    ]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 0
    assert len(loader.disabledPlugins) == 1

    plugInfo = loader.getInfo("TestEmpty1")
    assert isinstance(plugInfo, AppInfo)


def test_get_info_none(application: Application) -> None:
    dirlist = [
        "testdata/plugins/testempty1",
    ]
    loader = PluginsLoader(application)
    loader.load(dirlist)

    assert len(loader) == 1

    plugInfo = loader.getInfo("Wrong_module")
    assert plugInfo is None
