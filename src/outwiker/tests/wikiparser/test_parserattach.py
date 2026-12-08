"""Tests for the Attach: links of the wiki parser."""

import re
from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.fixture
def page(page_with_attachments: Callable[[list[str]], WikiPage]) -> WikiPage:
    """Wiki page with the attached files used by the attach tests."""
    return page_with_attachments(
        [
            "accept.png",
            "filename.tmp",
            "файл с пробелами.tmp",
            "картинка с пробелами.png",
            "image.webp",
            "image_01.JPG",
            "dir",
            "dir.xxx",
        ]
    )


def test_attach_simple(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_simple_single_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_simple_double_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_png_simple(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/accept\\.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_png_single_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/accept\\.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_png_double_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/accept.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_webp(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "image.webp"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/image.webp\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_in_link_simple(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f"бла-бла-бла \n[[Attach:{fname}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_in_link_single_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f"бла-бла-бла \n[[Attach:'{fname}']] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_in_link_double_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "filename.tmp"
    text = f'бла-бла-бла \n[[Attach:"{fname}"]] бла-бла-бла\nбла-бла-бла'
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_04(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "файл с пробелами.tmp"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_05(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "файл с пробелами.tmp"
    text = f"бла-бла-бла \n[[Attach:{fname}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_png_spaces(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "картинка с пробелами.png"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/картинка с пробелами.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_07(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f"бла-бла-бла \n[[Attach:{fname}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_08(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f"бла-бла-бла \n[[Attach:{fname} | Комментарий]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">Комментарий</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_09(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "файл с пробелами.tmp"
    text = f"бла-бла-бла \n[[Attach:{fname} | Комментарий]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">Комментарий</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_10(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "accept.png"
    text = f"бла-бла-бла \n[[Комментарий -> Attach:{fname}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">Комментарий</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_11(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "файл с пробелами.tmp"
    text = f"бла-бла-бла \n[[Комментарий -> Attach:{fname}]] бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">Комментарий</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_jpg(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "image_01.JPG"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/image_01.JPG\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_13(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "dir.xxx"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_folder(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "dir"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_forward_slash(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/application.py"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_forward_slash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/application.py"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_forward_slash_duoble_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/application.py"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_backslash(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "dir\\subdir\\subdir2\\application.py"
    fname_result = fname.replace("\\", "/")

    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname_result}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_backslash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir\\subdir\\subdir2\\application.py"
    fname_result = fname.replace("\\", "/")

    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname_result}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_in_folder_backslash_duoble_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir\\subdir\\subdir2\\application.py"
    fname_result = fname.replace("\\", "/")

    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname_result}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_image_subfolder_forward_slash(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/image.png"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_subfolder_forward_slash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/image.png"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_subfolder_forward_slash_double_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/image.png"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_subfolder_backslash(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "dir\\subdir\\subdir2\\image.png"
    text = f"бла-бла-бла \nAttach:{fname} бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_subfolder_backslash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir\\subdir\\subdir2\\image.png"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_subfolder_backslash_double_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir\\subdir\\subdir2\\image.png"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/image.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_file_with_spaces_in_folder_forward_slash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/файл с пробелами.tmp"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_file_with_spaces_in_folder_forward_slash_double_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/файл с пробелами.tmp"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    result = f'бла-бла-бла \n<a class="ow-wiki ow-link-attach ow-attach-file" href="__attach/{fname}">{fname}</a> бла-бла-бла\nбла-бла-бла'

    assert wiki_parser.toHtml(text) == result


def test_attach_image_with_spaces_subfolder_forward_slash_single_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/картинка с пробелами.png"
    text = f"бла-бла-бла \nAttach:'{fname}' бла-бла-бла\nбла-бла-бла"
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/картинка с пробелами.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_attach_image_with_spaces_subfolder_forward_slash_double_quotes(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir/subdir/subdir2/картинка с пробелами.png"
    text = f'бла-бла-бла \nAttach:"{fname}" бла-бла-бла\nбла-бла-бла'
    expected_regex = 'бла-бла-бла \n<img class="ow-image" src="__attach/dir/subdir/subdir2/картинка с пробелами.png\\?rnd=\\d+"/> бла-бла-бла\nбла-бла-бла'

    result = wiki_parser.toHtml(text)
    assert re.match(expected_regex, result) is not None


def test_file_not_found(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "invalid.inv"
    text = f"Attach:{fname}"
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result


def test_file_not_found_single_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "invalid.inv"
    text = f"Attach:'{fname}'"
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result


def test_file_not_found_double_quotes(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "invalid.inv"
    text = f'Attach:"{fname}"'
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result


def test_file_not_found_in_subdir(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "dir/subdir/subdir2/invalid.inv"
    text = f"Attach:{fname}"
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result


def test_file_not_found_in_subdir_backslash(
    wiki_parser: Parser, page: WikiPage
) -> None:
    fname = "dir\\subdir\\subdir2\\invalid.inv"
    text = f"Attach:{fname}"
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result


def test_image_not_found(wiki_parser: Parser, page: WikiPage) -> None:
    fname = "invalid.png"
    text = f"Attach:{fname}"
    result = f'<span class="ow-wiki ow-link-attach ow-attach-error">{fname}</span>'

    assert wiki_parser.toHtml(text) == result
