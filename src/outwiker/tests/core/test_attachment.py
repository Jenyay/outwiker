"""Tests for the Attachment class."""

import os
from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.defines import PAGE_ATTACH_DIR
from outwiker.core.exceptions import ReadonlyException
from outwiker.pages.text.textpage import TextPageFactory


class _AttachListChangedRecorder:
    """Counter of the attachment list changed events."""

    def __init__(self) -> None:
        self.count = 0
        self.sender = None

    def on_attach_list_changed(self, sender, params) -> None:
        self.count += 1
        self.sender = sender


@pytest.fixture
def page(application: Application, wikiroot: WikiDocument) -> Iterator[WikiPage]:
    """Page opened in the application."""
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    application.wikiroot = wikiroot

    yield page

    application.wikiroot = None


@pytest.fixture
def attach_files() -> list[str]:
    """Names of the sample files attached in the tests."""
    return ["accept.png", "add.png", "anchor.png", "файл с пробелами.tmp", "dir"]


@pytest.fixture
def full_files(samplefiles_path: Path, attach_files: list[str]) -> list[str]:
    """Full paths to the sample files attached in the tests."""
    return [str(samplefiles_path / fname) for fname in attach_files]


@pytest.fixture
def attach_events(application: Application) -> Iterator[_AttachListChangedRecorder]:
    """
    Counter of the attachment list changed events.

    The tests subscribe it at the moment they need it, the fixture only
    guarantees the unsubscription.
    """
    recorder = _AttachListChangedRecorder()

    yield recorder

    application.onAttachListChanged -= recorder.on_attach_list_changed


def test_attach_path_1(page: WikiPage) -> None:
    attach = Attachment(page)

    assert attach.getAttachPath() == os.path.join(page.path, PAGE_ATTACH_DIR)


def test_attach_path_2(page: WikiPage) -> None:
    attach = Attachment(page)

    # Get the attachment path without creating it
    path = attach.getAttachPath()
    # There are no attached files yet, so there is no directory
    assert not os.path.exists(path)


def test_attach_path_3(page: WikiPage) -> None:
    attach = Attachment(page)

    # Get the attachment path without creating it
    path = attach.getAttachPath(create=False)
    # There are no attached files yet, so there is no directory
    assert not os.path.exists(path)


def test_attach_path_4(page: WikiPage) -> None:
    attach = Attachment(page)

    # Get the attachment path and create it
    path = attach.getAttachPath(create=True)
    assert os.path.exists(path)


def test_event(
    application: Application,
    page: WikiPage,
    full_files: list[str],
    attach_events: _AttachListChangedRecorder,
) -> None:
    application.onAttachListChanged += attach_events.on_attach_list_changed

    attach = Attachment(page)

    # Attach files to the pages twice
    attach.attach(full_files[:2])

    assert attach_events.count == 1
    assert attach_events.sender == page

    attach.attach(full_files[2:])

    assert attach_events.count == 2
    assert attach_events.sender == page


