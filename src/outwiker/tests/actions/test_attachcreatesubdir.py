"""Tests for the action creating a subdirectory in the attachments."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.app.attachment import getDefaultSubdirName
from outwiker.app.actions.attachcreatesubdir import AttachCreateSubdirAction
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.tree import WikiDocument, WikiPage
from outwiker.gui.actioncontroller import ActionController
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def action_controller(ow_application: OutWikerApplication) -> ActionController:
    """
    Controller of the main window with all the actions registered.

    The tests take the actions from the registry, so the main window has to be
    created before the controller is read.
    """
    controller = ow_application.application.actionController
    assert controller is not None
    return controller


@pytest.fixture
def page(
    application: Application,
    ow_application: OutWikerApplication,
    wikiroot: WikiDocument,
) -> Iterator[WikiPage]:
    """Text page opened and selected in the application."""
    test_page = TextPageFactory().create(wikiroot, "page", [])
    application.wikiroot = wikiroot
    application.selectedPage = test_page

    yield test_page

    application.selectedPage = None
    application.wikiroot = None


def test_single_run(action_controller: ActionController, page: WikiPage) -> None:
    """The action creates the default subdirectory in the attachments."""
    action = action_controller.getAction(AttachCreateSubdirAction.stringId)
    attach = Attachment(page)

    action.run(None)

    root = Path(attach.getAttachPath(create=False))
    new_subdir = root / getDefaultSubdirName()

    assert root.exists()
    assert new_subdir.exists()
    assert new_subdir.is_dir()


def test_single_subdir_run(action_controller: ActionController, page: WikiPage) -> None:
    """The subdirectory is created inside the current attachment subdirectory."""
    subdir = "subdir"
    action = action_controller.getAction(AttachCreateSubdirAction.stringId)
    attach = Attachment(page)
    attach.createSubdir(subdir)
    page.currentAttachSubdir = subdir

    action.run(None)

    root = Path(attach.getAttachPath(create=False))
    new_subdir = root / subdir / getDefaultSubdirName()

    assert new_subdir.exists()
    assert new_subdir.is_dir()


def test_repeat_run(action_controller: ActionController, page: WikiPage) -> None:
    """The repeated runs create the subdirectories with the unique names."""
    action = action_controller.getAction(AttachCreateSubdirAction.stringId)
    attach = Attachment(page)

    action.run(None)
    action.run(None)
    action.run(None)

    root = Path(attach.getAttachPath(create=False))
    new_subdir_1 = root / getDefaultSubdirName()
    new_subdir_2 = root / (getDefaultSubdirName() + " (1)")
    new_subdir_3 = root / (getDefaultSubdirName() + " (2)")

    assert root.exists()
    assert new_subdir_1.exists()
    assert new_subdir_1.is_dir()

    assert new_subdir_2.exists()
    assert new_subdir_2.is_dir()

    assert new_subdir_3.exists()
    assert new_subdir_3.is_dir()


def test_file_exists(action_controller: ActionController, page: WikiPage) -> None:
    """The attached file has the same name as the new subdirectory."""
    action = action_controller.getAction(AttachCreateSubdirAction.stringId)
    attach = Attachment(page)

    root = Path(attach.getAttachPath(create=True))
    fname = root / getDefaultSubdirName()
    with open(fname, "w"):
        pass

    action.run(None)

    new_subdir = root / (getDefaultSubdirName() + " (1)")

    assert new_subdir.exists()
    assert new_subdir.is_dir()


def test_readonly(action_controller: ActionController, page: WikiPage) -> None:
    """The action does nothing for a readonly page."""
    page.readonly = True
    action = action_controller.getAction(AttachCreateSubdirAction.stringId)
    action.run(None)
