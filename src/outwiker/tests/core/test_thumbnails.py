"""Tests for the Thumbnails class."""

import os
from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.attachment import Attachment
from outwiker.core.thumbnails import Thumbnails
from outwiker.pages.wiki.parser.wikiparser import Parser


@pytest.fixture
def page(page_with_attachments: Callable[[list[str]], WikiPage]) -> WikiPage:
    """Wiki page with the attached accept.png file."""
    return page_with_attachments(["accept.png"])


def test_thumbnails_1(wiki_parser: Parser) -> None:
    thumb = Thumbnails(wiki_parser.page)
    thumb_dir = thumb.getThumbPath(create=False)

    assert thumb_dir == os.path.join(
        Attachment(wiki_parser.page).getAttachPath(), Thumbnails.thumbDir
    ), thumb_dir


def test_thumbnails_2(wiki_parser: Parser) -> None:
    thumb = Thumbnails(wiki_parser.page)
    thumb_dir = thumb.getThumbPath(create=False)

    assert not os.path.exists(thumb_dir)


def test_thumbnails_3(wiki_parser: Parser) -> None:
    thumb = Thumbnails(wiki_parser.page)
    thumb_dir = thumb.getThumbPath(create=True)

    assert os.path.exists(thumb_dir)


def test_thumbnails_clear_1(wiki_parser: Parser) -> None:
    thumb = Thumbnails(wiki_parser.page)
    thumb.clearDir()

    assert not os.path.exists(thumb.getThumbPath(create=False))


def test_thumbnails_1_attach(wiki_parser: Parser, page: WikiPage) -> None:
    thumb = Thumbnails(page)
    thumb_dir = thumb.getThumbPath(create=False)

    assert thumb_dir == os.path.join(
        Attachment(page).getAttachPath(), Thumbnails.thumbDir
    ), thumb_dir


def test_thumbnails_2_attach(wiki_parser: Parser, page: WikiPage) -> None:
    thumb = Thumbnails(page)
    thumb_dir = thumb.getThumbPath(create=False)

    assert not os.path.exists(thumb_dir)


def test_thumbnails_3_attach(wiki_parser: Parser, page: WikiPage) -> None:
    thumb = Thumbnails(page)
    thumb_dir = thumb.getThumbPath(create=True)

    assert os.path.exists(thumb_dir)


def test_thumbnails_clear_1_attach(wiki_parser: Parser, page: WikiPage) -> None:
    thumb = Thumbnails(page)
    thumb.clearDir()

    assert not os.path.exists(thumb.getThumbPath(create=False))
