"""Tests for the graph builder of the DataGraph plugin."""

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.attachment import Attachment
from outwiker.api.core.tree import WikiPage, createNotesTree
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(scope="module")
def graph_builder(plugin_loader: PluginsLoader) -> Any:
    """GraphBuilder of the plugin (importable only after loading the plugin)."""
    from datagraph.graphbuilder import GraphBuilder

    return GraphBuilder


@pytest.fixture
def page(tmp_path: Path) -> WikiPage:
    """Wiki page the graphs are built for."""
    wikiroot = createNotesTree(tmp_path / "wiki")
    return WikiPageFactory().create(wikiroot, "Страница 1", [])


@pytest.fixture
def attach_data(page: WikiPage, tmp_path: Path) -> Callable[[str], str]:
    """Factory attaching a file with the given content to the page."""

    def _attach(data: str, name: str = "data.txt") -> str:
        path = tmp_path / name
        path.write_text(data, encoding="utf-8")
        Attachment(page).attach([str(path)])
        return name

    return _attach


def test_empty(graph_builder: Any) -> None:
    default_width = "700"
    default_height = "300"

    builder = graph_builder({}, "", None)
    graph = builder.graph

    assert graph.getProperty("width", 0) == default_width
    assert graph.getProperty("height", 0) == default_height

    assert graph.getProperty("Width", 0) == default_width
    assert graph.getProperty("HEIGHT", 0) == default_height

    assert graph.getObject("curve") is not None
    assert graph.getObject("curve1") is not None


