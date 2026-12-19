import locale
import shutil
from collections.abc import Callable, Iterator
from gettext import NullTranslations
from pathlib import Path

import pytest
import wx

from outwiker.api.core.tree import WikiDocument, WikiPage, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.gui.tabscontroller import TabsController
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core import defines
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.i18n import I18nConfig
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.guiconfig import GeneralGuiConfig
from outwiker.gui.tester import Tester
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory

# The modules using _() at the import time need the translations installed
# before the test modules are imported by the collector.
NullTranslations().install()


@pytest.fixture
def wiki_copy(tmp_path: Path) -> Callable[[str], Path]:
    """Factory copying a wiki directory to a temporary location.

    Use it for wikis stored in the project sources (testdata/) to prevent
    tests from modifying the original data. Returns the path to the copy.
    """

    def _copy(source: str) -> Path:
        dest = tmp_path / Path(source).name
        shutil.copytree(source, dest)
        return dest

    return _copy


@pytest.fixture(scope="session")
def samplefiles_path() -> Path:
    """Directory with the sample files used in tests."""
    return Path("testdata/samplefiles/")


@pytest.fixture
def page_with_attachments(
    single_wiki_page: WikiPage, samplefiles_path: Path
) -> Callable[[list[str]], WikiPage]:
    """Factory creating a wiki page with the given attachment files attached."""

    def _make(file_names: list[str]) -> WikiPage:
        Attachment(single_wiki_page).attach(
            [samplefiles_path / name for name in file_names]
        )

        return single_wiki_page

    return _make


@pytest.fixture
def wikiroot(tmp_path: Path) -> WikiDocument:
    """Wiki without any page"""
    wikiroot = createNotesTree(tmp_path)
    return wikiroot


@pytest.fixture
def wikiroot_opened(
    application: Application, wikiroot: WikiDocument
) -> Iterator[WikiDocument]:
    """Wiki opened in the application."""
    application.wikiroot = wikiroot

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def single_text_page(wikiroot: WikiDocument) -> WikiPage:
    """Text page of the wiki with a single page."""
    return TextPageFactory().create(wikiroot, "Страница 1", [])


@pytest.fixture
def single_wiki_page(wikiroot: WikiDocument) -> WikiPage:
    """Wiki page of the wiki with a single page."""
    return WikiPageFactory().create(wikiroot, "Страница 1", [])


@pytest.fixture
def wiki_parser(
    application: Application, single_wiki_page: WikiPage
) -> Iterator[Parser]:
    """Wiki parser of the single page used by the tests."""
    application.wikiroot = single_wiki_page.root

    yield ParserFactory().make(single_wiki_page, application)

    application.wikiroot = None


def _set_panel_flags(
    application: Application,
    *,
    createTreePanel: bool = False,
    createAttachPanel: bool = False,
    createTagsPanel: bool = False,
    createBookmarksPanel: bool = False,
) -> None:
    """Choose the panels created together with the main window."""
    application.sharedData[defines.APP_DATA_CREATE_TREE_PANEL] = createTreePanel
    application.sharedData[defines.APP_DATA_CREATE_ATTACH_PANEL] = createAttachPanel
    application.sharedData[defines.APP_DATA_CREATE_TAGS_PANEL] = createTagsPanel
    application.sharedData[defines.APP_DATA_CREATE_BOOKMARKS_PANEL] = (
        createBookmarksPanel
    )


@pytest.fixture(scope="module")
def application(tmp_path_factory) -> Iterator[Application]:
    """Application without the main window, shared by the tests of a module."""
    NullTranslations().install()
    config_file_name = str(tmp_path_factory.mktemp("outwiker") / "outwiker.ini")

    application = Application()
    application.clear()
    application.init(config_file_name)
    application.testMode = True

    i18config = I18nConfig(application.config)
    i18config.languageOption.value = "en"

    _set_panel_flags(application)

    yield application

    application.clear()


