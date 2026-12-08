"""Tests for the HTML template of the page."""

from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.core.application import Application
from outwiker.core.htmlimprover import BrHtmlImprover
from outwiker.core.htmltemplate import HtmlTemplate
from outwiker.core.system import getTemplatesDir
from outwiker.gui.guiconfig import HtmlRenderConfig
from outwiker.utilites.textfile import readTextFile


@pytest.fixture
def config(application: Application) -> Iterator[HtmlRenderConfig]:
    """HTML rendering configuration with the default values."""
    render_config = HtmlRenderConfig(application.config)
    application.config.remove_section(HtmlRenderConfig.HTML_SECTION)

    yield render_config

    application.config.remove_section(HtmlRenderConfig.HTML_SECTION)


def _default_template(application: Application) -> HtmlTemplate:
    """Template of the default page style."""
    template_path = Path(getTemplatesDir()) / "__default" / "__style.html"
    return HtmlTemplate(application, readTextFile(template_path).strip())


def test_default(application: Application) -> None:
    content = "бла-бла-бла"
    result_right = r"""<body>
бла-бла-бла
</body>
</html>"""

    tpl = _default_template(application)
    result = tpl.substitute(content=content)

    assert result_right in result.replace("\r\n", "\n")


def test_text_01(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $userhead $content"

    result_right = "  бла-бла-бла"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_02(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $userhead $content $unknown"

    result_right = "  бла-бла-бла $unknown"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_03(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $content"

    result_right = " бла-бла-бла"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_04(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $content $"

    result_right = " бла-бла-бла $"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_05(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $content $$"

    result_right = " бла-бла-бла $$"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_06(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $content $$ $unknown"

    result_right = " бла-бла-бла $$ $unknown"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_07(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$content $title"

    result_right = "бла-бла-бла "

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content)

    assert result == result_right


def test_text_08(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$content $title"

    result_right = "бла-бла-бла Заголовок"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content, title="Заголовок")

    assert result == result_right


def test_text_custom_styles(application: Application) -> None:
    content = "бла-бла-бла"
    style = "$userstyle $userhead $content"
    custom_styles = ["p {color: red;}"]

    result_right = "p{color:red}  бла-бла-бла"

    tpl = HtmlTemplate(application, style)
    result = tpl.substitute(content=content, custom_styles=custom_styles)

    assert result == result_right


def test_change_font_name(application: Application, config: HtmlRenderConfig) -> None:
    config.fontName.value = "Arial"
    content = "бла-бла-бла"

    tpl = _default_template(application)
    result = tpl.substitute(content=content)

    assert "font-family:Arial;" in result


def test_change_font_size(application: Application, config: HtmlRenderConfig) -> None:
    config.fontSize.value = 20
    content = "бла-бла-бла"

    tpl = _default_template(application)
    result = tpl.substitute(content=content)

    assert "font-size:20pt;" in result


def test_change_user_style(application: Application, config: HtmlRenderConfig) -> None:
    style = "p {background-color: maroon; color: white; }"

    config.userStyle.value = style

    content = "бла-бла-бла"

    tpl = _default_template(application)
    result = tpl.substitute(content=content)

    assert HtmlTemplate.minimize_css(style) in result, result


def test_change_user_style_russian(
    application: Application, config: HtmlRenderConfig
) -> None:
    style = (
        "p {background-color: maroon; "
        + "/* Цвет фона под текстом параграфа */ color: white; "
        + "/* Цвет текста */ }"
    )

    config.userStyle.value = style

    content = "бла-бла-бла"

    tpl = _default_template(application)
    result = tpl.substitute(content=content)

    assert HtmlTemplate.minimize_css(style) in result, result


def test_improved_1(application: Application) -> None:
    src = """<ul><li>Несортированный список. Элемент 1</li><li>Несортированный список. Элемент 2</li><li>Несортированный список. Элемент 3</li><ol><li>Вложенный сортированный список. Элемент 1</li><li>Вложенный сортированный список. Элемент 2</li><li>Вложенный сортированный список. Элемент 3</li><li>Вложенный сортированный список. Элемент 4</li><ul><li>Совсем вложенный сортированный список. Элемент 1</li><li>Совсем вложенный сортированный список. Элемент 2</li></ul><li>Вложенный сортированный список. Элемент 5</li></ol><ul><li>Вложенный несортированный список. Элемент 1</li></ul></ul>"""

    expected_result = """<ul>
<li>Несортированный список. Элемент 1</li>
<li>Несортированный список. Элемент 2</li>
<li>Несортированный список. Элемент 3</li>
<ol>
<li>Вложенный сортированный список. Элемент 1</li>
<li>Вложенный сортированный список. Элемент 2</li>
<li>Вложенный сортированный список. Элемент 3</li>
<li>Вложенный сортированный список. Элемент 4</li>
<ul>
<li>Совсем вложенный сортированный список. Элемент 1</li>
<li>Совсем вложенный сортированный список. Элемент 2</li>
</ul>
<li>Вложенный сортированный список. Элемент 5</li>
</ol>
<ul>
<li>Вложенный несортированный список. Элемент 1</li>
</ul>
</ul>"""

    tpl = _default_template(application)

    result = tpl.substitute(BrHtmlImprover().run(src))
    assert expected_result in result


def test_improved_2(application: Application) -> None:
    src = r"""<h2>Attach links</h2>Attach:file.odt<br><a href="__attach/file.odt">file.odt</a><br><a href="__attach/file.odt">alternative text</a><br><a href="__attach/file with spaces.pdf">file with spaces.pdf</a><h2>Images</h2>"""

    expected_result = r"""<h2>Attach links</h2>
Attach:file.odt<br>
<a href="__attach/file.odt">file.odt</a><br>
<a href="__attach/file.odt">alternative text</a><br>
<a href="__attach/file with spaces.pdf">file with spaces.pdf</a>
<h2>Images</h2>"""

    tpl = _default_template(application)

    result = tpl.substitute(BrHtmlImprover().run(src))
    assert expected_result in result
