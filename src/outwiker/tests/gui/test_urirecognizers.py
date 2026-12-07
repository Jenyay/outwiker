"""Tests for the recognizers of the links inside the HTML page."""

from collections.abc import Iterator
from pathlib import Path

import pytest

import outwiker.gui.urirecognizers as ur
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.application import Application
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wiki(application: Application, wikiroot: WikiDocument) -> Iterator[WikiDocument]:
    """
    Wiki with two root pages and a subpage, the first root page is selected.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    page_1 = TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(page_1, "Подстраница 1", [])

    application.wikiroot = wikiroot
    application.selectedPage = page_1

    yield wikiroot

    application.selectedPage = None
    application.wikiroot = None


@pytest.fixture
def page_1(wiki: WikiDocument) -> WikiPage:
    """Selected root page of the wiki."""
    return wiki["Страница 1"]


@pytest.fixture
def page_2(wiki: WikiDocument) -> WikiPage:
    """Second root page of the wiki."""
    return wiki["Страница 2"]


@pytest.fixture
def page_1_1(page_1: WikiPage) -> WikiPage:
    """Subpage of the selected page."""
    return page_1["Подстраница 1"]


def _get_base_path_ie(page: WikiPage) -> str:
    """Path to the HTML file of the page as the IE browser sees it."""
    return str(Path(page.path, "__content.html")).replace("\\", "/")


def _get_base_path_webkit(page: WikiPage) -> str:
    """Path to the page directory as the WebKit browser sees it."""
    return page.path


def test_recognize_url_http():
    href = "http://jenyay.net"
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result == href


def test_recognize_url_https():
    href = "https://jenyay.net"
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result == href


def test_recognize_url_mailto():
    href = "mailto:example@example.com"
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result == href


def test_recognize_url_ftp():
    href = "ftp://jenyay.net"
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result == href


def test_recognize_url_invalid():
    href = "page://jenyay.net"
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_url_none():
    href = None
    recognizer = ur.URLRecognizer("")

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_ie_none():
    href = None
    basepath = "c:/tmp/__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_webkit_none():
    href = None
    basepath = "/tmp"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_ie_empty():
    href = ""
    basepath = "c:/tmp/__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_webkit_empty():
    href = ""
    basepath = "/tmp"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_ie_not():
    href = "c:/tmp/__content.html"
    basepath = "c:/tmp/__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_webkit_not():
    href = "/tmp/"
    basepath = "/tmp"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result is None


def test_recognize_anchor_ie_anchor_01():
    href = "c:/tmp/__content.html#anchor"
    basepath = "c:/tmp/__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_ie_anchor_02():
    href = "c:/tmp/__content.html#anchor"
    basepath = "c:\\tmp\\__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_ie_anchor_03():
    href = "c:/tmp/__content.html#anchor"
    basepath = "c:\\tmp\\__content.html#oldanchor"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_webkit_anchor_1():
    href = "/tmp/#anchor"
    basepath = "/tmp"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_webkit_anchor_2():
    href = "/tmp/#anchor"
    basepath = "/tmp/"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_webkit_anchor_3():
    href = "file:///tmp/#anchor"
    basepath = "/tmp/"
    recognizer = ur.AnchorRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_ie_page_protocol():
    href = "page://qqqqq/#anchor"
    basepath = "c:/tmp/__content.html"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_anchor_webkit_page_protocol():
    href = "page://qqqqq/#anchor"
    basepath = "/tmp"
    recognizer = ur.AnchorRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == "#anchor"


def test_recognize_file_ie_absolute_path():
    href = "testdata/images/16x16.png"
    basepath = "c:/tmp/__content.html"
    recognizer = ur.FileRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path(href).resolve())


def test_recognize_file_webkit_absolute_path_01():
    href = "testdata/images/16x16.png"
    basepath = "/tmp"
    recognizer = ur.FileRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path(href).resolve())


def test_recognize_file_webkit_absolute_path_02():
    href = "file://testdata/images/16x16.png"
    basepath = "/tmp"
    recognizer = ur.FileRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path("testdata/images/16x16.png").resolve())


def test_recognize_file_ie_relative_path_01():
    href = "16x16.png"
    basepath = "testdata/images"
    recognizer = ur.FileRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path(basepath, href).resolve())


def test_recognize_file_ie_relative_path_02():
    href = "16x16.png"
    basepath = "testdata/images/__init__.py"
    recognizer = ur.FileRecognizerIE(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path("testdata/images/16x16.png").resolve())


def test_recognize_file_webkit_relative_path():
    href = "16x16.png"
    basepath = "testdata/images"
    recognizer = ur.FileRecognizerWebKit(basepath)

    result = recognizer.recognize(href)
    assert result == str(Path(basepath, href).resolve())


def test_page_protocol_webkit_none(application: Application, page_1: WikiPage) -> None:
    """The WebKit recognizer ignores the link to an unknown page."""
    href = "page://invalid"
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result is None


def test_page_protocol_ie_none(application: Application, page_1: WikiPage) -> None:
    """The IE recognizer ignores the link to an unknown page."""
    href = "page://invalid"
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result is None


def test_page_protocol_webkit_01(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The WebKit recognizer finds the page by its uid."""
    href = "page://" + page_2.getUid()
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_protocol_ie_01(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The IE recognizer finds the page by its uid."""
    href = "page://" + page_2.getUid()
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_protocol_webkit_02(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The WebKit recognizer finds the root page by its title."""
    href = "page://" + page_2.title
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_protocol_ie_02(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The IE recognizer finds the root page by its title."""
    basepath = _get_base_path_ie(page_1)
    href = "page://" + page_2.title
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_protocol_webkit_03(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The WebKit recognizer finds the subpage by its title."""
    href = "page://" + page_1_1.title
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_protocol_ie_03(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The IE recognizer finds the subpage by its title."""
    href = "page://" + page_1_1.title
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_protocol_webkit_04(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The WebKit recognizer finds the subpage by the path of the titles."""
    href = f"page://{page_1.title}/{page_1_1.title}"
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_protocol_ie_04(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The IE recognizer finds the subpage by the path of the titles."""
    href = f"page://{page_1.title}/{page_1_1.title}"
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_webkit_none(application: Application, page_1: WikiPage) -> None:
    """The WebKit recognizer ignores a link that is not a page path."""
    href = "invalid page"
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result is None


def test_page_path_ie_none(application: Application, page_1: WikiPage) -> None:
    """The IE recognizer ignores a link that is not a page path."""
    href = "invalid page"
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result is None


def test_page_path_webkit_01(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The WebKit recognizer finds the root page by its subpath."""
    href = page_2.subpath
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_path_ie_01(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The IE recognizer finds the root page by its subpath."""
    href = page_2.subpath
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_path_webkit_02(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The WebKit recognizer finds the root page by the subpath with a slash."""
    href = "/" + page_2.subpath
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_path_ie_02(
    application: Application, page_1: WikiPage, page_2: WikiPage
) -> None:
    """The IE recognizer finds the root page by the subpath with a slash."""
    href = "/" + page_2.subpath
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_2


def test_page_path_webkit_03(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The WebKit recognizer finds the subpage by its subpath."""
    href = page_1_1.subpath
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_ie_03(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The IE recognizer finds the subpage by its subpath."""
    href = page_1_1.subpath
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_webkit_04(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The WebKit recognizer finds the subpage by the subpath with a slash."""
    href = "/" + page_1_1.subpath
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_ie_04(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The IE recognizer finds the subpage by the subpath with a slash."""
    href = "/" + page_1_1.subpath
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_webkit_05(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The WebKit recognizer finds the subpage relative to the selected page."""
    href = page_1_1.title
    basepath = _get_base_path_webkit(page_1)
    recognizer = ur.PageRecognizerWebKit(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1


def test_page_path_ie_05(
    application: Application, page_1: WikiPage, page_1_1: WikiPage
) -> None:
    """The IE recognizer finds the subpage relative to the selected page."""
    href = page_1_1.title
    basepath = _get_base_path_ie(page_1)
    recognizer = ur.PageRecognizerIE(basepath, application)

    result = recognizer.recognize(href)
    assert result == page_1_1