@pytest.fixture(scope="module")
def plugins_loader(
    application: Application,
) -> Iterator[Callable[..., PluginsLoader]]:
    """
    Factory fixture for loading the plugins used by the tests of a module.

    The plugins are loaded once per module (repeated calls for the same
    directories return the same loader) and unloaded after its tests.
    """
    loaders: dict[str, PluginsLoader] = {}

    def _load(*plugin_dirs: str) -> PluginsLoader:
        key = "/".join(plugin_dirs)

        if key not in loaders:
            loader = PluginsLoader(application)
            loader.load(list(plugin_dirs))
            loaders[key] = loader

        return loaders[key]

    yield _load

    for loader in loaders.values():
        loader.clear()


@pytest.fixture(scope="module")
def ow_application_factory(
    application: Application,
) -> Iterator[Callable[..., OutWikerApplication]]:
    """
    Factory creating the OutWiker application with main window over the application fixture.

    The panels are configured through application.sharedData before the main
    window is created, so the tests of a module can choose their own set. All
    the calls inside one module share the same OutWikerApplication.
    """
    created: list[OutWikerApplication] = []

    def _make(
        *,
        enableActionsGui: bool = False,
        createTreePanel: bool = False,
        createAttachPanel: bool = False,
        createTagsPanel: bool = False,
        createBookmarksPanel: bool = False,
    ) -> OutWikerApplication:
        if not created:
            _set_panel_flags(
                application,
                createTreePanel=createTreePanel,
                createAttachPanel=createAttachPanel,
                createTagsPanel=createTagsPanel,
                createBookmarksPanel=createBookmarksPanel,
            )

            ow_application = OutWikerApplication(application)
            ow_application.use_fake_html_render = True
            ow_application.enableActionsGui = enableActionsGui
            ow_application.initMainWindow()
            created.append(ow_application)

            generalConfig = GeneralGuiConfig(application.config)
            generalConfig.askBeforeExit.value = False
            wx.Log.SetLogLevel(0)
            Tester.dialogTester.clear()

        return created[0]

    yield _make

    Tester.dialogTester.clear()

    if created:
        created[0].destroyMainWindow()
        wx.SafeYield()
        created[0].MainLoop()


@pytest.fixture(scope="module")
def ow_application(ow_application_factory) -> OutWikerApplication:
    """Main window of the application with the default parameters."""
    return ow_application_factory()


@pytest.fixture(scope="module")
def wxapp() -> Iterator[wx.App]:
    app = wx.App()
    locale.setlocale(locale.LC_ALL, "")

    yield app

    app.MainLoop()
    app.Destroy()


@pytest.fixture
def empty_window(wxapp) -> Iterator[wx.Frame]:
    frame = wx.Frame(None)
    wxapp.SetTopWindow(frame)

    yield frame

    if frame:
        frame.Close()
    wx.SafeYield()


@pytest.fixture
def main_window(ow_application: OutWikerApplication) -> MainWindow:
    window = ow_application.getMainWindow()
    assert window is not None
    return window


@pytest.fixture
def action_controller(
    application: Application, main_window: MainWindow
) -> ActionController:
    """
    Controller of the application actions.

    The main window is requested first, so the controller is not None and
    all the actions are registered in it.
    """
    controller = application.actionController
    assert controller is not None
    return controller


@pytest.fixture
def tabs_controller(main_window: MainWindow) -> TabsController:
    """Tabs controller of the main window."""
    return main_window.tabsController


@pytest.fixture
def selected_page(
    ow_application: OutWikerApplication, single_text_page: WikiPage
) -> Iterator[WikiPage]:
    """
    Page opened and selected in the application under test.

    The application is shared between the tests of a module, so the wiki is
    closed on teardown.
    """
    application = ow_application.application
    assert application is not None

    Tester.dialogTester.clear()
    application.wikiroot = single_text_page.root
    application.selectedPage = single_text_page

    yield single_text_page

    application.selectedPage = None
    application.wikiroot = None
    Tester.dialogTester.clear()
