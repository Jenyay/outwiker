"""Tests for the (:counter:) command of the Counter plugin."""

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def parser(
    single_wiki_page: WikiPage,
    application: Application,
    plugin_loader: PluginsLoader,
) -> Parser:
    """Wiki parser with the commands added by the Counter plugin."""
    return ParserFactory().make(single_wiki_page, application)


def test_plugin_load(plugin_loader: PluginsLoader):
    assert len(plugin_loader) == 1


def test_counter_01(
    parser: Parser,
    single_wiki_page: WikiPage,
    application: Application,
):
    text = "(:counter:)"
    validResult = "1"

    result = parser.toHtml(text)
    assert result == validResult

    # Check that the counter is reset for a new parser
    parser2 = ParserFactory().make(single_wiki_page, application)

    result2 = parser2.toHtml(text)
    assert result2 == validResult


def test_counter_02(
    parser: Parser,
    single_wiki_page: WikiPage,
    application: Application,
):
    text = "(:counter:) (:counter:)"
    validResult = "1 2"

    result = parser.toHtml(text)
    assert result == validResult

    # Check that the counter is reset for a new parser
    parser2 = ParserFactory().make(single_wiki_page, application)

    result2 = parser2.toHtml(text)
    assert result2 == validResult


def test_align_01(parser: Parser):
    text = "%center%(:counter:)"
    validResult = '<div align="center">1</div>'

    result = parser.toHtml(text)
    assert result == validResult


def test_align_02(parser: Parser):
    text = "%center%Рисунок (:counter:)."
    validResult = '<div align="center">Рисунок 1.</div>'

    result = parser.toHtml(text)
    assert result == validResult


def test_align_03(parser: Parser):
    text = "%center%Рисунок (:counter:).\nqqq"
    validResult = '<div align="center">Рисунок 1.\nqqq</div>'

    result = parser.toHtml(text)
    assert result == validResult


def test_align_04(parser: Parser):
    text = "%center%Рисунок (:counter:).\n\nqqq"
    validResult = '<div align="center">Рисунок 1.</div>\n\nqqq'

    result = parser.toHtml(text)
    assert result == validResult


def test_align_05(parser: Parser):
    text = "%center%Рисунок (:counter:). (:counter:).\n\nqqq"
    validResult = '<div align="center">Рисунок 1. 2.</div>\n\nqqq'

    result = parser.toHtml(text)
    assert result == validResult


def test_name_01(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter name="Абырвалг":)'
    validResult = "1 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_02(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter:)'
    validResult = "1 1"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_03(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter:) (:counter name="Абырвалг":)'
    validResult = "1 1 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_04(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter:) (:counter name="Абырвалг":) (:counter:)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_05(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter name:) (:counter name="Абырвалг":) (:counter name:)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_06(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter name="":) (:counter name="Абырвалг":) (:counter name="":)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_07(parser: Parser):
    text = '(:counter name="Абырвалг":) (:counter name="Новый счетчик":) (:counter name="Абырвалг":) (:counter name="Новый счетчик":)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_08(parser: Parser):
    text = '(:counter name=" Абырвалг":) (:counter name="Новый счетчик ":) (:counter name="Абырвалг":) (:counter name="Новый счетчик":)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_name_09(parser: Parser):
    text = '(:counter name="  Абырвалг":) (:counter name="Новый счетчик  ":) (:counter name=" Абырвалг ":) (:counter name="Новый счетчик ":)'
    validResult = "1 1 2 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_01(parser: Parser):
    text = "(:counter:) (:counter:) (:counter start=1:) (:counter:)"
    validResult = "1 2 1 2"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_02(parser: Parser):
    text = "(:counter start=5:) (:counter:) (:counter:)"
    validResult = "5 6 7"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_03(parser: Parser):
    text = "(:counter:) (:counter:) (:counter start=0:) (:counter:)"
    validResult = "1 2 0 1"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_04(parser: Parser):
    text = '(:counter:) (:counter name="Абырвалг":) (:counter:) (:counter name="Абырвалг" start=10:) (:counter:)'
    validResult = "1 1 2 10 3"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_05(parser: Parser):
    text = '(:counter start="-1":) (:counter:) (:counter:) (:counter start=10:)'
    validResult = "-1 0 1 10"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_06(parser: Parser):
    text = '(:counter start="абырвалг":) (:counter:) (:counter:)'
    validResult = "1 2 3"

    result = parser.toHtml(text)
    assert result == validResult


