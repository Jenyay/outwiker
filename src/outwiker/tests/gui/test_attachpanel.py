"""Tests for the attachments panel."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage, createNotesTree
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.tests.utils import removeDir


@pytest.fixture(scope="module")
def ow_application(ow_application_factory) -> OutWikerApplication:
    """Main window with the attachments panel."""
    return ow_application_factory(createAttachPanel=True)


@pytest.fixture
def wikiroot_with_pages(
    wikiroot: WikiDocument,
) -> WikiDocument:
    """
    Wiki with two pages.

    It is not connected to the application on purpose; the tests connect it
    themselves.
    """
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])

    return wikiroot


@pytest.fixture
def page(wikiroot_with_pages: WikiDocument) -> WikiPage:
    """The second page of the wiki."""
    return wikiroot_with_pages["Страница 2"]


@pytest.fixture
def files(samplefiles_path: Path) -> list[Path]:
    """Sample files used to test the attachments."""
    return [
        samplefiles_path / "accept.png",
        samplefiles_path / "add.png",
        samplefiles_path / "anchor.png",
        samplefiles_path / "файл с пробелами.tmp",
        samplefiles_path / "dir",
    ]


def test_empty(main_window: MainWindow) -> None:
    """The attachments panel is empty when no page is selected."""
    assert main_window.attachPanel.panel is not None
    assert main_window.attachPanel.panel.attachList is not None
    assert main_window.attachPanel.panel.toolBar is not None
    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_attach_1(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel is updated when an attached file is removed."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    attach.removeAttach([files[0].name])
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files) - 1


def test_attach_2(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel lists the attached files."""
    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page

    attach = Attachment(page)
    attach.attach(files)

    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)


def test_attach_3(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel is updated when more files are attached."""
    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page

    attach = Attachment(page)
    attach.attach(files[:1])

    assert main_window.attachPanel.panel.attachList.GetItemCount() == 1
    attach.attach(files[1:])

    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)


def test_attach_4(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel shows the attachments of the selected page only."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    application.wikiroot.selectedPage = wikiroot_with_pages["Страница 1"]
    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_attach_5(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel is empty when the wiki is closed."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    application.wikiroot = None
    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_attach_6(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel is empty when the page is deselected."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    application.wikiroot.selectedPage = None
    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_attach_7(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel is empty when the wiki's selected page is deselected."""
    attach = Attachment(page)
    attach.attach(files)

    wikiroot_with_pages.selectedPage = page
    application.wikiroot = wikiroot_with_pages

    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    application.wikiroot.selectedPage = None
    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_attach_8(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel does not react to attachments when the wiki is not opened."""
    # The wiki is not connected to the application. The panel must not react
    # to the attached files.
    wikiroot_with_pages.selectedPage = page

    attach = Attachment(page)
    attach.attach(files)

    assert main_window.attachPanel.panel.attachList.GetItemCount() == 0


def test_reloading(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
    samplefiles_path: Path,
    tmp_path: Path,
) -> None:
    """The panel shows the attachments of the newly opened wiki."""
    attach = Attachment(page)
    attach.attach(files)

    wikiroot_with_pages.selectedPage = page
    application.wikiroot = wikiroot_with_pages

    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(files)

    # Create a different independent wiki
    new_path = tmp_path / "new_wiki"
    new_path.mkdir()
    new_wikiroot = createNotesTree(new_path)

    TextPageFactory().create(new_wikiroot, "Новая страница 1", [])
    TextPageFactory().create(new_wikiroot, "Новая страница 2", [])

    new_files = ["accept.png", "add.png", "anchor.png"]
    new_full_files_path = [samplefiles_path / fname for fname in new_files]

    new_attach = Attachment(new_wikiroot["Новая страница 1"])
    new_attach.attach(new_full_files_path)
    new_wikiroot.selectedPage = new_wikiroot["Новая страница 1"]

    application.wikiroot = new_wikiroot
    assert main_window.attachPanel.panel.attachList.GetItemCount() == len(
        new_full_files_path
    )

    application.wikiroot.selectedPage = None
    application.wikiroot = None
    removeDir(new_path)


def test_subdir_1(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel lists the contents of the subdirectory."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    attach_panel = main_window.attachPanel.panel
    page.currentAttachSubdir = "dir"

    assert attach_panel.attachList.GetItemCount() == 4


def test_subdir_2(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel lists a nested subdirectory."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    attach_panel = main_window.attachPanel.panel
    page.currentAttachSubdir = "dir/subdir/subdir2/"

    assert attach_panel.attachList.GetItemCount() == 5


def test_subdir_parent(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel lists the root files when the subdirectory is reset."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    attach_panel = main_window.attachPanel.panel
    page.currentAttachSubdir = None

    assert attach_panel.attachList.GetItemCount() == len(files)


def test_subdir_and_return(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
) -> None:
    """The panel returns to the root files when the subdirectory is reset."""
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    attach_panel = main_window.attachPanel.panel

    page.currentAttachSubdir = "dir/subdir/subdir2/"
    assert attach_panel.attachList.GetItemCount() == 5

    page.currentAttachSubdir = None
    assert attach_panel.attachList.GetItemCount() == len(files)


def test_subdir_new_attaches(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
    files: list[Path],
    samplefiles_path: Path,
) -> None:
    """The panel lists a newly attached file in a subdirectory."""
    subdir = "dir/subdir/subdir2/"
    attach = Attachment(page)
    attach.attach(files)

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page
    attach_panel = main_window.attachPanel.panel
    page.currentAttachSubdir = subdir

    assert attach_panel.attachList.GetItemCount() == 5

    new_file = samplefiles_path / "dir.png"
    attach.attach([new_file], subdir)

    assert attach_panel.attachList.GetItemCount() == 6


def test_create_subdir(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
) -> None:
    """The panel lists a newly created subdirectory."""
    subdir = "subdir"
    attach = Attachment(page)
    attach_panel = main_window.attachPanel.panel

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page

    attach.createSubdir(subdir)
    page.currentAttachSubdir = subdir

    assert attach_panel.attachList.GetItemCount() == 1


def test_hidden_dir(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
) -> None:
    """The panel does not list hidden subdirectories at the root."""
    subdir = "__subdir"
    attach = Attachment(page)
    attach_panel = main_window.attachPanel.panel

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page

    attach.createSubdir(subdir)
    assert attach_panel.attachList.GetItemCount() == 0


def test_subdir_with_double_underscore(
    main_window: MainWindow,
    application: Application,
    wikiroot_with_pages: WikiDocument,
    page: WikiPage,
) -> None:
    """The panel lists hidden subdirectories in a non-root subdirectory."""
    subdir = "subdir/__subdir"
    attach = Attachment(page)
    attach_panel = main_window.attachPanel.panel

    application.wikiroot = wikiroot_with_pages
    application.wikiroot.selectedPage = page

    attach.createSubdir(subdir)
    page.currentAttachSubdir = "subdir"
    assert attach_panel.attachList.GetItemCount() == 2
