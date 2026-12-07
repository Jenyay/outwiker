"""Tests for the Highcharts graphs built by the DataGraph plugin."""

from collections.abc import Callable
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.core.style import Style
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator


@pytest.fixture(scope="module")
def plugins(plugins_loader: Callable[..., PluginsLoader]) -> PluginsLoader:
    """DataGraph and HtmlHeads plugins loaded into the application."""
    return plugins_loader("plugins/datagraph", "plugins/htmlheads")


@pytest.fixture
def make_html(
    plugins: PluginsLoader,
    application: Application,
    single_wiki_page: WikiPage,
) -> Callable[[str], str]:
    """Function generating the page HTML for the given wiki notation."""

    def _make_html(text: str) -> str:
        single_wiki_page.content = text
        generator = HtmlGenerator(single_wiki_page, application)
        return generator.makeHtml(Style().getPageStyle(single_wiki_page))

    return _make_html


@pytest.fixture
def attach_path(single_wiki_page: WikiPage) -> Path:
    """Directory with the attachments of the page."""
    return Path(Attachment(single_wiki_page).getAttachPath())


def _js_file(attach_path: Path, name: str) -> Path:
    """Path to the JavaScript file copied to the page attachments."""
    return attach_path / "__thumb" / "__js" / name


def test_empty(make_html, attach_path) -> None:
    text = "(:plot:)"

    result = make_html(text)

    assert '<div id="graph-0" style="width:700px; height:300px;"></div>' in result
    assert 'excanvas.min.js">' in result
    assert 'jquery.min.js">' in result
    assert 'highcharts.js">' in result
    assert "$('#graph-0').highcharts({" in result

    assert _js_file(attach_path, "excanvas.min.js").exists()
    assert _js_file(attach_path, "jquery.min.js").exists()
    assert _js_file(attach_path, "highcharts.js").exists()


def test_heads_01(make_html, attach_path) -> None:
    text = """(:htmlhead:)
excanvas.min.js
(:htmlheadend:)
(:plot:)"""

    result = make_html(text)

    assert '<div id="graph-0" style="width:700px; height:300px;"></div>' in result

    assert 'excanvas.min.js">' not in result
    assert 'jquery.min.js">' in result
    assert 'highcharts.js">' in result

    assert "$('#graph-0').highcharts({" in result

    assert not _js_file(attach_path, "excanvas.min.js").exists()
    assert _js_file(attach_path, "jquery.min.js").exists()
    assert _js_file(attach_path, "highcharts.js").exists()


def test_heads_02(make_html, attach_path) -> None:
    text = """(:htmlhead:)
jquery.min.js
(:htmlheadend:)
(:plot:)"""

    result = make_html(text)

    assert '<div id="graph-0" style="width:700px; height:300px;"></div>' in result

    assert 'excanvas.min.js">' in result
    assert 'jquery.min.js">' not in result
    assert 'highcharts.js">' in result

    assert "$('#graph-0').highcharts({" in result

    assert _js_file(attach_path, "excanvas.min.js").exists()
    assert not _js_file(attach_path, "jquery.min.js").exists()
    assert _js_file(attach_path, "highcharts.js").exists()


def test_heads_03(make_html, attach_path) -> None:
    text = """(:htmlhead:)
highcharts.js
(:htmlheadend:)
(:plot:)"""

    result = make_html(text)

    assert '<div id="graph-0" style="width:700px; height:300px;"></div>' in result

    assert 'excanvas.min.js">' in result
    assert 'jquery.min.js">' in result
    assert 'highcharts.js">' not in result

    assert "$('#graph-0').highcharts({" in result

    assert _js_file(attach_path, "excanvas.min.js").exists()
    assert _js_file(attach_path, "jquery.min.js").exists()
    assert not _js_file(attach_path, "highcharts.js").exists()


