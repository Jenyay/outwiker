"""Tests for the (:attachlist:) wiki command."""

import os
from pathlib import Path

import outwiker.core.cssclasses as css
from outwiker.api.core.tree import WikiPage
from outwiker.core.attachment import Attachment
from outwiker.core.thumbnails import Thumbnails
from outwiker.pages.wiki.parser.commands.attachlist import (
    CSS_STYLES,
    AttachListCommand,
)
from outwiker.pages.wiki.parser.wikiparser import Parser

from .utils import get_styles_count


def _attach_files(page: WikiPage, samplefiles_path: Path, subdir: str = ".") -> None:
    """Attach the sample files to the page, optionally to the subdirectory."""
    file_names = [
        "image.jpg",
        "add.png",
        "anchor.png",
        "файл с пробелами.tmp",
        "dir",
        "for_sort",
    ]

    Attachment(page).attach([samplefiles_path / name for name in file_names], subdir)


def _check_items_order(result: str, items: list[str]) -> None:
    """Check that the items follow each other in the given order."""
    pos = -1
    for item in items:
        next_pos = result.find(item)
        assert next_pos != -1, item
        assert next_pos > pos, item
        pos = next_pos


def _create_link_to_file(subdir: str, fname: str, title: str) -> str:
    """HTML link to the attached file."""
    template = '<a class="ow-link-attach {css_class}" href="{link}">{title}</a>'
    link = str(Path("__attach") / subdir / fname).replace("\\", "/")
    return template.format(css_class=css.CSS_ATTACH_FILE, link=link, title=title)


def _create_link_to_dir(subdir: str, dirname: str, title: str) -> str:
    """HTML link to the attached directory."""
    template = '<a class="ow-link-attach {css_class}" href="{link}">{title}</a>'
    link = str(Path("__attach") / subdir / dirname).replace("\\", "/")
    return template.format(css_class=css.CSS_ATTACH_DIR, link=link, title=title)


def _create_items(
    subdir: str, expected_dirs: list[str], expected_files: list[str]
) -> list[str]:
    """Expected HTML links to the directories and files."""
    return [
        _create_link_to_dir(subdir, dirname, dirname) for dirname in expected_dirs
    ] + [_create_link_to_file(subdir, fname, fname) for fname in expected_files]


