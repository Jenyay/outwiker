"""Tests for the Snippets plugin parser."""

import os
from datetime import datetime
from typing import Any

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(scope="module")
def snippet_parser_class(plugin_loader_gui: PluginsLoader) -> Any:
    """Class of the snippet parser (importable only after loading the plugin)."""
    from snippets.snippetparser import SnippetParser

    return SnippetParser


def test_empty(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The empty template produces the empty result and no variables."""
    template = ""
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == ""
    assert variables == set()


def test_simple(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The template without variables is returned unchanged."""
    template = "Проверка 123"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == "Проверка 123"
    assert variables == set()


def test_vars_01(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The variable in the template is replaced with the given value."""
    template = "{{varname}}"
    selectedText = ""
    vars = {"varname": "Проверка 123"}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == "Проверка 123"
    assert variables == {"varname"}


def test_vars_02(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The unused variables are not added to the list of the used variables."""
    template = "{{varname}}"
    selectedText = ""
    vars = {
        "varname": "Проверка 123",
        "varname_2": "Абырвалг",
    }

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == "Проверка 123"
    assert variables == {"varname"}


def test_vars_03(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The missing variable is replaced with the empty string."""
    template = "Проверка: {{varname}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == "Проверка: "
    assert variables == {"varname"}


def test_include_01(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The included template is processed and its variables are reported."""
    template = '{{varname}} {% include "included" %}'
    selectedText = ""
    vars = {
        "varname": "Проверка 123",
        "var_inc": "Абырвалг",
    }

    parser = snippet_parser_class(template, "testdata/snippets", application)
    result = parser.process(selectedText, single_wiki_page, **vars)
    variables = parser.getVariables()

    assert result == "Проверка 123 Включенный шаблон Абырвалг"
    assert variables == {"varname", "var_inc"}


def test_global_var_title(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __title variable is replaced with the page title."""
    template = "{{__title}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == single_wiki_page.title


def test_global_var_text(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __text variable is replaced with the selected text."""
    template = "{{__text}}"
    selectedText = "Проверка"
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "Проверка"


def test_global_var_subpath(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __subpath variable is replaced with the page path relative to the wiki."""
    template = "{{__subpath}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == single_wiki_page.subpath


def test_global_var_attach(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __attach variable is replaced with the path to the attach directory."""
    template = "{{__attach}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == Attachment(single_wiki_page).getAttachPath(False)
    assert os.path.exists(result)


def test_global_var_folder(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __folder variable is replaced with the page directory."""
    template = "{{__folder}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == single_wiki_page.path


def test_global_var_pageid(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __pageid variable is replaced with the page uid."""
    template = "{{__pageid}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == single_wiki_page.getUid(generate=True)


def test_global_var_eddate(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __eddate variable is replaced with the date of the last edit."""
    date = datetime(2016, 12, 9, 14, 23)
    single_wiki_page.getUid(generate=True)
    single_wiki_page.datetime = date

    template = "{{__eddate}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == str(date)


def test_global_var_crdate(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __crdate variable is replaced with the date of creation."""
    date = datetime(2016, 12, 9, 14, 0)
    single_wiki_page.creationdatetime = date

    template = "{{__crdate}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == str(date)


def test_global_var_tags_01(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __tags variable is replaced with the sorted list of the tags."""
    single_wiki_page.tags = ["проверка", "test", "тест"]

    template = "{{__tags}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "test, проверка, тест"


def test_global_var_tags_02(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __tags variable can be iterated over in a for loop."""
    single_wiki_page.tags = ["проверка", "test", "тест"]

    template = "{% for tag in __tags %}{{tag}}---{% endfor %}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "test---проверка---тест---"


def test_global_var_tags_03_empty(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __tags variable is replaced with the empty string without tags."""
    single_wiki_page.tags = []

    template = "{{__tags}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == ""


def test_global_var_childlist_01(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __childlist variable is replaced with the list of the subpages."""
    WikiPageFactory().create(single_wiki_page, "Страница 1", [])
    WikiPageFactory().create(single_wiki_page, "Страница 2", [])
    WikiPageFactory().create(single_wiki_page, "Страница 3", [])

    template = "{{__childlist}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "Страница 1, Страница 2, Страница 3"


def test_global_var_childlist_02(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __childlist variable lists the subpages in the order."""
    subpage1 = WikiPageFactory().create(single_wiki_page, "Страница 1", [])
    subpage2 = WikiPageFactory().create(single_wiki_page, "Страница 2", [])
    subpage3 = WikiPageFactory().create(single_wiki_page, "Страница 3", [])

    subpage2.order = 1
    subpage3.order = 4
    subpage1.order = 10

    template = "{{__childlist}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "Страница 2, Страница 3, Страница 1"


def test_global_var_type(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __type variable is replaced with the page type."""
    template = "{{__type}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "wiki"


def test_global_var_attachilist(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The __attachlist variable is replaced with the sorted list of the attachments."""
    fnames = ["ccc.png", "aaa.tmp", "zzz.doc"]

    attachdir = Attachment(single_wiki_page).getAttachPath(True)
    for fname in fnames:
        fullpath = os.path.join(attachdir, fname)
        with open(fullpath, "w"):
            pass

    template = "{{__attachlist}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "aaa.tmp, ccc.png, zzz.doc"


def test_unicode_01(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The Unicode variable name is replaced with the given value."""
    template = "Переменная = {{переменная}}"
    selectedText = ""
    vars = {"переменная": "Проверка 123"}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "Переменная = Проверка 123"


def test_unicode_02(
    application: Application,
    single_wiki_page: WikiPage,
    snippet_parser_class: Any,
) -> None:
    """The missing Unicode variable is replaced with the empty string."""
    template = "Переменная = {{переменная}}"
    selectedText = ""
    vars = {}

    parser = snippet_parser_class(template, ".", application)
    result = parser.process(selectedText, single_wiki_page, **vars)

    assert result == "Переменная = "
