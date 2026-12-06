"""Tests for the wiki styles dialog."""

from collections.abc import Callable, Iterator

import pytest
import wx

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.pages.wiki.gui.styledialog import StyleDialog


@pytest.fixture
def make_dialog(
    application: Application, main_window: MainWindow
) -> Iterator[Callable[..., StyleDialog]]:
    """
    Factory creating the style dialogs with the given styles.

    The dialogs are destroyed after the test.
    """
    created: list[StyleDialog] = []
    example_html = '<div class="{css_class}">...</div>'

    def _make(styles: dict[str, str] | None = None) -> StyleDialog:
        dlg = StyleDialog(
            main_window, application, "", styles or {}, example_html, "div"
        )
        created.append(dlg)
        return dlg

    yield _make

    for dlg in created:
        dlg.Destroy()


def test_default(make_dialog: Callable[..., StyleDialog]):
    """The dialog without any settings produces the preview styles."""
    dlg = make_dialog()
    html = dlg.getHTML()

    assert dlg.getTextColor() is None
    assert dlg.getBackgroundColor() is None
    assert dlg.getCustomStyleName() is None
    assert dlg.getCustomCSS() is None

    assert '<div class="__outwiker_preview">' in html
    assert "div.__outwiker_preview" in html


def test_color(make_dialog: Callable[..., StyleDialog]):
    """The text color is added to the result HTML."""
    dlg = make_dialog()

    color = wx.Colour(10, 20, 30)
    dlg.setTextColor(color)

    html = dlg.getHTML()
    assert f"color: {color.GetAsString(wx.C2S_HTML_SYNTAX)};" in html
    assert dlg.getTextColor() == color


def test_color_disable(make_dialog: Callable[..., StyleDialog]):
    """The disabled text color is not added to the result HTML."""
    dlg = make_dialog()

    color = wx.Colour(10, 20, 30)
    dlg.setTextColor(color)
    dlg.enableTextColor(False)

    html = dlg.getHTML()
    assert "color: " not in html


def test_background_color(make_dialog: Callable[..., StyleDialog]):
    """The background color is added to the result HTML."""
    dlg = make_dialog()

    color = wx.Colour(10, 20, 30)
    dlg.setBackgroundColor(color)

    html = dlg.getHTML()
    assert f"background-color: {color.GetAsString(wx.C2S_HTML_SYNTAX)};" in html
    assert dlg.getBackgroundColor() == color


def test_background_color_disable(make_dialog: Callable[..., StyleDialog]):
    """The disabled background color is not added to the result HTML."""
    dlg = make_dialog()

    color = wx.Colour(10, 20, 30)
    dlg.setBackgroundColor(color)
    dlg.enableBackgroundColor(False)

    html = dlg.getHTML()
    assert "background-color:" not in html


def test_custom_css(make_dialog: Callable[..., StyleDialog]):
    """The custom CSS is added to the result HTML."""
    dlg = make_dialog()

    css = "font-weight: bold;"
    dlg.setCustomCSS(css)

    html = dlg.getHTML()
    assert css in html
    assert dlg.getCustomCSS() == css


def test_custom_css_disable(make_dialog: Callable[..., StyleDialog]):
    """The disabled custom CSS is not added to the result HTML."""
    dlg = make_dialog()

    css = "font-weight: bold;"
    dlg.setCustomCSS(css)
    dlg.enableCustomCSS(False)

    html = dlg.getHTML()
    assert css not in html


def test_custom_style_name(make_dialog: Callable[..., StyleDialog]):
    """The custom style from the styles dictionary is added to the result HTML."""
    styles = {"test": "div.test {}"}
    dlg = make_dialog(styles)

    dlg.setCustomStyleName("test")

    html = dlg.getHTML()
    assert styles["test"] in html
    assert dlg.getCustomStyleName() == "test"


def test_custom_style_name_disable(make_dialog: Callable[..., StyleDialog]):
    """The disabled custom style is not added to the result HTML."""
    styles = {"test": "div.test {}"}
    dlg = make_dialog(styles)

    dlg.setCustomStyleName("test")
    dlg.disableCustomStyleName()

    html = dlg.getHTML()
    assert styles["test"] not in html
