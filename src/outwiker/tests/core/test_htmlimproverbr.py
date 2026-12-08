"""Tests for the BrHtmlImprover class."""

from outwiker.core.htmlimprover import BrHtmlImprover


def test_1() -> None:
    src = r"""<h2>Attach links</h2>Attach:file.odt<br/><a href="__attach/file.odt">file.odt</a><br/><a href="__attach/file.odt">alternative text</a><br/><a href="__attach/file with spaces.pdf">file with spaces.pdf</a><h2>Images</h2>"""

    expected_result = r"""<h2>Attach links</h2>
Attach:file.odt<br/>
<a href="__attach/file.odt">file.odt</a><br/>
<a href="__attach/file.odt">alternative text</a><br/>
<a href="__attach/file with spaces.pdf">file with spaces.pdf</a>
<h2>Images</h2>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result


def test_pre_01() -> None:
    src = r"""qweqweqw qweqwe<br/>qwewqeqwe wqe<p>qweqweqw qwe qweqwe<pre>
аап ываыв ываываыываы ыва ыва
ываыва выа выа

ываыв фывфв фывфывыф ыфв
вапвапввап вапвапвап

вапвапвап вапваапва</pre><p>sdfsdf sdfsdf<br/>sdfsdf<br/>sdf sdfsdf sdf"""

    expected_result = r"""qweqweqw qweqwe<br/>
qwewqeqwe wqe
<p>qweqweqw qwe qweqwe
<pre>
аап ываыв ываываыываы ыва ыва
ываыва выа выа

ываыв фывфв фывфывыф ыфв
вапвапввап вапвапвап

вапвапвап вапваапва</pre>

<p>sdfsdf sdfsdf<br/>
sdfsdf<br/>
sdf sdfsdf sdf"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_pre_02() -> None:
    src = (
        r"""Абырвалг<pre><br/><h1>111</h1></pre>Абырвалг<pre><br/><h1>111</h1></pre>"""
    )

    expected_result = r"""Абырвалг
<pre><br/><h1>111</h1></pre>
Абырвалг
<pre><br/><h1>111</h1></pre>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_pre_03() -> None:
    src = r"""Абырвалг
<pre>111</pre>
Абырвалг
<pre>222</pre>"""

    expected_result = r"""Абырвалг
<pre>111</pre>
Абырвалг
<pre>222</pre>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_pre_04() -> None:
    src = r"""Абырвалг
<   pre   >111
Абырвалг
йцукен</   pre   >
<pre>222</pre>"""

    expected_result = r"""Абырвалг
<   pre   >111
Абырвалг
йцукен</   pre   >

<pre>222</pre>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_01() -> None:
    src = r"""Абырвалг<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    expected_result = r"""Абырвалг
<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_02() -> None:
    src = r"""Абырвалг
<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    expected_result = r"""Абырвалг
<script>Абырвалг
йцукен
qwerty
фыва
</script>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_03() -> None:
    src = r"""Абырвалг
<   script   >111
Абырвалг
йцукен</   script   >
<script>222</script>"""

    expected_result = r"""Абырвалг
<   script   >111
Абырвалг
йцукен</   script   >

<script>222</script>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_04() -> None:
    src = r"""Абырвалг<script>Абырвалг
йцукен
qwerty
фыва"""

    expected_result = r"""Абырвалг
<script>Абырвалг
йцукен
qwerty
фыва"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_pre_01() -> None:
    src = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>"""

    expected_result = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_pre_02() -> None:
    src = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>Абырвалг"""

    expected_result = r"""Абырвалг
<script>Абырвалг
<pre>
йцукен
qwerty
</pre>
фыва
</script>
Абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_3() -> None:
    src = r"""<H2>Attach links</H2>Attach:file.odt<br/><A HREF="__attach/file.odt">file.odt</A><br/><A HREF="__attach/file.odt">alternative text</A><br/><A HREF="__attach/file with spaces.pdf">file with spaces.pdf</A><H2>Images</H2>"""

    expected_result = r"""<H2>Attach links</H2>
Attach:file.odt<br/>
<A HREF="__attach/file.odt">file.odt</A><br/>
<A HREF="__attach/file.odt">alternative text</A><br/>
<A HREF="__attach/file with spaces.pdf">file with spaces.pdf</A>
<H2>Images</H2>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result


def test_br_01() -> None:
    src = r"""абырвалг<br/>абырвалг"""

    expected_result = r"""абырвалг<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_br_02() -> None:
    src = r"""абырвалг<br />абырвалг"""

    expected_result = r"""абырвалг<br />
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_br_03() -> None:
    src = r"""абырвалг
