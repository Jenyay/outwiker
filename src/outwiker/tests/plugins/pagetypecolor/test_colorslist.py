"""Tests for the list of the page type colors of the PageTypeColor plugin."""

from collections.abc import Iterator

import pytest

from outwiker.core.application import Application
from outwiker.core.config import StringOption
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture(autouse=True)
def clear_config(
    application: Application, plugin_loader: PluginsLoader
) -> Iterator[None]:
    """PageTypeColor config section removed before and after the test."""
    from pagetypecolor.config import PageTypeColorConfig

    application.config.remove_section(PageTypeColorConfig.SECTION)

    yield

    application.config.remove_section(PageTypeColorConfig.SECTION)


def _load_markdown_plugin(loader: PluginsLoader) -> None:
    """Load the Markdown plugin together with the PageTypeColor plugin."""
    loader.clear()
    loader.load(["plugins/pagetypecolor", "plugins/markdown"])


def test_empty(application: Application) -> None:
    """The colors list is empty until it is loaded."""
    from pagetypecolor.colorslist import ColorsList
    from pagetypecolor.config import PageTypeColorConfig

    pagetype = "wiki"

    colorslist = ColorsList(application)

    color_param = StringOption(
        application.config, PageTypeColorConfig.SECTION, pagetype, None
    )

    assert color_param.value is None
    assert list(colorslist.getPageTypes()) == []


def test_init(application: Application) -> None:
    """The colors of the built-in page types are loaded."""
    from pagetypecolor.colorslist import ColorsList

    colorslist = ColorsList(application)
    colorslist.load()

    pageTypeList = colorslist.getPageTypes()

    assert "wiki" in pageTypeList
    assert "html" in pageTypeList
    assert "text" in pageTypeList
    assert "search" in pageTypeList


def test_init_markdown(application: Application, plugin_loader: PluginsLoader) -> None:
    """The Markdown page type is loaded together with the plugin."""
    _load_markdown_plugin(plugin_loader)

    from pagetypecolor.colorslist import ColorsList

    colorslist = ColorsList(application)
    colorslist.load()

    pageTypeList = colorslist.getPageTypes()

    assert "markdown" in pageTypeList


def test_init_markdown_config(
    application: Application, plugin_loader: PluginsLoader
) -> None:
    """The color of the Markdown page type is stored in the config."""
    pagetype = "markdown"
    _load_markdown_plugin(plugin_loader)

    from pagetypecolor.colorslist import ColorsList
    from pagetypecolor.config import PageTypeColorConfig

    colorslist = ColorsList(application)
    colorslist.load()

    color_param = StringOption(
        application.config, PageTypeColorConfig.SECTION, pagetype, None
    )

    assert color_param.value is not None


def test_set_color_manual(application: Application) -> None:
    """The color set in the config manually is used."""
    from pagetypecolor.colorslist import ColorsList
    from pagetypecolor.config import PageTypeColorConfig

    color = "#AABBCC"
    pagetype = "wiki"

    color_param = StringOption(
        application.config, PageTypeColorConfig.SECTION, pagetype, None
    )
    color_param.value = color

    colorslist = ColorsList(application)
    colorslist.load()

    assert colorslist.getColor(pagetype) == color


def test_set_color_01(application: Application) -> None:
    """The color set after loading is returned for the page type."""
    from pagetypecolor.colorslist import ColorsList

    color = "#AABBCC"
    pagetype = "wiki"

    colorslist = ColorsList(application)
    colorslist.load()
    colorslist.setColor(pagetype, color)

    assert colorslist.getColor(pagetype) == color


def test_set_color_02(application: Application) -> None:
    """The color set without loading is returned for the page type."""
    from pagetypecolor.colorslist import ColorsList

    color = "#AABBCC"
    pagetype = "wiki"

    colorslist = ColorsList(application)
    colorslist.setColor(pagetype, color)

    assert colorslist.getColor(pagetype) == color


def test_set_color_03(application: Application) -> None:
    """The color set by one list is loaded by another one."""
    from pagetypecolor.colorslist import ColorsList

    color = "#AABBCC"
    pagetype = "wiki"

    colorslist = ColorsList(application)
    colorslist.setColor(pagetype, color)

    colorslist_new = ColorsList(application)
    colorslist_new.load()

    assert colorslist_new.getColor(pagetype) == color


def test_markdown_default(
    application: Application, plugin_loader: PluginsLoader
) -> None:
    """The Markdown page type gets a color different from the default one."""
    _load_markdown_plugin(plugin_loader)

    from pagetypecolor.colorslist import ColorsList

    pagetype = "markdown"

    colorslist = ColorsList(application)
    colorslist.load()
    color_param = colorslist.getColor(pagetype)

    assert color_param is not None
    assert color_param != "white"
