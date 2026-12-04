from outwiker.core.attachment import Attachment
from outwiker.tests.utils import attach_files


def test_no_attaches_empty_query(single_text_page):
    query = ""
    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_empty_query(single_text_page):
    files = ["image.png", "add.png"]
    query = ""
    attach_files(single_text_page, files)

    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_invalid_query_space(single_text_page):
    files = ["image.png", "add.png"]
    query = "\n\t "
    attach_files(single_text_page, files)

    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_invalid_query_double_dots(single_text_page):
    files = ["image.png", "add.png"]
    query = "../*.*"
    attach_files(single_text_page, files)

    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_invalid_query_root_slash(single_text_page):
    files = ["image.png", "add.png"]
    query = "/*.*"
    attach_files(single_text_page, files)

    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_attach_not_exists(single_text_page):
    query = "*.*"

    attach = Attachment(single_text_page)
    result = attach.query(query)

    assert len(result) == 0


def test_select_all_root(single_text_page):
    files = ["image.png", "add.png"]
    query = "*.*"
    attach_files(single_text_page, files)
    expected = ["add.png", "image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_all_root_single_star(single_text_page):
    files = ["image.png", "add.png"]
    query = "*"
    attach_files(single_text_page, files)
    expected = ["add.png", "image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_by_extension(single_text_page):
    files = ["image.png", "add.png", "image.jpg"]
    query = "*.png"
    attach_files(single_text_page, files)
    expected = ["add.png", "image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_by_name(single_text_page):
    files = ["image.png", "add.png", "image.jpg"]
    query = "image.*"
    attach_files(single_text_page, files)
    expected = ["image.jpg", "image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_by_name_with_question_marks(single_text_page):
    files = ["image.png", "add.png", "image.jpg"]
    query = "ima??.*"
    attach_files(single_text_page, files)
    expected = ["image.jpg", "image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_by_name_with_star(single_text_page):
    files = ["image.png", "add.png", "image.jpg"]
    query = "ima*.png"
    attach_files(single_text_page, files)
    expected = ["image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_query_in_subdir(single_text_page):
    subdir = "subdir"
    files = ["image.png", "add.png", "image.jpg"]
    query = "subdir/*.png"
    attach_files(single_text_page, files, subdir)
    expected = ["subdir/add.png", "subdir/image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_all_in_subdir_single_star(single_text_page):
    subdir = "subdir"
    files = ["image.png", "add.png", "image.jpg"]
    query = "subdir/*"
    attach_files(single_text_page, files, subdir)
    expected = ["subdir/add.png", "subdir/image.jpg", "subdir/image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_all_in_subdir_double_star(single_text_page):
    subdir = "subdir"
    files = ["image.png", "add.png", "image.jpg"]
    query = "subdir/*.*"
    attach_files(single_text_page, files, subdir)
    expected = ["subdir/add.png", "subdir/image.jpg", "subdir/image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_all_with_subdir(single_text_page):
    subdir = "subdir/subdir2"
    files = ["image.png", "add.png", "image.jpg"]
    query = "**/*.*"
    attach_files(single_text_page, files, subdir)
    expected = [
        "subdir/subdir2/add.png",
        "subdir/subdir2/image.jpg",
        "subdir/subdir2/image.png",
    ]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected


def test_select_mask_with_subdir(single_text_page):
    subdir = "subdir/subdir2"
    files = ["image.png", "add.png", "image.jpg"]
    query = "**/*.png"
    attach_files(single_text_page, files, subdir)
    expected = ["subdir/subdir2/add.png", "subdir/subdir2/image.png"]

    attach = Attachment(single_text_page)
    result = sorted(attach.query(query))

    assert result == expected