def test_start_07(parser: Parser):
    text = '(:counter:) (:counter:) (:counter start="абырвалг":)'
    validResult = "1 2 3"

    result = parser.toHtml(text)
    assert result == validResult


def test_parent_01(parser: Parser):
    text = """(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 2" parent="level 1":)"""

    validResult = """1
1.1
1.2
1.3"""

    result = parser.toHtml(text)
    assert result == validResult


def test_parent_02(parser: Parser):
    text = """(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 3" parent="level 2":)
(:counter name="level 3" parent="level 2":)"""

    validResult = """1
1.1
1.1.1
1.1.2"""

    result = parser.toHtml(text)
    assert result == validResult


def test_parent_03(parser: Parser):
    text = """(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 2" parent="level 1":)"""

    validResult = """1
1.1
2
2.1
2.2"""

    result = parser.toHtml(text)
    assert result == validResult


def test_parent_04(parser: Parser):
    text = """(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 3" parent="level 2":)
(:counter name="level 3" parent="level 2":)

(:counter name="level 2" parent="level 1":)
(:counter name="level 3" parent="level 2":)
(:counter name="level 3" parent="level 2":)

(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 3" parent="level 2":)
(:counter name="level 3" parent="level 2":)"""

    validResult = """1
1.1
1.1.1
1.1.2

1.2
1.2.1
1.2.2

2
2.1
2.1.1
2.1.2"""

    result = parser.toHtml(text)
    assert result == validResult


def test_invalid_parent_01(parser: Parser):
    text = """(:counter name="level 1" parent="level 1":)"""

    validResult = """1"""
    result = parser.toHtml(text)
    assert result == validResult


def test_invalid_parent_02(parser: Parser):
    text = """(:counter name="level 1":)
(:counter name="level 2" parent="level 1":)
(:counter name="level 1" parent="level 2":)
(:counter name="level 2" parent="level 1":)"""

    validResult = """1
1.1
1.1.1
1.1.1.1"""
    result = parser.toHtml(text)
    assert result == validResult


def test_invalid_parent_03(parser: Parser):
    text = """(:counter name="level 1" parent="invalid":)
(:counter name="level 1" parent="invalid":)"""

    validResult = """1
2"""

    result = parser.toHtml(text)
    assert result == validResult


def test_full_01(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)"""

    validResult = """Раздел 1
Раздел 2
Раздел 2.1
Раздел 2.1.1
Раздел 2.1.2
Раздел 2.1.3
Раздел 2.2
Раздел 2.3
Раздел 2.3.1
Раздел 2.3.2
Раздел 2.3.3
Раздел 2.3.3.1
Раздел 2.3.3.2
Раздел 2.3.3.3
Раздел 3
Раздел 3.1
Раздел 3.2
Раздел 3.3"""

    result = parser.toHtml(text)
    assert result == validResult


def test_full_02(parser: Parser):
    text = """Раздел (:counter:)