def test_graph_properties(graph_builder: Any) -> None:
    params = {
        "width": 100,
        "height": 150,
        "render": "highchart",
        # invalid values
        "pane": "Бла-бла-бла",
        "abyrvalg": "Абырвалг",
        "Абырвалг": "Главрыба",
        "qwerty.qw": 42,
        "qwerty.qw.sss": 42,
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getProperty("width", 0) == 100
    assert graph.getProperty("height", 0) == 150
    assert graph.getProperty("render", "") == "highchart"

    assert graph.getProperty("abyrvalg", None) == "Абырвалг"
    assert graph.getProperty("Абырвалг", None) == "Главрыба"


def test_curves_count_01(graph_builder: Any) -> None:
    params = {"curve2": "Абырвалг", "curve3": "Абырвалг", "curve23sdf": ""}

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getObject("curve2") is None
    assert graph.getObject("curve3") is None
    assert graph.getObject("curve23sdf") is None


def test_curves_count_02(graph_builder: Any) -> None:
    params = {
        "curve.property": "Абырвалг",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getObject("curve") is not None
    assert graph.getObject("curve1") is not None


def test_curves_count_03(graph_builder: Any) -> None:
    params = {
        "curve1.property": "Абырвалг",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getObject("curve") is not None
    assert graph.getObject("curve1") is not None


def test_curves_count_04(graph_builder: Any) -> None:
    params = {
        "curve2.property": "Абырвалг",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getObject("curve") is not None
    assert graph.getObject("curve1") is not None
    assert graph.getObject("curve2") is not None


def test_curves_count_05(graph_builder: Any) -> None:
    params = {
        "curve2.property": "Абырвалг",
        "curve10.property": "Абырвалг10",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    assert graph.getObject("curve") is not None
    assert graph.getObject("curve10") is not None
    assert graph.getObject("curve10").getProperty("property", None) == "Абырвалг10"


def test_curve_properties_01(graph_builder: Any) -> None:
    params = {
        "curve.property": "Абырвалг",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph
    curve = graph.getObject("curve")
    curve1 = graph.getObject("curve1")

    assert curve == curve1
    assert curve.getProperty("property", None) == "Абырвалг"

    assert curve.getProperty("xcol", 42) is None
    assert curve.getProperty("ycol", 42) is None
    assert curve.getProperty("data", 42) is None


def test_curve_data_01(graph_builder: Any) -> None:
    params = {
        "curve.data.colsep": ",",
        "curve.data.coltype1": "datetime",
        "curve.data.coltype3": "float",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph
    curve = graph.getObject("curve")

    assert curve is not None
    assert curve.getProperty("data", "xxx") is None

    data = curve.getObject("data")
    assert data is not None

    assert data.getProperty("colsep", None) == ","
    assert data.getProperty("coltype1", None) == "datetime"
    assert data.getProperty("coltype3", None) == "float"


def test_curve_data_02(graph_builder: Any) -> None:
    content = """123
456
789"""

    builder = graph_builder({}, content, None)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == [["123"], ["456"], ["789"]]


def test_curve_data_03(graph_builder: Any) -> None:
    content = """123    111
456    222
789    333"""

    builder = graph_builder({}, content, None)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == [
        ["123", "111"],
        ["456", "222"],
        ["789", "333"],
    ]


def test_curve_attach_data_01(
    graph_builder: Any,
    page: WikiPage,
    attach_data: Callable[[str], str],
) -> None:
    data = """123
456
789"""

    attachname = attach_data(data)
    params = {
        "curve.data": f"Attach:{attachname}",
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == [["123"], ["456"], ["789"]]


def test_curve_attach_data_02(
    graph_builder: Any,
    page: WikiPage,
    attach_data: Callable[[str], str],
) -> None:
    data = """123
456
789"""

    attachname = attach_data(data)
    params = {
        "curve.data": attachname,
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == [["123"], ["456"], ["789"]]


def test_curve_attach_data_03(graph_builder: Any, page: WikiPage) -> None:
    params = {
        "curve.data": "invalid_fname.txt",
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == []


def test_curve_attach_data_04(
    graph_builder: Any,
    page: WikiPage,
    attach_data: Callable[[str], str],
) -> None:
    data = """123    111
456    222
789    333"""

    attachname = attach_data(data)
    params = {
        "curve.data": f"Attach:{attachname}",
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == [
        ["123", "111"],
        ["456", "222"],
        ["789", "333"],
    ]


def test_curve_attach_invalid_01(graph_builder: Any, page: WikiPage) -> None:
    params = {
        "curve.data": "Attach:invalid_fname.txt",
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph
    curve = graph.getObject("curve")

    curve_data = curve.getObject("data")

    assert curve_data is not None
    assert curve_data.getSource() is not None
    assert list(curve_data.getRowsIterator()) == []


def test_curves_01(graph_builder: Any, page: WikiPage) -> None:
    builder = graph_builder({}, "", page)
    graph = builder.graph

    curves = graph.getCurves()

    assert len(curves) == 1


def test_curves_02(graph_builder: Any, page: WikiPage) -> None:
    params = {"curve.data": "Attach:fname.txt"}

    builder = graph_builder(params, "", page)
    graph = builder.graph

    curves = graph.getCurves()

    assert len(curves) == 1


def test_curves_03(graph_builder: Any, page: WikiPage) -> None:
    params = {"curve1.data": "Attach:fname.txt"}

    builder = graph_builder(params, "", page)
    graph = builder.graph

    curves = graph.getCurves()

    assert len(curves) == 1


def test_curves_04(graph_builder: Any, page: WikiPage) -> None:
    params = {"curve2.data": "Attach:fname.txt"}

    builder = graph_builder(params, "", page)
    graph = builder.graph

    curves = graph.getCurves()

    assert len(curves) == 2


def test_curves_05(graph_builder: Any, page: WikiPage) -> None:
    params = {
        "curve2.title": "curve2",
        "curve1.title": "curve1",
        "curve6.title": "curve6",
        "curve3.title": "curve3",
    }

    builder = graph_builder(params, "", page)
    graph = builder.graph

    curves = graph.getCurves()

    assert len(curves) == 4
    assert curves[0].getProperty("title", "") == "curve1"
    assert curves[1].getProperty("title", "") == "curve2"
    assert curves[2].getProperty("title", "") == "curve3"
    assert curves[3].getProperty("title", "") == "curve6"


def test_axis_01(graph_builder: Any) -> None:
    params = {
        "x.min": "1.5",
        "y.max": "2.5",
        "x.title": "Абырвалг",
        "y.type": "datetime",
    }

    builder = graph_builder(params, "", None)
    graph = builder.graph

    xaxis = graph.getObject("x")
    yaxis = graph.getObject("y")

    assert xaxis is not None
    assert yaxis is not None

    assert xaxis.getProperty("min", None) == "1.5"
    assert yaxis.getProperty("max", None) == "2.5"
    assert xaxis.getProperty("title", None) == "Абырвалг"
    assert yaxis.getProperty("type", None) == "datetime"
