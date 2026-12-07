"""Tests for the Markdown plugin."""

from collections.abc import Callable

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style


@pytest.fixture
def make_html(
    application: Application,
    plugin_loader: PluginsLoader,
    single_wiki_page: WikiPage,
) -> Callable[[str], str]:
    """Function generating the Markdown page HTML for the given text."""

    def _make_html(text: str) -> str:
        from markdown.markdownhtmlgenerator import MarkdownHtmlGenerator

        single_wiki_page.content = text

        generator = MarkdownHtmlGenerator(application, single_wiki_page)
        return generator.makeHtml(Style().getPageStyle(single_wiki_page))

    return _make_html


def test_plugin_loading(plugin_loader: PluginsLoader):
    assert len(plugin_loader) == 1


def test_simple_text(make_html: Callable[[str], str]):
    text = "бла-бла-бла"
    result = make_html(text)
    assert text in result


def test_strong_01(make_html: Callable[[str], str]):
    text = "бла-бла-бла **полужирный шрифт** бла-бла"
    right_result = "бла-бла-бла <strong>полужирный шрифт</strong> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_strong_02(make_html: Callable[[str], str]):
    text = "бла-бла-бла __полужирный шрифт__ бла-бла"
    right_result = "бла-бла-бла <strong>полужирный шрифт</strong> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_italic_01(make_html: Callable[[str], str]):
    text = "бла-бла-бла *курсивный шрифт* бла-бла"
    right_result = "бла-бла-бла <em>курсивный шрифт</em> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_italic_02(make_html: Callable[[str], str]):
    text = "бла-бла-бла _курсивный шрифт_ бла-бла"
    right_result = "бла-бла-бла <em>курсивный шрифт</em> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_strong_italic_01(make_html: Callable[[str], str]):
    text = "бла-бла-бла ***полужирный курсив*** бла-бла"
    right_result = "бла-бла-бла <strong><em>полужирный курсив</em></strong> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_strong_italic_02(make_html: Callable[[str], str]):
    text = "бла-бла-бла **_полужирный курсив_** бла-бла"
    right_result = "бла-бла-бла <strong><em>полужирный курсив</em></strong> бла-бла"
    result = make_html(text)
    assert right_result in result


def test_header_01(make_html: Callable[[str], str]):
    text = """# Заголовок 1
## Заголовок 2
### Заголовок 3
#### Заголовок 4
##### Заголовок 5
###### Заголовок 6"""
    result = make_html(text)

    assert "<h1>Заголовок 1</h1>" in result
    assert "<h2>Заголовок 2</h2>" in result
    assert "<h3>Заголовок 3</h3>" in result
    assert "<h4>Заголовок 4</h4>" in result
    assert "<h5>Заголовок 5</h5>" in result
    assert "<h6>Заголовок 6</h6>" in result


def test_header_02(make_html: Callable[[str], str]):
    text = """
Заголовок 1
===========

Заголовок 2
-----------"""
    result = make_html(text)

    assert "<h1>Заголовок 1</h1>" in result
    assert "<h2>Заголовок 2</h2>" in result


def test_header_03(make_html: Callable[[str], str]):
    text = """ # Это не заголовок"""
    result = make_html(text)

    assert "# Это не заголовок" in result


def test_header_04(make_html: Callable[[str], str]):
    text = """# Заголовок 1 #
## Заголовок 2 ##
### Заголовок 3 ###
#### Заголовок 4 ####
##### Заголовок 5 #####
###### Заголовок 6 ######"""
    result = make_html(text)

    assert "<h1>Заголовок 1</h1>" in result
    assert "<h2>Заголовок 2</h2>" in result
    assert "<h3>Заголовок 3</h3>" in result
    assert "<h4>Заголовок 4</h4>" in result
    assert "<h5>Заголовок 5</h5>" in result
    assert "<h6>Заголовок 6</h6>" in result


def test_header_05(make_html: Callable[[str], str]):
    text = """# Заголовок 1 #
## Заголовок 2 #
### Заголовок 3 #
#### Заголовок 4 #
##### Заголовок 5 #
###### Заголовок 6 #"""
    result = make_html(text)

    assert "<h1>Заголовок 1</h1>" in result
    assert "<h2>Заголовок 2</h2>" in result
    assert "<h3>Заголовок 3</h3>" in result
    assert "<h4>Заголовок 4</h4>" in result
    assert "<h5>Заголовок 5</h5>" in result
    assert "<h6>Заголовок 6</h6>" in result


def test_header_06(make_html: Callable[[str], str]):
    text = """# Заголовок 1 ######
## Заголовок 2 ######
### Заголовок 3 ######
#### Заголовок 4 ######
##### Заголовок 5 ######
###### Заголовок 6 ######"""
    result = make_html(text)

    assert "<h1>Заголовок 1</h1>" in result
    assert "<h2>Заголовок 2</h2>" in result
    assert "<h3>Заголовок 3</h3>" in result
    assert "<h4>Заголовок 4</h4>" in result
    assert "<h5>Заголовок 5</h5>" in result
    assert "<h6>Заголовок 6</h6>" in result


def test_hr_01(make_html: Callable[[str], str]):
    text = """---"""
    result = make_html(text)
    assert "<hr>" in result


def test_hr_02(make_html: Callable[[str], str]):
    text = """***"""
    result = make_html(text)
    assert "<hr>" in result


def test_hr_03(make_html: Callable[[str], str]):
    text = """* * *"""
    result = make_html(text)
    assert "<hr>" in result


def test_hr_04(make_html: Callable[[str], str]):
    text = """- - -"""
    result = make_html(text)
    assert "<hr>" in result