Раздел (:counter:)
Раздел (:counter name="level 2" parent="":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 2" parent="":)
Раздел (:counter name="level 2" parent="":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 3" parent="level 2":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter name="level 4" parent="level 3":)
Раздел (:counter:)
Раздел (:counter name="level 2" parent="":)
Раздел (:counter name="level 2" parent="":)
Раздел (:counter name="level 2" parent="":)"""

    validResult = """Раздел 1
Раздел 2
Раздел 2.1
Раздел 2.1.1
Раздел 2.1.2
Раздел 2.1.3
Раздел 2.2
Раздел 2.3
Раздел 2.3.1
Раздел 2.3.2
Раздел 2.3.3
Раздел 2.3.3.1
Раздел 2.3.3.2
Раздел 2.3.3.3
Раздел 3
Раздел 3.1
Раздел 3.2
Раздел 3.3"""

    result = parser.toHtml(text)
    assert result == validResult


def test_full_03(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1" start=10:)
Раздел (:counter name="level 2" parent="level 1":)"""

    validResult = """Раздел 1
Раздел 1.1
Раздел 1.2
Раздел 1.10
Раздел 1.11"""

    result = parser.toHtml(text)
    assert result == validResult


def test_full_04(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1" start=10:)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1":)"""

    validResult = """Раздел 1
Раздел 1.10
Раздел 1.11
Раздел 1.12
Раздел 1.13"""

    result = parser.toHtml(text)
    assert result == validResult


def test_hide_01(parser: Parser):
    text = """(:counter hide:)"""

    validResult = """"""

    result = parser.toHtml(text)
    assert result == validResult


def test_hide_02(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1" hide:)
Раздел (:counter name="level 2" parent="level 1":)
Раздел (:counter name="level 2" parent="level 1" start=10 hide:)
Раздел (:counter name="level 2" parent="level 1":)"""

    validResult = """Раздел 1
Раздел 1.1
Раздел 
Раздел 1.3
Раздел 
Раздел 1.11"""

    result = parser.toHtml(text)
    assert result == validResult


def test_hide_03(parser: Parser):
    text = """(:counter start=100 hide:)(:counter:)"""

    validResult = """101"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_01(parser: Parser):
    text = """(:counter:) (:counter step=2:)"""

    validResult = """1 3"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_02(parser: Parser):
    text = """(:counter step=2:)"""

    validResult = """2"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_03(parser: Parser):
    text = """(:counter step=2:) (:counter step=3:) (:counter step=4:)"""

    validResult = """2 5 9"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_04(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1" step=2:)
Раздел (:counter name="level 2" parent="level 1" step=2:)"""

    validResult = """Раздел 1
Раздел 1.2
Раздел 1.4"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_05(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1" start=10 step="100":)
Раздел (:counter name="level 2" parent="level 1" step="100":)
Раздел (:counter name="level 2" parent="level 1" step="100":)
Раздел (:counter name="level 2" parent="level 1" step="100":)"""

    validResult = """Раздел 1
Раздел 1.10
Раздел 1.110
Раздел 1.210
Раздел 1.310"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_06(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1" start=0:)
Раздел (:counter name="level 2" parent="level 1" step=-100:)
Раздел (:counter name="level 2" parent="level 1" step=-100:)
Раздел (:counter name="level 2" parent="level 1" step=-100:)"""

    validResult = """Раздел 1
Раздел 1.0
Раздел 1.-100
Раздел 1.-200
Раздел 1.-300"""

    result = parser.toHtml(text)
    assert result == validResult


def test_step_07(parser: Parser):
    text = """(:counter start=0 step=2:)"""

    validResult = """0"""

    result = parser.toHtml(text)
    assert result == validResult


def test_separator_01(parser: Parser):
    text = """Раздел (:counter name="level 1":)
Раздел (:counter name="level 2" parent="level 1" separator="/":)
Раздел (:counter name="level 2" parent="level 1" separator="/":)
Раздел (:counter name="level 2" parent="level 1" separator="/":)"""

    validResult = """Раздел 1
Раздел 1/1
Раздел 1/2
Раздел 1/3"""

    result = parser.toHtml(text)
    assert result == validResult


def test_separator_02(parser: Parser):
    text = """Раздел (:counter:)
Раздел (:counter name="level 2" parent="" separator=":":)
Раздел (:counter name="level 3" parent="level 2" separator="-":)
Раздел (:counter name="level 3" parent="level 2" separator="-":)
Раздел (:counter name="level 3" parent="level 2" separator="-":)
Раздел (:counter name="level 2" parent="" separator=":":)
Раздел (:counter name="level 2" parent="" separator="-":)"""

    validResult = """Раздел 1
Раздел 1:1
Раздел 1:1-1
Раздел 1:1-2
Раздел 1:1-3
Раздел 1:2
Раздел 1-3"""

    result = parser.toHtml(text)
    assert result == validResult
