"""Tests for the dialog inserting the source code from attached files."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.gui.tester import Tester


@pytest.fixture
def dialog(
    plugin_loader: PluginsLoader, application: Application, main_window: MainWindow
) -> Iterator[Any]:
    """Dialog for inserting the (:source:) command."""
    from source.insertdialog import InsertDialog

    insert_dialog = InsertDialog(main_window, application.theme)

    yield insert_dialog

    insert_dialog.Destroy()


@pytest.fixture
def controller(config, dialog, single_wiki_page: WikiPage) -> Iterator[Any]:
    """Controller of the dialog for inserting the (:source:) command."""
    from source.insertdialogcontroller import InsertDialogController

    Tester.dialogTester.clear()
    dialog_controller = InsertDialogController(single_wiki_page, dialog, config)

    yield dialog_controller

    Tester.dialogTester.clear()


@pytest.fixture
def sources_path(samplefiles_path: Path) -> Path:
    """Directory with the sample source files in different encodings."""
    return samplefiles_path / "sources"


@pytest.fixture
def two_source_files(single_wiki_page: WikiPage, sources_path: Path) -> None:
    """Two attached source files in different encodings."""
    attach = Attachment(single_wiki_page)
    attach.attach([sources_path / "source_utf8.py"])
    attach.attach([sources_path / "source_cp1251.cs"])


def test_attachment1(controller, dialog) -> None:
    Tester.dialogTester.appendOk()
    controller.showDialog()

    assert dialog.attachmentComboBox.GetCount() == 0


def test_attachment2(controller, dialog, two_source_files) -> None:
    Tester.dialogTester.appendOk()
    controller.showDialog()

    assert dialog.attachmentComboBox.GetCount() == 3
    assert dialog.attachmentComboBox.GetFilesListRelative() == [
        "source_cp1251.cs",
        "source_utf8.py",
    ]


def test_attachment3(controller, dialog, two_source_files) -> None:
    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)
    controller.updateFileChecked()

    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(0)

    result = controller.getCommandStrings()

    assert result == ('(:source file="Attach:source_cp1251.cs":)', "(:sourceend:)")


def test_attachment4(controller, dialog, two_source_files) -> None:
    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)
    controller.updateFileChecked()

    dialog.attachmentComboBox.SetValue("source_utf8.py")
    dialog.encodingComboBox.SetSelection(0)

    result = controller.getCommandStrings()

    assert result == ('(:source file="Attach:source_utf8.py":)', "(:sourceend:)")


def test_attachment5(controller, dialog, two_source_files) -> None:
    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)
    controller.updateFileChecked()

    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(2)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:source_cp1251.cs" encoding="cp1251":)',
        "(:sourceend:)",
    )


def test_attachment6(config, controller, dialog, two_source_files) -> None:
    config.languageList.value = ["cpp", "csharp", "haskell"]

    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)

    # The checkbox change does not generate events,
    # so refresh the language list manually
    controller.loadLanguagesState()

    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(2)
    dialog.languageComboBox.SetSelection(3)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:source_cp1251.cs" encoding="cp1251" lang="haskell":)',
        "(:sourceend:)",
    )


def test_attachment7(config, controller, dialog, two_source_files) -> None:
    config.languageList.value = ["cpp", "haskell", "csharp"]

    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)
    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(2)
    dialog.languageComboBox.SetSelection(0)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:source_cp1251.cs" encoding="cp1251":)',
        "(:sourceend:)",
    )


def test_attachment8(config, controller, dialog, two_source_files) -> None:
    config.languageList.value = ["cpp", "csharp", "haskell"]

    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)

    # The checkbox change does not generate events,
    # so refresh the language list manually
    controller.loadLanguagesState()

    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(0)
    dialog.languageComboBox.SetSelection(1)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:source_cp1251.cs" lang="csharp":)',
        "(:sourceend:)",
    )


def test_attachment9(config, controller, dialog, two_source_files) -> None:
    config.languageList.value = ["cpp", "csharp", "haskell"]

    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)

    # The checkbox change does not generate events,
    # so refresh the language list manually
    controller.loadLanguagesState()

    dialog.attachmentComboBox.SetValue("source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(0)
    dialog.languageComboBox.SetSelection(1)
    dialog.tabWidthSpin.SetValue(10)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:source_cp1251.cs" lang="csharp" tabwidth="10":)',
        "(:sourceend:)",
    )


def test_attachment_subdir(
    controller, dialog, single_wiki_page: WikiPage, sources_path: Path
) -> None:
    subdir = "subdir 1/subdir 2/"
    attach = Attachment(single_wiki_page)
    attach.createSubdir(subdir)

    files_src = [
        sources_path / fname for fname in ("source_utf8.py", "source_cp1251.cs")
    ]

    attach.attach(files_src, subdir=subdir)

    Tester.dialogTester.appendOk()
    controller.showDialog()

    dialog.fileCheckBox.SetValue(True)
    controller.updateFileChecked()

    dialog.attachmentComboBox.SetValue(subdir + "source_cp1251.cs")
    dialog.encodingComboBox.SetSelection(0)

    result = controller.getCommandStrings()

    assert result == (
        '(:source file="Attach:subdir 1/subdir 2/source_cp1251.cs":)',
        "(:sourceend:)",
    )