def test_quote_01(make_html: Callable[[str], str]):
    text = """> Строка 1
> Строка 2
> Строка 3
>
> Строка 4"""

    right_result = """<blockquote>
<p>Строка 1
Строка 2
Строка 3</p>
<p>Строка 4</p>
</blockquote>"""
    result = make_html(text)
    assert right_result in result


def test_quote_02(make_html: Callable[[str], str]):
    text = """> Строка 1
> Строка 2
> Строка 3"""

    right_result = """<blockquote>
<p>Строка 1
Строка 2
Строка 3</p>
</blockquote>"""
    result = make_html(text)
    assert right_result in result


def test_quote_03(make_html: Callable[[str], str]):
    text = """
> Строка 1
Строка 2
Строка 3"""

    right_result = """<blockquote>
<p>Строка 1
Строка 2
Строка 3</p>
</blockquote>"""
    result = make_html(text)
    assert right_result in result


def test_list_01(make_html: Callable[[str], str]):
    text = """
* Строка 1
* Строка 2
* Строка 3"""

    right_result = """<ul>
<li>Строка 1</li>
<li>Строка 2</li>
<li>Строка 3</li>
</ul>"""
    result = make_html(text)
    assert right_result in result


def test_list_02(make_html: Callable[[str], str]):
    text = """
+ Строка 1
+ Строка 2
+ Строка 3"""

    right_result = """<ul>
<li>Строка 1</li>
<li>Строка 2</li>
<li>Строка 3</li>
</ul>"""
    result = make_html(text)
    assert right_result in result


def test_list_03(make_html: Callable[[str], str]):
    text = """
- Строка 1
- Строка 2
- Строка 3"""

    right_result = """<ul>
<li>Строка 1</li>
<li>Строка 2</li>
<li>Строка 3</li>
</ul>"""
    result = make_html(text)
    assert right_result in result


def test_list_04(make_html: Callable[[str], str]):
    text = """
1. Строка 1
1. Строка 2
1. Строка 3"""

    right_result = """<ol>
<li>Строка 1</li>
<li>Строка 2</li>
<li>Строка 3</li>
</ol>"""
    result = make_html(text)
    assert right_result in result


def test_code_01(make_html: Callable[[str], str]):
    text = """
    import os
    import sys"""

    result = make_html(text)
    assert '<div class="codehilite">' in result


def test_code_03(make_html: Callable[[str], str]):
    text = """Use the `printf()` function."""

    right_result = """Use the <code>printf()</code> function."""
    result = make_html(text)
    assert right_result in result


def test_code_04(make_html: Callable[[str], str]):
    text = """Use the ``printf()`` function."""

    right_result = """Use the <code>printf()</code> function."""
    result = make_html(text)
    assert right_result in result


def test_link_01(make_html: Callable[[str], str]):
    text = """[Пример ссылки](http://example.com/ "Заголовок")"""

    right_result = (
        """<a href="http://example.com/" title="Заголовок">Пример ссылки</a>"""
    )
    result = make_html(text)
    assert right_result in result


def test_link_02(make_html: Callable[[str], str]):
    text = """[Пример ссылки](http://example.com/)"""

    right_result = """<a href="http://example.com/">Пример ссылки</a>"""
    result = make_html(text)
    assert right_result in result


def test_link_03(make_html: Callable[[str], str]):
    text = """[Пример ссылки][идентификатор]

[идентификатор]: http://example.com/  "Заголовок"
"""

    right_result = (
        """<a href="http://example.com/" title="Заголовок">Пример ссылки</a>"""
    )
    result = make_html(text)
    assert right_result in result


def test_link_04(make_html: Callable[[str], str]):
    text = """[Пример ссылки][идентификатор]

[идентификатор]: http://example.com/
"""

    right_result = """<a href="http://example.com/">Пример ссылки</a>"""
    result = make_html(text)
    assert right_result in result


def test_link_05(make_html: Callable[[str], str]):
    text = """[Google][]

[Google]: http://google.com/
"""

    right_result = """<a href="http://google.com/">Google</a>"""
    result = make_html(text)
    assert right_result in result


def test_link_06(make_html: Callable[[str], str]):
    text = """[идентификатор]

[идентификатор]: http://example.com/  "Заголовок"
"""

    right_result = (
        """<a href="http://example.com/" title="Заголовок">идентификатор</a>"""
    )
    result = make_html(text)
    assert right_result in result


def test_link_07(make_html: Callable[[str], str]):
    text = """[идентификатор]

[идентификатор]: http://example.com/
"""

    right_result = """<a href="http://example.com/">идентификатор</a>"""
    result = make_html(text)
    assert right_result in result


def test_link_08(make_html: Callable[[str], str]):
    text = """<http://example.com/>"""

    right_result = """<a href="http://example.com/">http://example.com/</a>"""
    result = make_html(text)
    assert right_result in result


def test_image_01(make_html: Callable[[str], str]):
    text = """![Текст](__attach/basket.png)"""
    right_result = """<img alt="Текст" src="__attach/basket.png">"""
    result = make_html(text)
    assert right_result in result


def test_image_02(make_html: Callable[[str], str]):
    text = """![Текст](__attach/basket.png "Заголовок")"""
    right_result = """<img alt="Текст" src="__attach/basket.png" title="Заголовок">"""
    result = make_html(text)
    assert right_result in result


def test_image_03(make_html: Callable[[str], str]):
    text = '''![Alt text][id]
[id]: __attach/camera.png  "Заголовок"'''

    right_result = (
        """<img alt="Alt text" src="__attach/camera.png" title="Заголовок">"""
    )
    result = make_html(text)
    assert right_result in result
