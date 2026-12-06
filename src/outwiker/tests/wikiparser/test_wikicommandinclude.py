"""Tests for the (:include:) wiki command."""

from collections.abc import Callable
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def page(page_with_attachments: Callable[[list[str]], WikiPage]) -> WikiPage:
    """Wiki page with the text and image files attached."""
    return page_with_attachments(
        [
            "text_utf8.txt",
            "text utf8.txt",
            "text_utf8.txt2",
            "filename.tmp",
            "текст_utf8.txt",
            "text_1251.txt",
            "html.txt",
            "html_1251.txt",
            "wiki.txt",
            "image.png",
            "image.jpg",
            "image.jpeg",
            "image.gif",
        ]
    )


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Parser:
    """Wiki parser of the page with the attached files."""
    return ParserFactory().make(page, application)


def test_utf8_simple(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_utf8.txt :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_utf8_single_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:'text_utf8.txt' :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_utf8_double_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:"text_utf8.txt" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_utf8_file_with_spaces_single_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:'text utf8.txt' :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_utf8_file_with_spaces_double_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:"text utf8.txt" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_unknown_params(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_utf8.txt param param1="www" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_extension_with_number(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_utf8.txt2:)"""

    result_right = """бла-бла-бла
Текст2 в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_extension_with_number_unknown_params(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_utf8.txt2 param param1="www":)"""

    result_right = """бла-бла-бла
Текст2 в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_nonlatin_file_name_unknown_params(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:текст_utf8.txt param param1="www":)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_nonlatin_file_name(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:текст_utf8.txt :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_encoding_cp1251(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_1251.txt encoding=cp1251 :)"""

    result_right = """бла-бла-бла
Это текст
в кодировке 1251"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_encoding_cp1251_attach_single_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:'text_1251.txt' encoding=cp1251 :)"""

    result_right = """бла-бла-бла
Это текст
в кодировке 1251"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_encoding_cp1251_attach_double_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:"text_1251.txt" encoding=cp1251 :)"""

    result_right = """бла-бла-бла
Это текст
в кодировке 1251"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_encoding_cp1251_encoding_double_quotes_spaces_around_equality(
    parser: Parser,
) -> None:
    text = """бла-бла-бла
(:include Attach:text_1251.txt encoding = "cp1251" :)"""

    result_right = """бла-бла-бла
Это текст
в кодировке 1251"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_encoding_cp1251_encoding_double_quotes(parser: Parser) -> None:
    text = """бла-бла-бла
(:include Attach:text_1251.txt encoding="cp1251" :)"""

    result_right = """бла-бла-бла
Это текст
в кодировке 1251"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_htmlescape_param(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:html.txt htmlescape:)"""

    result_right = """бла-бла-бла &lt;B&gt;Это текст с HTML-тегами&lt;/B&gt;"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_htmlescape__encoding_params(parser: Parser) -> None:
    text = (
        """бла-бла-бла (:include Attach:html_1251.txt htmlescape encoding="cp1251":)"""
    )

    result_right = """бла-бла-бла &lt;B&gt;Это текст с HTML-тегами&lt;/B&gt;"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_wikiparse_param(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:wiki.txt wikiparse:)"""

    result_right = """бла-бла-бла <b>Этот текст содержит вики-нотацию</b>"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_invalid_file_1(parser: Parser) -> None:
    text = """бла-бла-бла(:include Attach:text_utf8_1.txt :)"""

    result_right = """бла-бла-бла<div class="ow-wiki ow-wiki-include ow-error">Can't open file 'text_utf8_1.txt'</div>"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_invalid_file_2(parser: Parser) -> None:
    text = """бла-бла-бла(:include Attach:filename.tmp :)"""

    result_right = (
        """бла-бла-бла"""
        + """<div class="ow-wiki ow-wiki-include ow-error">Encoding error in file 'filename.tmp'</div>"""
    )

    result = parser.toHtml(text)
    assert result == result_right, result


def test_invalid_file_with_encoding(parser: Parser) -> None:
    text = """бла-бла-бла(:include Attach:filename.tmp encoding=base64 :)"""

    result_right = (
        """бла-бла-бла"""
        + """<div class="ow-wiki ow-wiki-include ow-error">Encoding error in file 'filename.tmp'</div>"""
    )

    result = parser.toHtml(text)
    assert result == result_right, result


def test_without_attach(parser: Parser) -> None:
    text = """бла-бла-бла (:include text_utf8.txt :) абырвалг"""

    result_right = """бла-бла-бла  абырвалг"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_subdir(parser: Parser, page: WikiPage, samplefiles_path: Path) -> None:
    subdir = "subdir"
    fname = "text utf8.txt"

    text = f"""бла-бла-бла
(:include Attach:"{subdir}/{fname}" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    attach_full_paths = [samplefiles_path / fname]
    attach = Attachment(page)
    attach.createSubdir(subdir)
    attach.attach(attach_full_paths, subdir)

    result = parser.toHtml(text)
    assert result == result_right, result


def test_subdir_with_spaces_forward_slash(
    parser: Parser, page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir with spaces"
    fname = "text utf8.txt"

    text = f"""бла-бла-бла
(:include Attach:"{subdir}/{fname}" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    attach_full_paths = [samplefiles_path / fname]
    attach = Attachment(page)
    attach.createSubdir(subdir)
    attach.attach(attach_full_paths, subdir)

    result = parser.toHtml(text)
    assert result == result_right, result


def test_subdir_with_spaces_back_slash(
    parser: Parser, page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir with spaces"
    fname = "text utf8.txt"

    text = f"""бла-бла-бла
(:include Attach:"{subdir}\\{fname}" :)"""

    result_right = """бла-бла-бла
Текст в 
кодировке UTF-8"""

    attach_full_paths = [samplefiles_path / fname]
    attach = Attachment(page)
    attach.createSubdir(subdir)
    attach.attach(attach_full_paths, subdir)

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_no_quotes_png(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:image.png:)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.png" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_no_quotes_jpg(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:image.jpg:)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.jpg" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_no_quotes_jpeg(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:image.jpeg:)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.jpeg" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_no_quotes_gif(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:image.gif:)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.gif" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_single_quotes_png(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:'image.png':)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.png" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_double_quotes_png(parser: Parser) -> None:
    text = """бла-бла-бла (:include Attach:"image.png":)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/image.png" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_subdir_forward_slash(
    parser: Parser, page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir"
    fname = Path(samplefiles_path, "image.png")
    attach = Attachment(page)
    attach.createSubdir(subdir)
    attach.attach([fname], subdir=subdir)

    text = """бла-бла-бла (:include Attach:"subdir/image.png":)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/subdir/image.png" />"""

    result = parser.toHtml(text)
    assert result == result_right, result


def test_images_subdir_back_slash(
    parser: Parser, page: WikiPage, samplefiles_path: Path
) -> None:
    subdir = "subdir"
    fname = Path(samplefiles_path, "image.png")
    attach = Attachment(page)
    attach.createSubdir(subdir)
    attach.attach([fname], subdir=subdir)

    text = """бла-бла-бла (:include Attach:"subdir\\image.png":)"""

    result_right = """бла-бла-бла <img class="ow-wiki ow-wiki-include ow-image" src="__attach/subdir/image.png" />"""

    result = parser.toHtml(text)
    assert result == result_right, result