абырвалг"""

    expected_result = r"""абырвалг<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_br_04() -> None:
    src = r"""абырвалг

абырвалг"""

    expected_result = r"""абырвалг<br/>
<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_br_05() -> None:
    src = r"""абырвалг<br/><br/>абырвалг"""

    expected_result = r"""абырвалг<br/>
<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_br_06() -> None:
    src = r"""абырвалг



абырвалг"""

    expected_result = r"""абырвалг<br/>
<br/>
<br/>
<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_hr_01() -> None:
    src = r"""абырвалг<hr>абырвалг"""

    expected_result = r"""абырвалг
<hr>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_hr_02() -> None:
    src = r"""абырвалг
<hr>
абырвалг"""

    expected_result = r"""абырвалг
<hr>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_p_01() -> None:
    src = r"""абырвалг<p>абырвалг</p>абырвалг"""

    expected_result = r"""абырвалг
<p>абырвалг</p>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_h_01() -> None:
    src = r"""абырвалг<h1>абырвалг</h1>абырвалг"""

    expected_result = r"""абырвалг
<h1>абырвалг</h1>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_h_02() -> None:
    src = r"""абырвалг
<h1>абырвалг</h1>
абырвалг"""

    expected_result = r"""абырвалг
<h1>абырвалг</h1>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_h_03() -> None:
    src = r"""абырвалг
<h1>абырвалг</h1>

абырвалг"""

    expected_result = r"""абырвалг
<h1>абырвалг</h1>
<br/>
абырвалг"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_list_01() -> None:
    src = r"""<ul><li>sadfasdf</li><li>asdfasdf</li><li>adsfasdf</li></ul>"""

    expected_result = r"""<ul>
<li>sadfasdf</li>
<li>asdfasdf</li>
<li>adsfasdf</li>
</ul>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_list_02() -> None:
    src = r"""<ul><li>Несортированный список. Элемент 1</li><li>Несортированный список. Элемент 2</li><li>Несортированный список. Элемент 3</li><ol><li>Вложенный сортированный список. Элемент 1</li><li>Вложенный сортированный список. Элемент 2</li><li>Вложенный сортированный список. Элемент 3</li><li>Вложенный сортированный список. Элемент 4</li><ul><li>Совсем вложенный сортированный список. Элемент 1</li><li>Совсем вложенный сортированный список. Элемент 2</li></ul><li>Вложенный сортированный список. Элемент 5</li></ol><ul><li>Вложенный несортированный список. Элемент 1</li></ul></ul>"""

    expected_result = r"""<ul>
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

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_list_03() -> None:
    src = r"""<UL><LI>Несортированный список. Элемент 1</LI><LI>Несортированный список. Элемент 2</LI><LI>Несортированный список. Элемент 3</LI><OL><LI>Вложенный сортированный список. Элемент 1</LI><LI>Вложенный сортированный список. Элемент 2</LI><LI>Вложенный сортированный список. Элемент 3</LI><LI>Вложенный сортированный список. Элемент 4</LI><UL><LI>Совсем вложенный сортированный список. Элемент 1</LI><LI>Совсем вложенный сортированный список. Элемент 2</LI></UL><LI>Вложенный сортированный список. Элемент 5</LI></OL><UL><LI>Вложенный несортированный список. Элемент 1</LI></UL></UL>"""

    expected_result = r"""<UL>
<LI>Несортированный список. Элемент 1</LI>
<LI>Несортированный список. Элемент 2</LI>
<LI>Несортированный список. Элемент 3</LI>
<OL>
<LI>Вложенный сортированный список. Элемент 1</LI>
<LI>Вложенный сортированный список. Элемент 2</LI>
<LI>Вложенный сортированный список. Элемент 3</LI>
<LI>Вложенный сортированный список. Элемент 4</LI>
<UL>
<LI>Совсем вложенный сортированный список. Элемент 1</LI>
<LI>Совсем вложенный сортированный список. Элемент 2</LI>
</UL>
<LI>Вложенный сортированный список. Элемент 5</LI>
</OL>
<UL>
<LI>Вложенный несортированный список. Элемент 1</LI>
</UL>
</UL>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result


def test_table_01() -> None:
    src = r"""<table><tr><td>Абырвалг</td><td>Абырвалг</td><td>Абырвалг</td></tr></table>"""
    expected_result = """<table>
<tr>
<td>Абырвалг</td>
<td>Абырвалг</td>
<td>Абырвалг</td>
</tr>
</table>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result


def test_empty() -> None:
    src = ""
    expected_result = ""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_pre_only() -> None:
    src = "<pre>Абырвалг</pre>"
    expected_result = """<pre>Абырвалг</pre>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result


def test_script_only() -> None:
    src = "<script>Абырвалг</script>"
    expected_result = """<script>Абырвалг</script>"""

    result = BrHtmlImprover().run(src)
    assert expected_result == result, result
