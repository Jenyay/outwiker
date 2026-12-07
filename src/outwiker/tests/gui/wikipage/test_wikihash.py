"""Tests for the hash calculator used by the wiki page cache."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.style import Style
from outwiker.gui.guiconfig import HtmlRenderConfig
from outwiker.pages.wiki.emptycontent import EmptyContent
from outwiker.pages.wiki.hashcalculator import WikiHashCalculator
from outwiker.pages.wiki.wikiconfig import WikiConfig
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def default_config(application: Application) -> Iterator[HtmlRenderConfig]:
    """
    HTML render and wiki settings reset to the default values.

    The application is shared between the tests of the module, so every option
    changed by the tests is removed on teardown.
    """
    html_config = HtmlRenderConfig(application.config)
    wiki_config = WikiConfig(application.config)
    empty_content = EmptyContent(application.config)

    html_config.userStyle.value = ""
    wiki_config.thumbSizeOptions.value = WikiConfig.THUMB_SIZE_DEFAULT
    html_config.fontName.value = HtmlRenderConfig.FONT_NAME_DEFAULT

    yield html_config

    for option in (
        html_config.userStyle,
        html_config.fontName,
        html_config.fontSize,
        html_config.fontIsBold,
        html_config.fontIsItalic,
        wiki_config.thumbSizeOptions,
        empty_content.option,
    ):
        option.remove_option()


@pytest.fixture
def test_page(
    page_with_attachments: Callable[[list[str]], WikiPage],
) -> WikiPage:
    """Wiki page with the attached files and the wiki notation content."""
    page = page_with_attachments(["image.jpg", "dir"])

    page.content = """Бла-бла-бла
        %thumb maxsize=250%Attach:image.jpg%%
        Бла-бла-бла"""

    return page


@pytest.fixture(autouse=True)
def unloaded_plugins(application: Application) -> Iterator[None]:
    """The plugins loaded by the tests are unloaded on teardown."""
    yield
    application.plugins.clear()


def test_hash_1(
    application: Application, test_page: WikiPage, samplefiles_path: Path
) -> None:
    """The hash changes when the content or the attachments change."""
    # Page was just created, cannot use cache
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    test_page.content = "бла-бла-бла"
    hash2 = hash_calculator.getHash(test_page)

    assert hash_src != hash2

    # Add a file
    attach = Attachment(test_page)
    attach.attach([str(samplefiles_path / "add.png")])

    hash3 = hash_calculator.getHash(test_page)
    assert hash_src != hash3
    assert hash2 != hash3


def test_hash_2(application: Application, test_page: WikiPage) -> None:
    """The hash changes when the content changes."""
    # Page was just created, cannot use cache
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    test_page.content = "бла-бла-бла"
    hash2 = hash_calculator.getHash(test_page)

    assert hash_src != hash2


def test_hash_rename(application: Application, test_page: WikiPage) -> None:
    """The hash changes when the page title changes."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    test_page.title = "Новый заголовок"
    hash2 = hash_calculator.getHash(test_page)
    assert hash_src != hash2


