"""Tests for the thumbnail creation by the %thumb% wiki command."""

import os
import re
from collections.abc import Callable, Iterator

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory
from outwiker.pages.wiki.wikiconfig import WikiConfig


@pytest.fixture
def wiki_page(
    page_with_attachments: Callable[[list[str]], WikiPage],
) -> WikiPage:
    """Wiki page with the images attached for the thumbnail tests."""
    return page_with_attachments(
        [
            "accept.png",
            "add.png",
            "anchor.png",
            "картинка с пробелами.png",
            "image.jpg",
            "image.jpeg",
            "image.png",
            "image.tif",
            "image.tiff",
            "image.gif",
            "image_01.JPG",
            "dir",
            "dir.png",
            "particle_01.PNG",
        ]
    )


@pytest.fixture
def parser(application: Application, wiki_page: WikiPage) -> Iterator[Parser]:
    """Wiki parser with the default thumbnail size."""
    config = WikiConfig(application.config)
    config.thumbSizeOptions.value = WikiConfig.THUMB_SIZE_DEFAULT

    yield ParserFactory().make(wiki_page, application)

    config.thumbSizeOptions.value = WikiConfig.THUMB_SIZE_DEFAULT


def test_thumb_simple(parser: Parser, wiki_page: WikiPage) -> None:
    text = "% width = 100 px % Attach:image.jpg %%"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.jpg")

    expected_regex = (
        '<a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a>'.format(
            path=path.replace("\\", "/")
        )
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_subdir_double_quotes(parser: Parser, wiki_page: WikiPage) -> None:
    text = '% width = 100 px % Attach:"dir/attach.png" %%'
    path = os.path.join("__attach", "__thumb", "dir", "th_width_100_attach.png")

    expected_regex = (
        '<a href="__attach/dir/attach.png"><img src="{path}\\?rnd=\\d+"/></a>'.format(
            path=path.replace("\\", "/")
        )
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(),
        "__thumb",
        "dir",
        "th_width_100_attach.png",
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_subdir_single_quotes(parser: Parser, wiki_page: WikiPage) -> None:
    text = "% width = 100 px % Attach:'dir/attach.png' %%"
    path = os.path.join("__attach", "__thumb", "dir", "th_width_100_attach.png")

    expected_regex = (
        '<a href="__attach/dir/attach.png"><img src="{path}\\?rnd=\\d+"/></a>'.format(
            path=path.replace("\\", "/")
        )
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(),
        "__thumb",
        "dir",
        "th_width_100_attach.png",
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_width_jpg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % width = 100 px % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.jpg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_width_jpg2(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb width = 100 px % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.jpg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_width_jpeg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % width = 100 px % Attach:image.jpeg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.jpeg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpeg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.jpeg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_width_gif(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % width = 100 px % Attach:image.gif %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.png")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.gif"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_width_png(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % width = 100 px % Attach:image.png %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_width_100_image.png")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.png"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_width_100_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_height_jpg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % height = 100 px % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_height_100_image.jpg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_height_100_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_height_jpg2(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb height = 100 px % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_height_100_image.jpg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_height_100_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_height_jpeg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % height = 100 px % Attach:image.jpeg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_height_100_image.jpeg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpeg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_height_100_image.jpeg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_height_gif(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % height = 100 px % Attach:image.gif %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_height_100_image.png")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.gif"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_height_100_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_height_png(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % height = 100 px % Attach:image.png %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_height_100_image.png")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.png"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_height_100_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_jpg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_250_image.jpg")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_maxsize_250_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_jpeg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb % Attach:image.jpeg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_250_image.jpeg")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpeg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_maxsize_250_image.jpeg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_png(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb % Attach:image.png %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_250_image.png")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.png"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_maxsize_250_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_capitalize_extension(parser: Parser, wiki_page: WikiPage) -> None:
    text = (
        "бла-бла-бла \nкхм % thumb % Attach:particle_01.PNG %% бла-бла-бла\nбла-бла-бла"
    )
    path = os.path.join("__attach", "__thumb", "th_maxsize_250_particle_01.PNG")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/particle_01.PNG"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(),
        "__thumb",
        "th_maxsize_250_particle_01.PNG",
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_gif(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % thumb % Attach:image.gif %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_250_image.png")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.gif"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_maxsize_250_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_max_size_jpg(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % maxsize = 300 % Attach:image.jpg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_300_image.jpg")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_maxsize_300_image.jpg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_max_size_jpg2(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % maxsize = 300 % Attach:image.jpeg %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_300_image.jpeg")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.jpeg"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_maxsize_300_image.jpeg"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_max_size_png(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % maxsize = 300 % Attach:image.png %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_300_image.png")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.png"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_maxsize_300_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_max_size_gif(parser: Parser, wiki_page: WikiPage) -> None:
    text = "бла-бла-бла \nкхм % maxsize = 300 % Attach:image.gif %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_300_image.png")
    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.gif"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb", "th_maxsize_300_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)


def test_thumb_gif_default_thumb(
    application: Application, parser: Parser, wiki_page: WikiPage
) -> None:
    WikiConfig(application.config).thumbSizeOptions.value = 333
    text = "бла-бла-бла \nкхм % thumb % Attach:image.gif %% бла-бла-бла\nбла-бла-бла"
    path = os.path.join("__attach", "__thumb", "th_maxsize_333_image.png")

    expected_regex = 'бла-бла-бла \nкхм <a href="__attach/image.gif"><img src="{path}\\?rnd=\\d+"/></a> бла-бла-бла\nбла-бла-бла'.format(
        path=path.replace("\\", "/")
    )

    result = parser.toHtml(text)

    thumb_path_full = os.path.join(
        Attachment(wiki_page).getAttachPath(), "__thumb/th_maxsize_333_image.png"
    )

    assert re.match(expected_regex, result) is not None
    assert os.path.exists(thumb_path_full)