def test_heads_04(make_html, attach_path) -> None:
    text = """(:htmlhead:)
excanvas.min.js
jquery.min.js
highcharts.js
(:htmlheadend:)
(:plot:)"""

    result = make_html(text)

    assert '<div id="graph-0" style="width:700px; height:300px;"></div>' in result

    assert 'excanvas.min.js">' not in result
    assert 'jquery.min.js">' not in result
    assert 'highcharts.js">' not in result

    assert "$('#graph-0').highcharts({" in result

    assert not _js_file(attach_path, "excanvas.min.js").exists()
    assert not _js_file(attach_path, "jquery.min.js").exists()
    assert not _js_file(attach_path, "highcharts.js").exists()


def test_data_01(make_html) -> None:
    text = """(:plot:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text = "[0, 10.0], [1, 20.0], [2, 30.0], [3, 40.0]"

    assert text in result


def test_data_02(make_html) -> None:
    text = """(:plot:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"

    assert text in result


def test_xcol_01(make_html) -> None:
    text = """(:plot curve.xcol="number":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0, 10.0], [1, 20.0], [2, 30.0], [3, 40.0]"

    assert text in result


def test_xcol_02(make_html) -> None:
    text = """(:plot curve.xcol="  number  ":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0, 10.0], [1, 20.0], [2, 30.0], [3, 40.0]"

    assert text in result


def test_xcol_03(make_html) -> None:
    text = """(:plot curve.xcol=10:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_xcol_04(make_html) -> None:
    text = """(:plot curve.xcol=" 10 ":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_xcol_05(make_html) -> None:
    text = """(:plot curve.xcol=1:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"

    assert text in result


def test_xcol_06(make_html) -> None:
    text = """(:plot curve.xcol=2:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[10.0, 10.0], [20.0, 20.0], [30.0, 30.0], [40.0, 40.0]"

    assert text in result


def test_xcol_07(make_html) -> None:
    text = """(:plot curve.xcol="0":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_xcol_08(make_html) -> None:
    text = """(:plot curve.xcol="asdfasdf":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_ycol_01(make_html) -> None:
    text = """(:plot curve.ycol=1:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 0.5], [1.5, 1.5], [2.0, 2.0], [4.0, 4.0]"

    assert text in result


def test_ycol_02(make_html) -> None:
    text = """(:plot curve.ycol=2:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"

    assert text in result


def test_ycol_03(make_html) -> None:
    text = """(:plot curve.ycol=0:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_ycol_04(make_html) -> None:
    text = """(:plot curve.ycol=3:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_ycol_05(make_html) -> None:
    text = """(:plot curve.ycol=30:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_ycol_06(make_html) -> None:
    text = """(:plot curve.ycol="абырвалг":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"data"' not in result
    assert '"series"' not in result


def test_ycol_07(make_html) -> None:
    text = """(:plot curve.ycol=" 2  ":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"

    assert text in result


def test_curves_01(make_html) -> None:
    text = """(:plot curve2.xcol="number":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text1 = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"
    text2 = "[0, 10.0], [1, 20.0], [2, 30.0], [3, 40.0]"

    assert text1 in result
    assert text2 in result


def test_axis_01(make_html) -> None:
    text = """(:plot:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text = '"text": null'

    assert text in result


def test_axis_title_01(make_html) -> None:
    text = """(:plot x.title="Ось X" y.title="Ось Y":)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"text": "\\u041e\\u0441\\u044c X"'
    text2 = '"text": "\\u041e\\u0441\\u044c Y"'

    assert text1 in result
    assert text2 in result


def test_axis_title_02(make_html) -> None:
    text = """(:plot x.title="Ось X":)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"text": "\\u041e\\u0441\\u044c X"'
    text2 = '"text": null'

    assert text1 in result
    assert text2 in result


def test_axis_min_max_01(make_html) -> None:
    text = """(:plot x.min=-2 x.max="5" y.min="-10" y.max="20":)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"min": -2.0'
    text2 = '"max": 5.0'
    text3 = '"min": -10.0'
    text4 = '"max": 20.0'

    assert text1 in result
    assert text2 in result
    assert text3 in result
    assert text4 in result


def test_axis_min_max_02(make_html) -> None:
    text = """(:plot:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    assert '"min"' not in result
    assert '"max"' not in result


def test_axis_min_max_03(make_html) -> None:
    text = """(:plot x.min=-2 x.max="Абырвалг":)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"min": -2.0'

    assert text1 in result
    assert '"max"' not in result


def test_axis_min_max_04(make_html) -> None:
    text = """(:plot x.min="Абырвалг" x.max=-2:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"max": -2.0'

    assert text1 in result
    assert '"min"' not in result


def test_axis_min_max_05(make_html) -> None:
    text = """(:plot x.min = -2.1 x.max = 2.3:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"min": -2.1'
    text2 = '"max": 2.3'

    assert text1 in result
    assert text2 in result


def test_axis_min_max_06(make_html) -> None:
    text = """(:plot
x.min = -0.2
x.max = 0.2
:)
10
20
30
40
(:plotend:)"""

    result = make_html(text)

    text1 = '"min": -0.2'
    text2 = '"max": 0.2'

    assert text1 in result
    assert text2 in result


def test_axis_date_time_01(make_html) -> None:
    text = """(:plot:)
01.01.2014    10
02.03.2014    20
29.05.2014    30
02.06.2015    40
(:plotend:)"""

    result = make_html(text)

    assert '"type"' not in result


def test_axis_date_time_02(make_html) -> None:
    text = """(:plot x.type="datetime":)
01.01.2014    10    01.02.1905
02.03.2014    20    05.12.1905
29.05.2014    30    06.05.1906
02.06.2015    40    17.10.1917
(:plotend:)"""

    result = make_html(text)

    assert '"type": "datetime"' in result


def test_axis_date_time_03(make_html) -> None:
    text = """(:plot y.type="datetime":)
01.01.2014    10    01.02.1905
02.03.2014    20    05.12.1905
29.05.2014    30    06.05.1906
02.06.2015    40    17.10.1917
(:plotend:)"""

    result = make_html(text)

    assert '"type": "datetime"' in result


def test_curve_color_01(make_html) -> None:
    text = """(:plot curve.color="#aabbcc" curve2.color="#001100":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"color": "#aabbcc"' in result
    assert '"color": "#001100"' in result


def test_graph_title_01(make_html) -> None:
    text = """(:plot title="Abyrvalg":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"text": "Abyrvalg"' in result


def test_tooltip_01(make_html) -> None:
    text = """(:plot:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert '"tooltip": {"enabled": false}' in result


def test_tooltip_02(make_html) -> None:
    text = """(:plot tooltip:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert '"tooltip": {"enabled": true}' in result


def test_tooltip_03(make_html) -> None:
    text = """(:plot tooltip=0:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert '"tooltip": {"enabled": false}' in result


def test_tooltip_04(make_html) -> None:
    text = """(:plot tooltip=42:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert '"tooltip": {"enabled": true}' in result


def test_curve_title_01(make_html) -> None:
    text = """(:plot curve.title="abyrvalg":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"name": "abyrvalg"' in result


def test_legend_01(make_html) -> None:
    text = """(:plot:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert (
        '"legend": {"enabled": false, "symbolWidth": 60}' in result
        or '"legend": {"symbolWidth": 60, "enabled": false}' in result
    )


def test_legend_02(make_html) -> None:
    text = """(:plot legend:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert (
        '"legend": {"enabled": true, "symbolWidth": 60}' in result
        or '"legend": {"symbolWidth": 60, "enabled": true}' in result
    )


def test_legend_03(make_html) -> None:
    text = """(:plot legend=0:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert (
        '"legend": {"enabled": false, "symbolWidth": 60}' in result
        or '"legend": {"symbolWidth": 60, "enabled": false}' in result
    )


def test_legend_04(make_html) -> None:
    text = """(:plot legend=42:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)
    assert (
        '"legend": {"enabled": true, "symbolWidth": 60}' in result
        or '"legend": {"symbolWidth": 60, "enabled": true}' in result
    )


def test_skip_rows_01(make_html) -> None:
    text = """(:plot curve.data.skiprows="3":)
Бла-бла-бла
Бла-бла
----
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[0.5, 10.0], [1.5, 20.0], [2.0, 30.0], [4.0, 40.0]"

    assert text in result


def test_skip_rows_02(make_html) -> None:
    text = """(:plot curve.data.skiprows="6":)
Бла-бла-бла
Бла-бла
----
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[4.0, 40.0]"

    assert text in result


def test_skip_rows_03(make_html) -> None:
    text = """(:plot curve.data.skiprows="7":)
Бла-бла-бла
Бла-бла
----
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[4.0, 40.0]"

    assert text not in result


def test_skip_rows_04(make_html) -> None:
    text = """(:plot curve.data.skiprows="70":)
Бла-бла-бла
Бла-бла
----
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    text = "[4.0, 40.0]"

    assert text not in result


def test_curve_hide_01(make_html) -> None:
    text = """(:plot curve.title="abyrvalg" curve.hide :)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"name": "abyrvalg"' not in result


def test_curve_hide_02(make_html) -> None:
    text = """(:plot curve.title="abyrvalg" curve.hide = 0 :)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"name": "abyrvalg"' in result


def test_curve_style_01(make_html) -> None:
    text = """(:plot:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "solid"' in result


def test_curve_style_02(make_html) -> None:
    text = """(:plot curve.style="Dot":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "dot"' in result


def test_curve_style_03(make_html) -> None:
    text = """(:plot curve.style="  Dot  ":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "dot"' in result


def test_curve_style_04(make_html) -> None:
    text = """(:plot curve.style=1:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "solid"' in result


def test_curve_style_05(make_html) -> None:
    text = """(:plot curve.style=5:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "shortdashdot"' in result


def test_curve_style_06(make_html) -> None:
    text = """(:plot curve1.style=auto curve2.style=auto curve3.style=auto:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "solid"' in result
    assert '"dashStyle": "longdash"' in result
    assert '"dashStyle": "shortdash"' in result


def test_curve_style_07(make_html) -> None:
    text = """(:plot curve.style=0:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "longdashdotdot"' in result


def test_curve_style_08(make_html) -> None:
    text = """(:plot curve.style="-1":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "longdashdot"' in result


def test_curve_style_09(make_html) -> None:
    text = """(:plot curve.style=12:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"dashStyle": "solid"' in result


def test_tick_interval_01(make_html) -> None:
    text = """(:plot:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval"' not in result


def test_tick_interval_02(make_html) -> None:
    text = """(:plot x.tickstep="":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval"' not in result


def test_tick_interval_03(make_html) -> None:
    text = """(:plot x.tickstep="sadfasdf":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval"' not in result


def test_tick_interval_04(make_html) -> None:
    text = """(:plot x.tickstep="1":)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval": 1.0' in result


def test_tick_interval_05(make_html) -> None:
    text = """(:plot x.tickstep=-1:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval"' not in result


def test_tick_interval_06(make_html) -> None:
    text = """(:plot x.tickstep=0:)
0.5    10
1.5    20
2.0    30
4.0    40
(:plotend:)"""

    result = make_html(text)

    assert '"tickInterval"' not in result


def test_col_sep_01(make_html) -> None:
    text = """(:plot
curve.data.colsep=",\\s*"
:)
1, 10, 20, 30, 40
2, 11, 22, 31, 41
3, 13, 24, 33, 42
4, 15, 25, 35, 43
5, 16, 26, 36, 44
6, 18, 27, 37, 45
7, 20, 30, 38, 46
8, 20, 30, 38, 46
9, 20, 30, 38, 46
10, 20, 30, 38, 46
(:plotend:)"""

    result = make_html(text)

    assert "10.0" in result
    assert "18.0" in result
    assert "20.0" in result


def test_col_sep_02(make_html) -> None:
    text = """(:plot
curve.data.colsep=","
:)
1, 10, 20, 30, 40
2, 11, 22, 31, 41
3, 13, 24, 33, 42
4, 15, 25, 35, 43
5, 16, 26, 36, 44
6, 18, 27, 37, 45
7, 20, 30, 38, 46
8, 20, 30, 38, 46
9, 20, 30, 38, 46
10, 20, 30, 38, 46
(:plotend:)"""

    result = make_html(text)

    assert "10.0" in result
    assert "18.0" in result
    assert "20.0" in result