def test_cache_empty(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The empty content template is used in the hash only for an empty page."""
    empty_content = EmptyContent(application.config)
    test_page.content = ""

    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    # Page is empty, template for empty content changed
    empty_content.content = "1111"
    hash2 = hash_calculator.getHash(test_page)
    assert hash_src != hash2

    # Page content changed
    test_page.content = "Бла-бла-бла"
    hash3 = hash_calculator.getHash(test_page)
    assert hash2 != hash3
    assert hash_src != hash3

    # Page template changed, but page is no longer empty
    empty_content.content = "2222"
    hash4 = hash_calculator.getHash(test_page)
    assert hash4 == hash3


def test_cache_subpages(application: Application, test_page: WikiPage) -> None:
    """The hash changes when a subpage is added or removed."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    # Add a new subpage
    WikiPageFactory().create(test_page, "Подстраница 1", [])
    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src

    # Remove the new page
    test_page["Подстраница 1"].remove()

    hash3 = hash_calculator.getHash(test_page)
    assert hash3 == hash_src


def test_cache_style(application: Application, test_page: WikiPage) -> None:
    """The hash changes when the page style changes."""
    style = Style()
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    example_style_dir = "testdata/styles/example_jblog/example_jblog"
    example_style_dir_2 = "testdata/styles/example_jnet/example_jnet"

    # Change page style
    style.setPageStyle(test_page, example_style_dir)
    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src

    # Change style again
    style.setPageStyle(test_page, example_style_dir_2)
    hash3 = hash_calculator.getHash(test_page)
    assert hash2 != hash3
    assert hash3 != hash_src


def test_cache_load_plugins_1(application: Application, test_page: WikiPage) -> None:
    """The hash changes when the list of the installed plugins changes."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    # Plugin loaded. Cache should not be used
    application.plugins.load(["testdata/plugins/testempty1"])
    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src

    # Load another plugin
    application.plugins.load(["testdata/plugins/testempty2"])
    hash3 = hash_calculator.getHash(test_page)
    assert hash3 != hash2
    assert hash3 != hash_src


def test_cache_load_plugins_2(application: Application, test_page: WikiPage) -> None:
    """The hash does not depend on the order the plugins are loaded in."""
    application.plugins.clear()
    application.plugins.load(["testdata/plugins/testempty1"])
    application.plugins.load(["testdata/plugins/testempty2"])

    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    application.plugins.clear()
    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src

    # Reload plugins in different order
    application.plugins.load(["testdata/plugins/testempty1"])
    application.plugins.load(["testdata/plugins/testempty2"])

    hash3 = hash_calculator.getHash(test_page)
    assert hash3 != hash2
    assert hash3 == hash_src

    application.plugins.clear()


def test_config_thumb_size_cache(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The hash changes when the default thumbnail size changes."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    application.config.set(
        WikiConfig.WIKI_SECTION,
        WikiConfig.THUMB_SIZE_PARAM,
        WikiConfig.THUMB_SIZE_DEFAULT + 100,
    )

    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src

    application.config.set(
        WikiConfig.WIKI_SECTION, WikiConfig.THUMB_SIZE_PARAM, "Бла-бла-бла"
    )

    hash3 = hash_calculator.getHash(test_page)
    assert hash3 != hash2
    assert hash3 == hash_src


def test_config_font_name_cache(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The hash changes when the default font name changes."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    application.config.set(
        HtmlRenderConfig.HTML_SECTION,
        HtmlRenderConfig.FONT_FACE_NAME_PARAM,
        "Бла-бла-бла",
    )

    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src


def test_config_user_style(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The hash changes when the user styles change."""
    hash_calculator = WikiHashCalculator(application)
    hash_src = hash_calculator.getHash(test_page)

    default_config.userStyle.value = (
        "p {background-color: maroon; /* Цвет фона под текстом параграфа */"
        " color: white; /* Цвет текста */ }"
    )

    hash2 = hash_calculator.getHash(test_page)
    assert hash2 != hash_src


def test_invalid_font_size(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """An invalid font size setting is handled correctly."""
    hash_calculator = WikiHashCalculator(application)
    hash_calculator.getHash(test_page)

    application.config.set(
        HtmlRenderConfig.HTML_SECTION,
        HtmlRenderConfig.FONT_SIZE_PARAM,
        "Бла-бла-бла",
    )

    hash_calculator.getHash(test_page)


def test_invalid_font_bold(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """An invalid font weight setting is handled correctly."""
    hash_calculator = WikiHashCalculator(application)
    hash_calculator.getHash(test_page)

    application.config.set(
        HtmlRenderConfig.HTML_SECTION,
        HtmlRenderConfig.FONT_BOLD_PARAM,
        "Бла-бла-бла",
    )

    hash_calculator.getHash(test_page)


def test_invalid_font_italic(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """An invalid font slant setting is handled correctly."""
    hash_calculator = WikiHashCalculator(application)
    hash_calculator.getHash(test_page)

    application.config.set(
        HtmlRenderConfig.HTML_SECTION,
        HtmlRenderConfig.FONT_ITALIC_PARAM,
        "Бла-бла-бла",
    )

    hash_calculator.getHash(test_page)
