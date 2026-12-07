"""Tests for the creator of the wiki links."""

from collections.abc import Iterator

import pytest

from outwiker.core.application import Application
from outwiker.pages.wiki.linkcreator import LinkCreator
from outwiker.pages.wiki.wikiconfig import WikiConfig


@pytest.fixture
def wiki_config(application: Application) -> Iterator[WikiConfig]:
    """
    Wiki config with the first link style.

    The application is shared between the tests of the module, so the link
    style option is removed on teardown.
    """
    config = WikiConfig(application.config)
    config.linkStyleOptions.value = 0

    yield config

    config.linkStyleOptions.remove_option()


def test_create_style_0(wiki_config: WikiConfig) -> None:
    """The link and the comment are joined with an arrow."""
    comment = "Бла-бла-бла"
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Бла-бла-бла -> Ссылко бла-бла-бла]]"


def test_create_style_1(wiki_config: WikiConfig) -> None:
    """The second link style joins the link and the comment with a pipe."""
    wiki_config.linkStyleOptions.value = 1
    comment = "Бла-бла-бла"
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла | Бла-бла-бла]]"


def test_create_style_invalid(wiki_config: WikiConfig) -> None:
    """An unknown link style is handled as the first one."""
    wiki_config.linkStyleOptions.value = 100
    comment = "Бла-бла-бла"
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Бла-бла-бла -> Ссылко бла-бла-бла]]"


def test_empty_comment_0(wiki_config: WikiConfig) -> None:
    """The compact style is used for an empty comment."""
    comment = ""
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_empty_comment_1(wiki_config: WikiConfig) -> None:
    """The compact style is used for an empty comment with the second style."""
    wiki_config.linkStyleOptions.value = 1
    comment = ""
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_link_comment_0(wiki_config: WikiConfig) -> None:
    """The compact style is used when the comment repeats the link."""
    comment = "Ссылко бла-бла-бла"
    link = comment

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_link_comment_1(wiki_config: WikiConfig) -> None:
    """The comment repeating the link gives the compact style for style 1."""
    wiki_config.linkStyleOptions.value = 1
    comment = "Ссылко бла-бла-бла"
    link = comment

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_link_comment_invalid(wiki_config: WikiConfig) -> None:
    """The comment repeating the link gives the compact style for any style."""
    wiki_config.linkStyleOptions.value = 100
    comment = "Ссылко бла-бла-бла"
    link = comment

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_empty_comment_strip_0(wiki_config: WikiConfig) -> None:
    """The comment with the white spaces only is handled as empty."""
    comment = "  "
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_empty_comment_strip_1(wiki_config: WikiConfig) -> None:
    """The comment with the white spaces only is empty for the second style."""
    wiki_config.linkStyleOptions.value = 1
    comment = "   "
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_link_comment_strip_0(wiki_config: WikiConfig) -> None:
    """The comment equal to the link up to the white spaces is not used."""
    comment = "   Ссылко бла-бла-бла     "
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"


def test_link_comment_strip_1(wiki_config: WikiConfig) -> None:
    """The stripped comment equal to the link is not used for style 1."""
    wiki_config.linkStyleOptions.value = 1
    comment = "   Ссылко бла-бла-бла     "
    link = "Ссылко бла-бла-бла"

    creator = LinkCreator(wiki_config)
    text = creator.create(link, comment)

    assert text == "[[Ссылко бла-бла-бла]]"
