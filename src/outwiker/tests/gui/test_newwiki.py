"""Tests for creating a wiki through the application interface."""

from collections.abc import Iterator
from pathlib import Path

import pytest
import wx

from outwiker.api.app.tree import createNewWiki
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.tester import Tester


@pytest.fixture
def wiki_path(tmp_path: Path) -> Path:
    """Path of the wiki that does not exist before the test."""
    return tmp_path / "wiki"


@pytest.fixture(autouse=True)
def cleaner() -> Iterator[None]:
    """The queued dialogs are cleared before and after the test."""
    Tester.dialogTester.clear()

    yield

    Tester.dialogTester.clear()


def _select_file(dialog, path: str) -> int:
    dialog.SetDataForTest(path)
    return wx.ID_OK


def test_create(
    application: Application,
    main_window: MainWindow,
    wiki_path: Path,
) -> None:
    """The wiki is created and the first page is opened."""
    Tester.dialogTester.append(_select_file, str(wiki_path))
    createNewWiki(main_window, application)

    assert Tester.dialogTester.count == 0
    assert application.wikiroot is not None
    assert len(application.wikiroot.children) == 1
    assert len(application.wikiroot.children[0].content) != 1
    assert application.wikiroot.children[0].getTypeString() == "wiki"
