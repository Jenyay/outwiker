"""Tests for the IconMaker class."""

from pathlib import Path

import pytest
from PIL import Image

from outwiker.gui.defines import ICONS_HEIGHT, ICONS_WIDTH
from outwiker.gui.iconmaker import IconMaker


def test_no_resize_png(tmp_path: Path):
    fname_in = "testdata/images/icon.png"
    fname_out = tmp_path / "result.png"

    iconmaker = IconMaker()
    iconmaker.create(fname_in, str(fname_out))

    assert fname_out.exists()

    with Image.open(fname_out) as img:
        assert img.size == (ICONS_WIDTH, ICONS_HEIGHT)


def test_overwrite(tmp_path: Path):
    fname_in = "testdata/images/icon.png"
    fname_out = tmp_path / "result.png"

    iconmaker = IconMaker()
    iconmaker.create(fname_in, str(fname_out))
    iconmaker.create(fname_in, str(fname_out))

    with Image.open(fname_out) as img:
        assert fname_out.exists()
        assert img.size == (ICONS_WIDTH, ICONS_HEIGHT)


@pytest.mark.parametrize(
    "fname_in",
    [
        "testdata/images/16x16.png",
        "testdata/images/16x8.png",
        "testdata/images/8x8.png",
        "testdata/images/8x16.png",
        "testdata/images/16x15.png",
        "testdata/images/16x17.png",
        "testdata/images/15x16.png",
        "testdata/images/17x16.png",
        "testdata/images/15x15.png",
        "testdata/images/17x17.png",
        "testdata/images/first.png",
        "testdata/images/first_vertical.png",
    ],
)
def test_resize(fname_in: str, tmp_path: Path):
    fname_out = tmp_path / "result.png"
    iconmaker = IconMaker()

    iconmaker.create(fname_in, str(fname_out))
    with Image.open(fname_out) as img:
        assert fname_out.exists()
        assert img.size == (ICONS_WIDTH, ICONS_HEIGHT)
