"""Tests for the main window of the application."""

from collections.abc import Iterator
from os.path import basename

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.gui.guiconfig import MainWindowConfig
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture(scope="module")
def ow_application_panels(ow_application_factory) -> OutWikerApplication:
    """Application with the tree, attachments and tags panels created."""
    return ow_application_factory(
        createTreePanel=True,
        createAttachPanel=True,
        createTagsPanel=True,
    )


@pytest.fixture
def main_window_panels(ow_application_panels: OutWikerApplication) -> MainWindow:
    window = ow_application_panels.getMainWindow()
    assert window is not None
    return window


@pytest.fixture
def config(application: Application) -> Iterator[MainWindowConfig]:
    """Main window configuration with the default title format."""
    config = MainWindowConfig(application.config)
    config.titleFormat.value = MainWindowConfig.TITLE_FORMAT_DEFAULT

    yield config

    config.titleFormat.value = MainWindowConfig.TITLE_FORMAT_DEFAULT


@pytest.fixture
def wikiroot_with_pages(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the tree of pages used in the title tests."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    return wikiroot


@pytest.fixture(autouse=True)
def cleaner(application: Application) -> Iterator[None]:
    """The wiki is closed after each test."""
    yield

    application.selectedPage = None
    application.wikiroot = None


def test_properties(main_window_panels: MainWindow) -> None:
    """The components of the main window are created."""
    assert main_window_panels.treePanel.panel is not None
    assert main_window_panels.pagePanel is not None
    assert main_window_panels.attachPanel is not None
    assert main_window_panels.toolbars is not None
    assert main_window_panels.statusbar is not None
    assert main_window_panels.mainWindowConfig is not None


def test_title_01(
    application: Application,
    main_window_panels: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: MainWindowConfig,
) -> None:
    """The page title and the file name are inserted into the window title."""
    config.titleFormat.value = "OutWiker - {page} - {file}"

    assert main_window_panels.GetTitle() == "OutWiker"

    application.wikiroot = wikiroot_with_pages
    assert (
        main_window_panels.GetTitle()
        == f"OutWiker -  - {basename(wikiroot_with_pages.path)}"
    )

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Страница 1"]
    assert (
        main_window_panels.GetTitle()
        == f"OutWiker - Страница 1 - {basename(wikiroot_with_pages.path)}"
    )

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Страница 2/Страница 3"]
    assert (
        main_window_panels.GetTitle()
        == f"OutWiker - Страница 3 - {basename(wikiroot_with_pages.path)}"
    )


def test_title_02(
    application: Application,
    main_window_panels: MainWindow,
    wikiroot_with_pages: WikiDocument,
    config: MainWindowConfig,
) -> None:
    """The title format with the file name in the beginning is respected."""
    config.titleFormat.value = "{file} - {page} - OutWiker"

    assert main_window_panels.GetTitle() == "OutWiker"

    application.wikiroot = wikiroot_with_pages
    assert (
        main_window_panels.GetTitle()
        == f"{basename(wikiroot_with_pages.path)} -  - OutWiker"
    )

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Страница 1"]
    assert (
        main_window_panels.GetTitle()
        == f"{basename(wikiroot_with_pages.path)} - Страница 1 - OutWiker"
    )

    wikiroot_with_pages.selectedPage = wikiroot_with_pages["Страница 2/Страница 3"]
    assert (
        main_window_panels.GetTitle()
        == f"{basename(wikiroot_with_pages.path)} - Страница 3 - OutWiker"
    )
