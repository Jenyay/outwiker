"""Tests for the HTML cache of the wiki page."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.style import Style
from outwiker.gui.guiconfig import HtmlRenderConfig
from outwiker.pages.wiki.emptycontent import EmptyContent
from outwiker.pages.wiki.htmlcache import HtmlCache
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

    wiki_config.thumbSizeOptions.value = WikiConfig.THUMB_SIZE_DEFAULT
    html_config.fontName.value = HtmlRenderConfig.FONT_NAME_DEFAULT

    yield html_config

    html_config.fontName.remove_option()
    wiki_config.thumbSizeOptions.remove_option()
    empty_content.option.remove_option()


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


def test_cache_1(
    application: Application, test_page: WikiPage, samplefiles_path: Path
) -> None:
    """The cache is valid while the content and the attachments are unchanged."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    # After generating the page once, if nothing changed, can cache
    cache.saveHash()
    assert cache.canReadFromCache()

    test_page.content = "бла-бла-бла"

    # Changed page content, cannot cache again
    assert not cache.canReadFromCache()

    cache.saveHash()

    assert cache.canReadFromCache()

    # Add a file
    attach = Attachment(test_page)
    attach.attach([str(samplefiles_path / "add.png")])

    assert not cache.canReadFromCache()
    cache.saveHash()

    assert cache.canReadFromCache()


def test_cache_rename(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid after the page is renamed."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    test_page.content = "бла-бла-бла"

    # Changed page content, cannot cache again
    assert not cache.canReadFromCache()
    cache.saveHash()

    assert cache.canReadFromCache()

    # Changed the title
    test_page.title = "Новый заголовок"

    assert not cache.canReadFromCache()
    cache.saveHash()

    assert cache.canReadFromCache()


def test_cache_empty(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The template of the empty content is used in the cache hash."""
    empty_content = EmptyContent(application.config)
    test_page.content = ""

    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)

    assert not cache.canReadFromCache()
    cache.saveHash()

    # Page is empty, the template for empty content changed
    empty_content.content = "1111"
    assert not cache.canReadFromCache()

    cache.saveHash()

    # Page content changed
    test_page.content = "Бла-бла-бла"
    assert not cache.canReadFromCache()

    cache.saveHash()

    assert cache.canReadFromCache()
    cache.saveHash()

    # Page template changed, but the page is no longer empty
    empty_content.content = "2222"
    assert cache.canReadFromCache()


def test_cache_subpages(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid after a new subpage is added."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    assert cache.canReadFromCache()

    # Add a new subpage
    WikiPageFactory().create(test_page, "Подстраница 1", [])
    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()


def test_cache_style(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid when the page style changes."""
    style = Style()

    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()

    example_style_dir = "testdata/styles/example_jblog/example_jblog"
    example_style_dir_2 = "testdata/styles/example_jnet/example_jnet"

    # Change page style
    style.setPageStyle(test_page, example_style_dir)

    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()

    # Change the style once more
    style.setPageStyle(test_page, example_style_dir_2)

    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()

    # Set default style
    style.setPageStyleDefault(test_page)

    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()


def test_cache_load_plugins_1(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid when a new plugin is loaded."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    # Loaded a plugin. Cache should not work
    application.plugins.load(["testdata/plugins/testempty1"])
    assert not cache.canReadFromCache()

    cache.saveHash()

    # Loaded another plugin
    application.plugins.load(["testdata/plugins/testempty2"])
    assert not cache.canReadFromCache()


def test_cache_load_plugins_2(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache does not depend on the order the plugins are loaded in."""
    application.plugins.clear()
    application.plugins.load(["testdata/plugins/testempty1"])
    application.plugins.load(["testdata/plugins/testempty2"])

    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    application.plugins.clear()

    assert not cache.canReadFromCache()

    # Reload plugins in different order
    application.plugins.load(["testdata/plugins/testempty2"])
    application.plugins.load(["testdata/plugins/testempty1"])

    assert len(application.plugins) == 2
    assert cache.canReadFromCache()
    application.plugins.clear()


def test_config_thumb_size_cache(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid when the default thumbnail size changes."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    application.config.set(
        WikiConfig.WIKI_SECTION,
        WikiConfig.THUMB_SIZE_PARAM,
        WikiConfig.THUMB_SIZE_DEFAULT + 100,
    )

    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()

    application.config.set(
        WikiConfig.WIKI_SECTION, WikiConfig.THUMB_SIZE_PARAM, "Бла-бла-бла"
    )
    assert not cache.canReadFromCache()

    cache.saveHash()
    application.config.set(
        WikiConfig.WIKI_SECTION,
        WikiConfig.THUMB_SIZE_PARAM,
        WikiConfig.THUMB_SIZE_DEFAULT,
    )
    assert cache.canReadFromCache()


def test_config_font_name_cache(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid when the default font name changes."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    application.config.set(
        HtmlRenderConfig.HTML_SECTION,
        HtmlRenderConfig.FONT_FACE_NAME_PARAM,
        "Бла-бла-бла",
    )

    assert not cache.canReadFromCache()

    cache.saveHash()
    assert cache.canReadFromCache()


def test_reset_hash_1(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The cache becomes invalid after the hash is reset."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)
    assert not cache.canReadFromCache()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    cache.resetHash()
    assert not cache.canReadFromCache()


def test_reset_hash_2(
    application: Application, test_page: WikiPage, default_config: HtmlRenderConfig
) -> None:
    """The hash can be reset before it is saved."""
    # Just created the page, cannot cache
    cache = HtmlCache(test_page, application)

    assert not cache.canReadFromCache()
    cache.resetHash()

    cache.saveHash()

    # After generating the page once, if nothing changed, can cache
    assert cache.canReadFromCache()

    cache.resetHash()
    assert not cache.canReadFromCache()
