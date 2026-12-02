"""Tests for the variables dialog controller of the Snippets plugin."""

from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
import wx

from outwiker.api.core.tree import WikiPage, createNotesTree
from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture
def test_page(
    tmp_path: Path, ow_application: OutWikerApplication
) -> Iterator[WikiPage]:
    """Wiki page in the wiki opened in the application under test."""
    application = ow_application.application
    wikipath = tmp_path / "wiki"
    wikipath.mkdir()
    wikiroot = createNotesTree(wikipath)
    page = WikiPageFactory().create(wikiroot, "Страница 1", [])

    application.wikiroot = wikiroot

    yield page

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def controller(
    plugin_loader_gui: PluginsLoader, ow_application: OutWikerApplication
) -> Iterator[Any]:
    """Controller of the variables dialog of the plugin under test."""
    from snippets.gui.variablesdialog import VariablesDialogController

    dialog_controller = VariablesDialogController(ow_application.application)

    yield dialog_controller

    dialog_controller.destroy()


def test_empty(
    application: Application, controller: Any, test_page: WikiPage
) -> None:
    """The empty template produces the empty result."""
    application.selectedPage = test_page

    controller.ShowDialog("", "", "template")
    controller.FinishDialog()

    assert controller.GetResult() == ""


def test_simple(
    application: Application, controller: Any, test_page: WikiPage
) -> None:
    """The template without variables is returned unchanged."""
    application.selectedPage = test_page

    controller.ShowDialog("", "Шаблон", "template")
    controller.FinishDialog()

    assert controller.GetResult() == "Шаблон"


def test_global_var_title(
    application: Application, controller: Any, test_page: WikiPage
) -> None:
    """The __title variable is replaced with the page title."""
    application.selectedPage = test_page

    controller.ShowDialog("", "{{__title}}", "template")
    controller.FinishDialog()

    assert controller.GetResult() == "Страница 1"


def test_global_var_title_alias(
    application: Application, controller: Any, test_page: WikiPage
) -> None:
    """The __title variable is replaced with the page alias."""
    test_page.alias = "Псевдоним"
    application.selectedPage = test_page

    controller.ShowDialog("", "{{__title}}", "template")
    controller.FinishDialog()

    assert controller.GetResult() == "Псевдоним"


def test_page_none_01(application: Application, controller: Any) -> None:
    """The template without variables is processed without a selected page."""
    application.selectedPage = None

    controller.ShowDialog("", "Шаблон", "template")
    controller.FinishDialog()

    assert controller.GetResult() == "Шаблон"


def test_var_01(application: Application, controller: Any) -> None:
    """The value entered in the dialog is substituted into the template."""
    application.selectedPage = None

    controller.ShowDialog("", "Переменная = {{varname}}", "template")
    controller.dialog.setStringVariable("varname", "Абырвалг")

    # To process EVT_VAR_CHANGE event
    wx.GetApp().Yield()

    controller.FinishDialog()

    assert controller.GetResult() == "Переменная = Абырвалг"


def test_var_02(application: Application, controller: Any) -> None:
    """The values of the two variables are substituted into the template."""
    application.selectedPage = None

    controller.ShowDialog("", "Переменная = {{varname1}} = {{varname2}}", "template")

    controller.dialog.setStringVariable("varname1", "Абырвалг1")
    wx.GetApp().Yield()

    controller.dialog.setStringVariable("varname2", "Абырвалг2")
    wx.GetApp().Yield()

    controller.FinishDialog()

    assert controller.GetResult() == "Переменная = Абырвалг1 = Абырвалг2"


def test_wiki_command_01(application: Application, controller: Any) -> None:
    """The empty template is inserted as a wiki command."""
    application.selectedPage = None

    controller.ShowDialog("", "", "template")
    controller.dialog.wikiCommandChecked = True
    controller.FinishDialog()

    assert controller.GetResult() == '(:snip file="template":)(:snipend:)'


def test_wiki_command_02(application: Application, controller: Any) -> None:
    """The template without variables is inserted as a wiki command."""
    application.selectedPage = None

    controller.ShowDialog("", "", "template")
    controller.dialog.wikiCommandChecked = True
    controller.FinishDialog()

    assert controller.GetResult() == '(:snip file="template":)(:snipend:)'


def test_wiki_command_03(application: Application, controller: Any) -> None:
    """The path separators in the template name are replaced."""
    application.selectedPage = None

    controller.ShowDialog("", "", "snippets\\template")
    controller.dialog.wikiCommandChecked = True
    controller.FinishDialog()

    assert controller.GetResult() == '(:snip file="snippets/template":)(:snipend:)'


def test_wiki_command_04(application: Application, controller: Any) -> None:
    """The variable is inserted into the wiki command."""
    application.selectedPage = None

    controller.ShowDialog("", "{{varname}}", "template")
    controller.dialog.wikiCommandChecked = True

    controller.dialog.setStringVariable("varname", "Абырвалг")
    wx.GetApp().Yield()

    controller.FinishDialog()

    assert controller.GetResult() == (
        '(:snip file="template" varname="Абырвалг":)(:snipend:)'
    )


def test_wiki_command_05(application: Application, controller: Any) -> None:
    """The variables are sorted in the wiki command."""
    application.selectedPage = None

    controller.ShowDialog("", "{{aaa}} {{ccc}} {{x}} {{a}}", "template")
    controller.dialog.wikiCommandChecked = True

    controller.dialog.setStringVariable("aaa", "aaaaa")
    controller.dialog.setStringVariable("ccc", "ccccc")
    controller.dialog.setStringVariable("x", "xxxxx")
    controller.dialog.setStringVariable("a", "aaaaa")
    wx.GetApp().Yield()

    controller.FinishDialog()

    assert controller.GetResult() == (
        '(:snip file="template" a="aaaaa" aaa="aaaaa" ccc="ccccc" x="xxxxx":)'
        "(:snipend:)"
    )