def test_attach_full_1(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    assert len(attach.attachmentFull) == len(full_files)

    attach_basenames = [os.path.basename(path) for path in attach.attachmentFull]

    for path in full_files:
        assert os.path.basename(path) in attach_basenames, path

    for path in attach.attachmentFull:
        assert os.path.exists(path)


def test_attach_full_2(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach2 = Attachment(page)

    attach.attach(full_files)

    assert attach != attach2
    assert len(attach2.attachmentFull) == len(full_files)

    attach_basenames = [os.path.basename(path) for path in attach2.attachmentFull]

    for path in full_files:
        assert os.path.basename(path) in attach_basenames, path


def test_attach_full_3(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    attach2 = Attachment(page)
    assert attach != attach2
    assert len(attach2.attachmentFull) == len(full_files)

    attach_basenames = [os.path.basename(path) for path in attach2.attachmentFull]

    for path in full_files:
        assert os.path.basename(path) in attach_basenames, path


def test_attach_subfolder_1(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    attach_basenames = [os.path.basename(path) for path in attach.getAttachFull("dir")]

    expected_files = ["subdir", "attach.png", "dir.xxx"]
    for fname in expected_files:
        assert fname in attach_basenames


def test_attach_subfolder_2(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    attach_basenames = [
        os.path.basename(path) for path in attach.getAttachFull("dir/subdir/subdir2/")
    ]

    expected_files = [
        "image.png",
        "картинка с пробелами.png",
        "application.py",
        "файл с пробелами.tmp",
    ]
    for fname in expected_files:
        assert fname in attach_basenames


def test_attach_basename(
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    assert len(attach.getAttachRelative()) == len(attach_files)

    attach_basenames = attach.getAttachRelative()

    for fname in attach_files:
        assert fname in attach_basenames, fname


def test_remove_attaches_event(
    application: Application,
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
    attach_events: _AttachListChangedRecorder,
) -> None:
    attach = Attachment(page)

    attach.attach(full_files)

    # The original test subscribed to the event after the files were attached
    application.onAttachListChanged += attach_events.on_attach_list_changed

    attach.removeAttach([attach_files[0]])

    assert len(attach.attachmentFull) == len(full_files) - 1
    assert attach_events.count == 1
    assert attach_events.sender == page

    attach.removeAttach([attach_files[1], attach_files[2]])

    assert len(attach.attachmentFull) == len(full_files) - 3
    assert attach_events.count == 2
    assert attach_events.sender == page


def test_remove_attaches_1(
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
) -> None:
    attach = Attachment(page)

    attach.attach(full_files)

    attach.removeAttach([attach_files[0]])

    assert len(attach.attachmentFull) == len(full_files[1:])

    attach_basenames = [os.path.basename(path) for path in attach.attachmentFull]

    for path in full_files[1:]:
        assert os.path.basename(path) in attach_basenames, path

    for path in attach.attachmentFull:
        assert os.path.exists(path)


def test_remove_attaches_2(
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
) -> None:
    attach = Attachment(page)
    attach2 = Attachment(page)

    attach.attach(full_files)

    attach.removeAttach([attach_files[0]])

    assert len(attach2.attachmentFull) == len(full_files[1:])

    attach_basenames = [os.path.basename(path) for path in attach2.attachmentFull]

    for path in full_files[1:]:
        assert os.path.basename(path) in attach_basenames, path


def test_remove_attaches_3(
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
) -> None:
    attach = Attachment(page)
    attach2 = Attachment(page)

    attach.attach(full_files)

    attach2.removeAttach([attach_files[0]])

    assert len(attach.attachmentFull) == len(full_files[1:])
    assert len(attach2.attachmentFull) == len(full_files[1:])

    attach_basenames = [os.path.basename(path) for path in attach.attachmentFull]

    for path in full_files[1:]:
        assert os.path.basename(path) in attach_basenames, path


def test_remove_attach_dir_1(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)

    attach.attach(full_files)

    attach.removeAttach(["dir"])

    assert len(attach.attachmentFull) == len(full_files[1:])


def test_invalid_remove_attaches(page: WikiPage) -> None:
    """Attempt to remove a nonexistent attachment."""
    attach = Attachment(page)
    files = ["accept_111.png", "add.png_111", "anchor.png_111"]

    with pytest.raises(IOError):
        attach.removeAttach(files)

    with pytest.raises(IOError):
        attach.removeAttach(["dir_111"])


def test_sort_by_name(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)

    attach2 = Attachment(page)
    files_list = [os.path.basename(fname) for fname in attach2.attachmentFull]
    files_list.sort(key=str.lower)

    assert files_list[0] == "add.png"
    assert files_list[1] == "add.png2"
    assert files_list[2] == "Anchor.png"
    assert files_list[3] == "filename"
    assert files_list[4] == "image.png"
    assert files_list[5] == "image2.png"
    assert files_list[6] == "файл с пробелами.tmp"


def test_sort_by_ext(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)

    attach2 = Attachment(page)
    files_list = [os.path.basename(fname) for fname in attach2.attachmentFull]
    files_list.sort(key=Attachment.sortByExt)

    assert files_list[0] == "filename"
    assert files_list[1] == "add.png"
    assert files_list[2] == "Anchor.png"
    assert files_list[3] == "image.png"
    assert files_list[4] == "image2.png"
    assert files_list[5] == "add.png2"
    assert files_list[6] == "файл с пробелами.tmp"


def test_sort_by_date(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)

    files_list = attach.attachmentFull
    files_list.sort(key=str.lower)

    os.utime(files_list[3], (1000000000, 1000000000))
    os.utime(files_list[0], (1000000000, 1100000000))
    os.utime(files_list[2], (1000000000, 1200000000))
    os.utime(files_list[6], (1000000000, 1300000000))
    os.utime(files_list[4], (1000000000, 1400000000))
    os.utime(files_list[5], (1000000000, 1500000000))
    os.utime(files_list[1], (1000000000, 1600000000))

    Attachment(page)
    files_list2 = attach.attachmentFull
    files_list2.sort(key=Attachment.sortByDate)

    for n in range(1, len(files)):
        assert os.stat(files_list2[n - 1]).st_mtime <= os.stat(files_list2[n]).st_mtime


def test_sort_by_date_relative(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)

    files_list = attach.attachmentFull
    files_list.sort(key=str.lower)

    os.utime(files_list[3], (1000000000, 1000000000))
    os.utime(files_list[0], (1000000000, 1100000000))
    os.utime(files_list[2], (1000000000, 1200000000))
    os.utime(files_list[6], (1000000000, 1300000000))
    os.utime(files_list[4], (1000000000, 1400000000))
    os.utime(files_list[5], (1000000000, 1500000000))
    os.utime(files_list[1], (1000000000, 1600000000))

    attach2 = Attachment(page)
    files_list2 = attach.getAttachRelative()
    files_list2.sort(key=attach2.sortByDateRelative)

    for n in range(1, len(files)):
        assert (
            os.stat(attach2.getFullPath(files_list2[n - 1])).st_mtime
            <= os.stat(attach2.getFullPath(files_list2[n])).st_mtime
        )


def test_sort_by_size(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)
    attach.attach([str(samplefiles_path / "dir")])

    attach2 = Attachment(page)
    files_list = attach2.attachmentFull
    files_list.sort(key=Attachment.sortBySize)

    for n in range(1, len(files_list)):
        assert os.stat(files_list[n - 1]).st_size <= os.stat(files_list[n]).st_size


def test_sort_by_size_relative(page: WikiPage, samplefiles_path: Path) -> None:
    files = [
        "add.png",
        "Anchor.png",
        "image2.png",
        "image.png",
        "add.png2",
        "файл с пробелами.tmp",
        "filename",
    ]

    full_files = [str(samplefiles_path / "for_sort" / fname) for fname in files]

    attach = Attachment(page)
    attach.attach(full_files)
    attach.attach([str(samplefiles_path / "dir")])

    attach2 = Attachment(page)
    files_list = attach2.getAttachRelative()
    files_list.sort(key=attach2.sortBySizeRelative)

    for n in range(1, len(files_list)):
        assert (
            os.stat(attach2.getFullPath(files_list[n - 1])).st_size
            <= os.stat(attach2.getFullPath(files_list[n])).st_size
        )


def test_get_full_path_1(page: WikiPage) -> None:
    attach = Attachment(page)
    fname = "Имя файла.ext"

    path_full = attach.getFullPath(fname, create=False)
    path_right = os.path.join(attach.getAttachPath(), fname)

    assert not os.path.exists(attach.getAttachPath())
    assert path_full == path_right


def test_get_full_path_2(page: WikiPage) -> None:
    attach = Attachment(page)
    fname = "Имя файла.ext"

    path_full = attach.getFullPath(fname)
    path_right = os.path.join(attach.getAttachPath(), fname)

    assert not os.path.exists(attach.getAttachPath())
    assert path_full == path_right


def test_get_full_path_3(page: WikiPage) -> None:
    attach = Attachment(page)
    fname = "Имя файла.ext"

    path_full = attach.getFullPath(fname, create=True)
    path_right = os.path.join(attach.getAttachPath(), fname)

    assert os.path.exists(attach.getAttachPath())
    assert path_full == path_right


def test_get_attach_relative_1(
    page: WikiPage,
    attach_files: list[str],
    full_files: list[str],
) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    attach_right = set(attach_files)

    attach_names = set(attach.getAttachRelative())
    assert attach_right == attach_names


def test_get_attach_relative_2(page: WikiPage) -> None:
    attach = Attachment(page)
    attach_right = set()

    attach_names = set(attach.getAttachRelative())
    assert attach_right == attach_names


def test_get_attach_relative_3(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    attach_right = {"attach.png", "dir.xxx", "subdir"}

    attach_names = set(attach.getAttachRelative("dir"))
    assert attach_right == attach_names


def test_get_attach_relative_4(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    with pytest.raises(OSError):
        attach.getAttachRelative("invaliddir")


def test_attach_subdir(
    page: WikiPage, full_files: list[str], samplefiles_path: Path
) -> None:
    subdir = "dir/subdir/subdir2/"
    attach = Attachment(page)
    attach.attach(full_files)

    assert len(attach.getAttachFull(subdir)) == 4

    new_file = str(samplefiles_path / "dir.png")
    attach.attach([new_file], subdir)

    assert len(attach.getAttachFull(subdir)) == 5


def test_attach_new_subdir(page: WikiPage, samplefiles_path: Path) -> None:
    subdir = "new_subdir"
    attach = Attachment(page)

    new_file = str(samplefiles_path / "dir.png")
    attach.attach([new_file], subdir=subdir)
    assert Path(attach.getAttachPath(), subdir).exists()


def test_fix_subdir_root_not_exists(page: WikiPage) -> None:
    attach = Attachment(page)
    expected = None

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(
        attach.getAttachPath(create=False), page.currentAttachSubdir
    )

    assert result == expected
    assert not os.path.exists(current_path)
    assert page.currentAttachSubdir == ""


def test_fix_subdir_root_not_exists_subdir(page: WikiPage) -> None:
    subdir = "invalid"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    expected = None

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(
        attach.getAttachPath(create=False), page.currentAttachSubdir
    )

    assert result == expected
    assert not os.path.exists(current_path)
    assert page.currentAttachSubdir == ""


def test_fix_subdir_01(page: WikiPage) -> None:
    subdir = "invalid"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    expected = attach.getAttachPath(create=True)

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(
        attach.getAttachPath(create=False), page.currentAttachSubdir
    )

    assert os.path.samefile(result, expected)
    assert os.path.exists(current_path)
    assert page.currentAttachSubdir == ""


def test_fix_sub_subdir_1(page: WikiPage) -> None:
    subdir = "sub1/sub2"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    expected = attach.getAttachPath(create=True)

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(
        attach.getAttachPath(create=False), page.currentAttachSubdir
    )

    assert os.path.samefile(result, expected)
    assert os.path.exists(current_path)
    assert page.currentAttachSubdir == ""


def test_fix_sub_subdir_2(page: WikiPage) -> None:
    subdir = "sub1/sub2"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    root = attach.getAttachPath(create=True)

    expected = os.path.join(root, "sub1")
    os.mkdir(expected)

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(attach.getAttachPath(create=False), "sub1")

    assert os.path.samefile(result, expected)
    assert os.path.exists(current_path)
    assert page.currentAttachSubdir == "sub1"


def test_fix_sub_subdir_3_ok(page: WikiPage) -> None:
    subdir = "sub1/sub2"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    root = attach.getAttachPath(create=True)

    expected = os.path.join(root, subdir)
    os.makedirs(expected)

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(attach.getAttachPath(create=False), subdir)

    assert os.path.samefile(result, expected)
    assert os.path.exists(current_path)
    assert page.currentAttachSubdir == subdir


def test_fix_sub_subdir_4(page: WikiPage) -> None:
    subdir = "sub1/sub2/sub3"
    page.currentAttachSubdir = subdir

    attach = Attachment(page)
    root = attach.getAttachPath(create=True)

    expected = os.path.join(root, "sub1/sub2")
    os.makedirs(expected)

    result = attach.fixCurrentSubdir()
    current_path = os.path.join(attach.getAttachPath(create=False), "sub1/sub2")

    assert os.path.samefile(result, expected)
    assert os.path.exists(current_path)
    assert page.currentAttachSubdir == "sub1/sub2"


def test_create_subdir_simple(page: WikiPage) -> None:
    subdir = "subdir"
    attach = Attachment(page)

    result = Path(attach.createSubdir(subdir)).resolve()
    path_expected = Path(attach.getAttachPath(create=False), subdir).resolve()

    assert result == path_expected
    assert path_expected.exists()
    assert path_expected.is_dir()


def test_create_nested_dir(page: WikiPage) -> None:
    subdir = Path("subdir1", "subdir2")
    attach = Attachment(page)

    result = Path(attach.createSubdir(subdir)).resolve()
    path_expected = Path(attach.getAttachPath(create=False), subdir).resolve()

    assert result == path_expected
    assert path_expected.exists()
    assert path_expected.is_dir()


def test_create_subdir(page: WikiPage) -> None:
    subdir1 = "subdir1"
    subdir2 = Path(subdir1, "subdir2")

    attach = Attachment(page)

    attach.createSubdir(subdir1)
    result = Path(attach.createSubdir(subdir2)).resolve()
    path_expected = Path(attach.getAttachPath(create=False), subdir2).resolve()

    assert result == path_expected
    assert path_expected.exists()
    assert path_expected.is_dir()


def test_create_subdir_readonly(page: WikiPage) -> None:
    subdir = "subdir"
    page.readonly = True
    attach = Attachment(page)

    with pytest.raises(ReadonlyException):
        attach.createSubdir(subdir)


def test_create_subdir_with_parent_path_01(page: WikiPage) -> None:
    subdir = "../subdir"
    attach = Attachment(page)

    with pytest.raises(OSError):
        attach.createSubdir(subdir)


def test_create_subdir_with_parent_path_02(page: WikiPage) -> None:
    subdir = ".."
    attach = Attachment(page)

    with pytest.raises(OSError):
        attach.createSubdir(subdir)


def test_attach_exists(page: WikiPage, full_files: list[str]) -> None:
    attach = Attachment(page)
    attach.attach(full_files)

    assert attach.exists("accept.png")
    assert not attach.exists("invalid.png")

    assert attach.exists("attach.png", subdir="dir")
    assert not attach.exists("invalid.png", subdir="dir")

    assert attach.exists("dir/attach.png")
    assert not attach.exists("dir/invalid.png")
