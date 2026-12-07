"""Tests for the (:source:) wiki command of the Source plugin."""

from outwiker.core.pluginsloader import PluginsLoader


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    assert len(plugin_loader) == 1
    assert len(plugin_loader["Source"].url) > 0


def test_empty_command(make_html) -> None:
    result = make_html("bla-bla-bla (:source:) bla-bla-bla")

    assert "bla-bla-bla" in result


def test_1s(make_html) -> None:
    text = """(:source lang="1s":)
Функция УстановитьФизическиеЛица(Выборка)
    Пока Выборка.Следующий() Цикл
        //УстановитьФизическоеЛицо
        ФизическоеЛицо = Справочники.ФизическиеЛица.НайтиПоНаименованию(Выборка.Ссылка);
        Пользователь = Выборка.Ссылка.ПолучитьОбъект();
        Пользователь.ФизическоеЛицо = ФизическоеЛицо;
        Пользователь.Записать();
        Сообщить("" + Пользователь + " " + Пользователь.ФизическоеЛицо + "-[ОК!]");
    КонецЦикла;
КонецФункции
(:sourceend:)"""

    result = make_html(text)

    assert '<span class="c">//УстановитьФизическоеЛицо</span>' in result
    assert '<span class="k">КонецФункции</span>' in result


def test_full_html_python(make_html) -> None:
    text = '''(:source lang="python" tabwidth=5:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert (
        '          <span class="nb">print</span> <span class="s2">"Hello world!!!"</span>'
        in result
    )
    assert (
        '<span class="kn">import</span><span class="w"> </span><span class="nn">os</span>'
        in result
    )


def test_full_html_python2(make_html) -> None:
    text = '''(:source lang="python":)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert (
        '       <span class="nb">print</span> <span class="s2">"Hello world!!!"</span>'
        in result
    )
    assert (
        '<span class="kn">import</span><span class="w"> </span><span class="nn">os</span>'
        in result
    )


def test_full_html_python3(make_html) -> None:
    # Invalid tab size
    text = '''(:source lang="python" tabwidth="qqqqq":)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert (
        '       <span class="nb">print</span> <span class="s2">"Hello world!!!"</span>'
        in result
    )
    assert (
        '<span class="kn">import</span><span class="w"> </span><span class="nn">os</span>'
        in result
    )


def test_full_html_invalid_lang(make_html) -> None:
    text = '''(:source lang="qqq" tabwidth=4:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert '        print "Hello world!!!"' in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_full_html_text(make_html) -> None:
    text = '''(:source lang="text" tabwidth=4:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert '        print "Hello world!!!"' in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_full_html_text2(make_html) -> None:
    text = '''(:source:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert '        print "Hello world!!!"' in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_many_source(make_html) -> None:
    text = '''(:source lang=python:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)


(:source:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''

    result = make_html(text)

    inner_string1 = ".highlight-default .go { color: #717171 } /* Generic.Output */"

    assert inner_string1 in result

    # The style is added only once
    assert result.find(inner_string1) == result.rfind(inner_string1)

    assert '        print "Hello world!!!"' in result
    assert "def hello (count):" in result
    assert (
        '       <span class="nb">print</span> <span class="s2">"Hello world!!!"</span>'
        in result
    )
    assert (
        '<span class="kn">import</span><span class="w"> </span><span class="nn">os</span>'
        in result
    )
    assert "(:source" not in result


def test_config_tab_width(config, make_html) -> None:
    text = '''(:source:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''
    config.tabWidth.value = 10

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert "          for i in range (10)" in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_config_tab_width2(config, make_html) -> None:
    text = '''(:source tabwidth=10:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''
    config.tabWidth.value = 4

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert "          for i in range (10)" in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_config_tab_width3(config, make_html) -> None:
    text = '''(:source tabwidth="-1":)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''
    config.tabWidth.value = 4

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert "    for i in range (10)" in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_config_tab_width4(config, make_html) -> None:
    text = '''(:source:)
import os

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''
    config.tabWidth.value = -1

    result = make_html(text)

    assert ".highlight-default .go { color: #717171 } /* Generic.Output */" in result
    assert "    for i in range (10)" in result
    assert "def hello (count):" in result
    assert "(:source" not in result


def test_line_num1(config, make_html) -> None:
    text = '''(:source linenum:)
import os
import os.path
import sys

# Комментарий
def hello (count):
\t"""
\tHello world
\t"""
\tfor i in range (10):
\t\tprint "Hello world!!!"
(:sourceend:)
'''
    config.tabWidth.value = 4

    result = make_html(text)

    expected = """<span class="normal"> 1</span>
<span class="normal"> 2</span>
<span class="normal"> 3</span>
<span class="normal"> 4</span>
<span class="normal"> 5</span>
<span class="normal"> 6</span>
<span class="normal"> 7</span>
<span class="normal"> 8</span>
<span class="normal"> 9</span>
<span class="normal">10</span>
<span class="normal">11</span>"""

    assert expected in result