def test_сommand(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    cmd = AttachListCommand(wiki_parser)
    result = cmd.execute("", "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_styles(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    cmd = AttachListCommand(wiki_parser)
    cmd.execute("", "")
    assert get_styles_count(wiki_parser, CSS_STYLES) == 1


def test_subdir_double_quotes(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "test_subdir"
    _attach_files(single_wiki_page, samplefiles_path, subdir)
    cmd = AttachListCommand(wiki_parser)
    params = f'subdir="{subdir}"'
    result = cmd.execute(params, "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items(subdir, expected_dirs, expected_files)
    _check_items_order(result, items)


def test_subdir_single_quotes(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "test_subdir"
    _attach_files(single_wiki_page, samplefiles_path, subdir)
    cmd = AttachListCommand(wiki_parser)
    params = f"subdir='{subdir}'"
    result = cmd.execute(params, "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items(subdir, expected_dirs, expected_files)
    _check_items_order(result, items)


def test_subsubdir_forward_slashes(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir_1/subdir_2"
    _attach_files(single_wiki_page, samplefiles_path, subdir)
    cmd = AttachListCommand(wiki_parser)
    params = f'subdir="{subdir}"'
    result = cmd.execute(params, "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items(subdir, expected_dirs, expected_files)
    _check_items_order(result, items)


def test_subsubdir_back_slashes(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir_1\\subdir_2"
    _attach_files(single_wiki_page, samplefiles_path, subdir)
    cmd = AttachListCommand(wiki_parser)
    params = f'subdir="{subdir}"'
    result = cmd.execute(params, "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items(subdir, expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_no_params(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_ignore_thumbs(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    # Check that the __thumb directory is ignored
    thumb = Thumbnails(single_wiki_page)
    thumb.getThumbPath(True)

    text = "(:attachlist:)"
    result = wiki_parser.toHtml(text)

    assert "__thumb" not in result


def test_command_sort_by_name(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    cmd = AttachListCommand(wiki_parser)
    result = cmd.execute("sort=name", "")

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_by_name(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=name:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["dir", "for_sort"]
    expected_files = ["add.png", "anchor.png", "image.jpg", "файл с пробелами.tmp"]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_command_sort_descend_name(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    cmd = AttachListCommand(wiki_parser)
    result = cmd.execute("sort=descendname", "")

    expected_dirs = ["for_sort", "dir"]
    expected_files = [
        "файл с пробелами.tmp",
        "image.jpg",
        "anchor.png",
        "add.png",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_descend_name(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=descendname:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["for_sort", "dir"]
    expected_files = [
        "файл с пробелами.tmp",
        "image.jpg",
        "anchor.png",
        "add.png",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_by_ext(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=ext:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["dir", "for_sort"]
    expected_files = [
        "image.jpg",
        "add.png",
        "anchor.png",
        "файл с пробелами.tmp",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_descend_ext(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=descendext:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["for_sort", "dir"]
    expected_files = [
        "файл с пробелами.tmp",
        "anchor.png",
        "add.png",
        "image.jpg",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_by_size(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=size:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["dir", "for_sort"]
    expected_files = [
        "файл с пробелами.tmp",
        "anchor.png",
        "add.png",
        "image.jpg",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing__sort_descend_size(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    _attach_files(single_wiki_page, samplefiles_path)
    text = "(:attachlist sort=descendsize:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = ["for_sort", "dir"]
    expected_files = [
        "image.jpg",
        "add.png",
        "anchor.png",
        "файл с пробелами.tmp",
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_by_date(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    fullFilesPath = [samplefiles_path / "for_sort" / fname for fname in files]

    attach = Attachment(single_wiki_page)
    attach.attach(fullFilesPath)

    os.utime(attach.getFullPath(files[3]), (1000000000, 1000000000))
    os.utime(attach.getFullPath(files[0]), (1000000000, 1100000000))
    os.utime(attach.getFullPath(files[2]), (1000000000, 1200000000))
    os.utime(attach.getFullPath(files[6]), (1000000000, 1300000000))
    os.utime(attach.getFullPath(files[4]), (1000000000, 1400000000))
    os.utime(attach.getFullPath(files[5]), (1000000000, 1500000000))
    os.utime(attach.getFullPath(files[1]), (1000000000, 1600000000))

    text = "(:attachlist sort=date:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = []
    expected_files = [
        files[3],
        files[0],
        files[2],
        files[6],
        files[4],
        files[5],
        files[1],
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)


def test_parsing_sort_descend_date(
    wiki_parser: Parser, single_wiki_page: WikiPage, samplefiles_path: Path
) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    fullFilesPath = [samplefiles_path / "for_sort" / fname for fname in files]

    attach = Attachment(single_wiki_page)
    attach.attach(fullFilesPath)

    os.utime(attach.getFullPath(files[3]), (1000000000, 1000000000))
    os.utime(attach.getFullPath(files[0]), (1000000000, 1100000000))
    os.utime(attach.getFullPath(files[2]), (1000000000, 1200000000))
    os.utime(attach.getFullPath(files[6]), (1000000000, 1300000000))
    os.utime(attach.getFullPath(files[4]), (1000000000, 1400000000))
    os.utime(attach.getFullPath(files[5]), (1000000000, 1500000000))
    os.utime(attach.getFullPath(files[1]), (1000000000, 1600000000))

    text = "(:attachlist sort=descenddate:)"
    result = wiki_parser.toHtml(text)

    expected_dirs = []
    expected_files = [
        files[1],
        files[5],
        files[4],
        files[6],
        files[2],
        files[0],
        files[3],
    ]

    items = _create_items("", expected_dirs, expected_files)
    _check_items_order(result, items)
