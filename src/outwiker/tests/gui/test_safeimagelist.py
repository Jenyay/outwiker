"""Tests for the image list that accepts any bitmap size."""

from pathlib import Path

import pytest

from outwiker.core.exceptions import InvalidImageFormat
from outwiker.gui.controls.safeimagelist import SafeImageList

_WIDTH = 16
_HEIGHT = 16


@pytest.fixture(autouse=True)
def gui_application(wxapp) -> None:
    """The images are read through wx."""


@pytest.fixture
def imagelist() -> SafeImageList:
    """Image list with the size used in the tests."""
    return SafeImageList(_WIDTH, _HEIGHT)


def test_16x16(imagelist: SafeImageList) -> None:
    """The image of the same size is added without resizing."""
    imagelist.AddFromFile("testdata/images/16x16.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_15x15(imagelist: SafeImageList) -> None:
    """The smaller image is scaled up to the size of the list."""
    imagelist.AddFromFile("testdata/images/15x15.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_15x16(imagelist: SafeImageList) -> None:
    """The image narrower than the list is scaled up."""
    imagelist.AddFromFile("testdata/images/15x16.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_16x15(imagelist: SafeImageList) -> None:
    """The image lower than the list is scaled up."""
    imagelist.AddFromFile("testdata/images/16x15.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_17x16(imagelist: SafeImageList) -> None:
    """The image wider than the list is scaled down."""
    imagelist.AddFromFile("testdata/images/17x16.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_16x17(imagelist: SafeImageList) -> None:
    """The image higher than the list is scaled down."""
    imagelist.AddFromFile("testdata/images/16x17.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_17x17(imagelist: SafeImageList) -> None:
    """The image larger than the list is scaled down."""
    imagelist.AddFromFile("testdata/images/17x17.png")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_invalid_format(imagelist: SafeImageList, samplefiles_path: Path) -> None:
    """A file that is not an image raises an error."""
    with pytest.raises(InvalidImageFormat):
        imagelist.AddFromFile(samplefiles_path / "filename.tmp")


def test_svg(imagelist: SafeImageList) -> None:
    """The SVG image is converted to a bitmap of the size of the list."""
    imagelist.AddFromFile("testdata/images/example.svg")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH
    assert size[1] == _HEIGHT


def test_svg_scale() -> None:
    """The scale of the image list is applied to the SVG image."""
    imagelist = SafeImageList(_WIDTH, _HEIGHT, scale=2)
    imagelist.AddFromFile("testdata/images/example.svg")
    size = imagelist.GetSize(0)
    assert size[0] == _WIDTH * 2
    assert size[1] == _HEIGHT * 2
