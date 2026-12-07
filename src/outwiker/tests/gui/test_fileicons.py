"""Tests for the classes showing the icons of the attached files."""

import os
from pathlib import Path

import pytest

from outwiker.gui.fileicons import UnixFileIcons, WindowsFileIcons


@pytest.fixture(autouse=True)
def gui_application(wxapp) -> None:
    """The images of the icons are read through wx."""


def test_init_unix() -> None:
    """A new icons object contains no images."""
    fi = UnixFileIcons()

    assert fi.dictSize == 0
    assert fi.imageListCount == 0


def test_ext_unix() -> None:
    """The icon is loaded by the extension and cached."""
    fi = UnixFileIcons()

    index = fi.getFileImage("/file.bmp")
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3

    index = fi.getFileImage("/file.gif")
    assert fi.dictSize == 2
    assert fi.imageListCount == 5
    assert index == 4

    index = fi.getFileImage("/other_file.bmp")
    assert fi.dictSize == 2
    assert fi.imageListCount == 5
    assert index == 3


def test_invalid_icon_unix() -> None:
    """An unknown extension gets the default icon."""
    fi = UnixFileIcons()
    fname = "c:\\file.abyrvalg"

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0


def test_folder_unix(samplefiles_path: Path) -> None:
    """A directory gets the folder icon."""
    fi = UnixFileIcons()
    fname = str(samplefiles_path)

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 1


def test_clear_unix() -> None:
    """Clearing the icons removes the loaded images."""
    fi = UnixFileIcons()

    index = fi.getFileImage("c:\\file.bmp")
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3

    fi.clear()
    assert fi.dictSize == 0
    assert fi.imageListCount == 0


def test_clear_after_unix() -> None:
    """The icons can be loaded again after clearing."""
    fi = UnixFileIcons()
    fi.clear()

    index = fi.getFileImage("c:\\file.bmp")

    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3


def test_clear_after_invalid_unix() -> None:
    """An unknown extension is handled after clearing."""
    fi = UnixFileIcons()
    fi.clear()

    index = fi.getFileImage("c:\\file.abyrvalg")

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_after_folder_win(samplefiles_path: Path) -> None:
    """A directory gets the folder icon after clearing."""
    fi = WindowsFileIcons()
    fi.clear()

    index = fi.getFileImage(str(samplefiles_path))

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 1


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_after_folder_unix(samplefiles_path: Path) -> None:
    """The Unix icons handle a directory after clearing."""
    fi = UnixFileIcons()
    fi.clear()

    index = fi.getFileImage(str(samplefiles_path))

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 1


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_init_win() -> None:
    """A new icons object contains no images."""
    fi = WindowsFileIcons()

    assert fi.dictSize == 0
    assert fi.imageListCount == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_ext_win() -> None:
    """The icon is loaded by the extension and cached."""
    fi = WindowsFileIcons()

    index = fi.getFileImage("c:\\file.bmp")
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3

    index = fi.getFileImage("c:\\file.gif")
    assert fi.dictSize == 2
    assert fi.imageListCount == 5
    assert index == 4

    index = fi.getFileImage("c:\\other_file.bmp")
    assert fi.dictSize == 2
    assert fi.imageListCount == 5
    assert index == 3


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_exe_win() -> None:
    """The exe icon is taken by the file name and cached."""
    fi = WindowsFileIcons()
    fname = "testdata\\samplefiles\\example.exe"

    index = fi.getFileImage(fname)
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3

    index = fi.getFileImage(fname)
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_exe_invalid_win() -> None:
    """A missing exe file gets the default icon."""
    fi = WindowsFileIcons()
    fname = "testdata\\samplefiles\\invalid.exe"

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_exe_invalid2_win() -> None:
    """An invalid exe file gets the default icon."""
    fi = WindowsFileIcons()
    fname = "testdata\\samplefiles\\invalid_none.exe"

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_invalid_icon_win() -> None:
    """An unknown extension gets the default icon."""
    fi = WindowsFileIcons()
    fname = "c:\\file.abyrvalg"

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_folder_win(samplefiles_path: Path) -> None:
    """A directory gets the folder icon."""
    fi = WindowsFileIcons()
    fname = str(samplefiles_path)

    index = fi.getFileImage(fname)

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 1


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_win() -> None:
    """Clearing the icons removes the loaded images."""
    fi = WindowsFileIcons()

    index = fi.getFileImage("c:\\file.bmp")
    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3

    fi.clear()
    assert fi.dictSize == 0
    assert fi.imageListCount == 0


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_after_win() -> None:
    """The icons can be loaded again after clearing."""
    fi = WindowsFileIcons()
    fi.clear()

    index = fi.getFileImage("c:\\file.bmp")

    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_after_exe_win() -> None:
    """The exe icon is loaded again after clearing."""
    fi = WindowsFileIcons()
    fi.clear()

    index = fi.getFileImage("testdata\\samplefiles\\example.exe")

    assert fi.dictSize == 1
    assert fi.imageListCount == 4
    assert index == 3


@pytest.mark.skipif(os.name != "nt", reason="The test is executed under Windows only")
def test_clear_after_invalid_win() -> None:
    """An unknown extension is handled after clearing."""
    fi = WindowsFileIcons()
    fi.clear()

    index = fi.getFileImage("c:\\file.abyrvalg")

    assert fi.dictSize == 0
    assert fi.imageListCount == 3
    assert index == 0
