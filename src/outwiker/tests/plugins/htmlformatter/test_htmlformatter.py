"""Tests for the HtmlFormatter plugin."""

from outwiker.core.application import Application
from outwiker.core.htmlimproverfactory import HtmlImproverFactory
from outwiker.core.pluginsloader import PluginsLoader


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    """The only plugin from the directory is loaded."""
    assert len(plugin_loader) == 1


def test_factory(application: Application, plugin_loader: PluginsLoader) -> None:
    """The plugin registers the paragraph HTML improver."""
    from htmlformatter.paragraphimprover import ParagraphHtmlImprover

    factory = HtmlImproverFactory(application)

    assert type(factory["pimprover"]) == ParagraphHtmlImprover
