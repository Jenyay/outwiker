"""Tests for the list of the styles."""

import os.path

from outwiker.core.styleslist import StylesList


def test_empty() -> None:
    styleslist = StylesList([])
    assert len(styleslist) == 0


def test_invalid_path() -> None:
    styleslist = StylesList(["testdata/styles/invalid_not_exists"])
    assert len(styleslist) == 0


def test_load() -> None:
    dirlist = [
        "testdata/styles/example_jblog/",
        "testdata/styles/example_jnet/",
    ]

    styleslist = StylesList(dirlist)
    assert len(styleslist) == 2

    style1 = os.path.join(dirlist[0], "example_jblog")
    style2 = os.path.join(dirlist[1], "example_jnet")

    assert os.path.abspath(style1) == os.path.abspath(styleslist[0])
    assert os.path.abspath(style2) == os.path.abspath(styleslist[1])


def test_iter() -> None:
    dirlist = [
        "testdata/styles/example_jblog/",
        "testdata/styles/example_jnet/",
    ]

    styleslist = StylesList(dirlist)
    styles = [style for style in styleslist]
    assert len(styles) == 2
