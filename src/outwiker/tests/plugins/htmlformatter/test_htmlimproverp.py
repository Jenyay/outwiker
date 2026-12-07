"""Tests for the paragraph HTML improver of the HtmlFormatter plugin."""

from typing import Any

import pytest

from outwiker.core.application import Application
from outwiker.core.htmlimproverfactory import HtmlImproverFactory
from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def improver(plugin_loader: PluginsLoader, application: Application) -> Any:
    """Paragraph HTML improver registered by the plugin under test."""
    factory = HtmlImproverFactory(application)
    return factory["pimprover"]


def test_empty(improver) -> None:
    src = ""
    expectedResult = ""

    result = improver.run(src)
    assert expectedResult == result


def test_text_single_line(improver) -> None:
    src = "Абырвалг"
    expectedResult = "<p>Абырвалг</p>"

    result = improver.run(src)
    assert expectedResult == result


def test_text_br(improver) -> None:
    src = """Абырвалг
Foo
Bar"""
    expectedResult = """<p>Абырвалг<br/>
Foo<br/>
Bar</p>"""

    result = improver.run(src)

    assert expectedResult == result


def test_text_p_01(improver) -> None:
    src = """Абырвалг

Второй параграф"""

    expectedResult = """<p>Абырвалг</p>
<p>Второй параграф</p>"""

    result = improver.run(src)

    assert expectedResult == result


def test_text_p_02(improver) -> None:
    src = """Абырвалг

Второй параграф




"""

    expectedResult = """<p>Абырвалг</p>
<p>Второй параграф</p>"""

    result = improver.run(src)

    assert expectedResult == result


def test_improve_01(improver) -> None:
    src = r"""<h2>Attach links</h2>Attach:file.odt<br/><a href="__attach/file.odt">file.odt</a><br/><a href="__attach/file.odt">alternative text</a><br/><a href="__attach/file with spaces.pdf">file with spaces.pdf</a><h2>Images</h2>"""

    expectedResult = r"""<h2>Attach links</h2>
<p>Attach:file.odt<br/>
<a href="__attach/file.odt">file.odt</a><br/>
<a href="__attach/file.odt">alternative text</a><br/>
<a href="__attach/file with spaces.pdf">file with spaces.pdf</a></p>
<h2>Images</h2>"""

    result = improver.run(src)

    assert expectedResult == result


def test_pre_01(improver) -> None:
    src = r"""qweqweqw qweqwe
qwewqeqwe wqe

qweqweqw qwe qweqwe<pre>
аап ываыв ываываыываы ыва ыва
ываыва выа выа

ываыв фывфв фывфывыф ыфв
вапвапввап вапвапвап

вапвапвап вапваапва</pre>

sdfsdf sdfsdf
sdfsdf
sdf sdfsdf sdf"""

    expectedResult = r"""<p>qweqweqw qweqwe<br/>
qwewqeqwe wqe</p>
<p>qweqweqw qwe qweqwe</p>

<pre>
аап ываыв ываываыываы ыва ыва
ываыва выа выа

ываыв фывфв фывфывыф ыфв
вапвапввап вапвапвап

вапвапвап вапваапва</pre>

<p>sdfsdf sdfsdf<br/>
sdfsdf<br/>
sdf sdfsdf sdf</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_pre_02(improver) -> None:
    src = (
        r"""Абырвалг<pre><br/><h1>111</h1></pre>Абырвалг<pre><br/><h1>111</h1></pre>"""
    )

    expectedResult = r"""<p>Абырвалг</p>

<pre><br/><h1>111</h1></pre>

<p>Абырвалг</p>

<pre><br/><h1>111</h1></pre>"""

    result = improver.run(src)
    assert expectedResult == result


def test_pre_03(improver) -> None:
    src = r"""Абырвалг
<pre>111</pre>
Абырвалг
<pre>222</pre>"""

    expectedResult = r"""<p>Абырвалг</p>

<pre>111</pre>

<p>Абырвалг</p>

<pre>222</pre>"""

    result = improver.run(src)
    assert expectedResult == result


def test_pre_04(improver) -> None:
    src = r"""Абырвалг
<   pre   >111
Абырвалг
йцукен</   pre   >
<pre>222</pre>"""

    expectedResult = r"""<p>Абырвалг</p>

<   pre   >111
Абырвалг
йцукен</   pre   >

<pre>222</pre>"""

    result = improver.run(src)
    assert expectedResult == result


def test_script_01(improver) -> None:
    src = r"""Абырвалг

<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    expectedResult = r"""<p>Абырвалг</p>

<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    result = improver.run(src)
    assert expectedResult == result


def test_script_02(improver) -> None:
    src = r"""Абырвалг
<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    expectedResult = r"""<p>Абырвалг</p>

<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    result = improver.run(src)
    assert expectedResult == result


def test_script_03(improver) -> None:
    src = r"""Абырвалг
<   script   >111
Абырвалг
йцукен</   script   >
<script>222</script>"""

    expectedResult = r"""<p>Абырвалг</p>

<   script   >111
Абырвалг
йцукен</   script   >

<script>222</script>"""

    result = improver.run(src)

    assert expectedResult == result


def test_script_pre_01(improver) -> None:
    src = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>"""

    expectedResult = r"""<p>Абырвалг</p>

<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>"""

    result = improver.run(src)
    assert expectedResult == result


def test_script_pre_02(improver) -> None:
    src = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>Абырвалг"""

    expectedResult = r"""<p>Абырвалг</p>

<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>

<p>Абырвалг</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_blockquote_01(improver) -> None:
    src = r"""<blockquote>Абырвалг</blockquote>"""

    expectedResult = r"""<blockquote>
<p>Абырвалг</p>
</blockquote>"""

    result = improver.run(src)
    assert expectedResult == result


def test_blockquote_02(improver) -> None:
    src = r"""Абзац 1<blockquote>Абырвалг</blockquote>Абзац 2"""

    expectedResult = r"""<p>Абзац 1</p>
<blockquote>
<p>Абырвалг</p>
</blockquote>
<p>Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_blockquote_03(improver) -> None:
    src = r"""Абзац 1

<blockquote>Абырвалг</blockquote>

Абзац 2"""

    expectedResult = r"""<p>Абзац 1</p>
<blockquote>
<p>Абырвалг</p>
</blockquote>
<p>Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_blockquote_04(improver) -> None:
    src = r"""Абзац 1

<blockquote>
Абырвалг
</blockquote>

Абзац 2"""

    expectedResult = r"""<p>Абзац 1</p>
<blockquote>
<p>Абырвалг</p>
</blockquote>
<p>Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_table_01(improver) -> None:
    src = r"""Абзац 1<table><tr><td>Ячейка таблицы</td></tr></table>Абзац 2"""

    expectedResult = r"""<p>Абзац 1
<table>
<tr>
<td>Ячейка таблицы</td>
</tr>
</table>
Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_table_02(improver) -> None:
    src = r"""Абзац 1
<table><tr><td>Ячейка таблицы</td></tr></table>
Абзац 2"""

    expectedResult = r"""<p>Абзац 1
<table>
<tr>
<td>Ячейка таблицы</td>
</tr>
</table>
Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result


def test_table_03(improver) -> None:
    src = r"""Абзац 1

<table><tr><td>Ячейка таблицы</td></tr></table>
Абзац 2"""

    expectedResult = r"""<p>Абзац 1</p>
<p>
<table>
<tr>
<td>Ячейка таблицы</td>
</tr>
</table>
Абзац 2</p>"""

    result = improver.run(src)
    assert expectedResult == result
