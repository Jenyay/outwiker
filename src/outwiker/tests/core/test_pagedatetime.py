"""Tests for the page datetime attribute."""

import datetime
import time
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.core.attachment import Attachment
from outwiker.core.config import PageConfig
from outwiker.core.style import Style
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def max_delta() -> datetime.timedelta:
    """Maximum acceptable discrepancy when computing page time."""
    return datetime.timedelta(seconds=5)


def test_delete_date(wikiroot: WikiDocument, tmp_path: Path) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].params.remove_option(
        PageConfig.sectionName, PageConfig.datetimeParamName
    )
    wikiroot = loadNotesTree(tmp_path)
    assert wikiroot["Страница 1"].datetime is None


def test_create_date_01(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    now = datetime.datetime.now()
    TextPageFactory().create(wikiroot, "Страница 1", [])

    assert wikiroot["Страница 1"].datetime is not None
    assert wikiroot["Страница 1"].creationdatetime is not None

    delta = now - wikiroot["Страница 1"].datetime
    assert delta < max_delta

    delta = now - wikiroot["Страница 1"].creationdatetime
    assert delta < max_delta


def test_create_date_02(wikiroot: WikiDocument) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])

    time.sleep(0.1)
    page.content = "Абырвалг"

    assert page.datetime != page.creationdatetime


def test_create_date_03(wikiroot: WikiDocument, tmp_path: Path) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    creation_datetime = page.creationdatetime

    time.sleep(0.1)

    newwiki = loadNotesTree(tmp_path, False)
    assert creation_datetime == newwiki["Страница 1"].creationdatetime


def test_create_date_04(wikiroot: WikiDocument, tmp_path: Path) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    creation_datetime = page.creationdatetime

    time.sleep(0.1)

    newwiki = loadNotesTree(tmp_path, False)
    newwiki["Страница 1"].content = "Абырвалг"

    assert creation_datetime == newwiki["Страница 1"].creationdatetime


def test_create_date_05(wikiroot: WikiDocument, tmp_path: Path) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    creation_datetime = page.creationdatetime

    time.sleep(0.1)
    page.content = "111"

    newwiki = loadNotesTree(tmp_path, False)
    newwiki["Страница 1"].content = "Абырвалг"

    assert creation_datetime == newwiki["Страница 1"].creationdatetime


def test_create_date_06(wikiroot: WikiDocument, tmp_path: Path) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    page.params.creationDatetimeOption.remove_option()

    date = page.datetime

    newwiki = loadNotesTree(tmp_path, False)
    assert newwiki["Страница 1"].creationdatetime == date
    assert newwiki["Страница 1"].params.creationDatetimeOption.value == date


def test_create_date_readonly(wikiroot: WikiDocument, tmp_path: Path) -> None:
    page = TextPageFactory().create(wikiroot, "Страница 1", [])
    page.params.creationDatetimeOption.remove_option()

    date = page.datetime

    newwiki = loadNotesTree(tmp_path, True)
    assert newwiki["Страница 1"].creationdatetime == date
    assert newwiki["Страница 1"].params.creationDatetimeOption.value is None


def test_set_date(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    newdate = datetime.datetime(2012, 8, 24)
    wikiroot["Страница 1"].datetime = newdate

    assert wikiroot["Страница 1"].datetime == newdate


def test_change_content(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    newdate = datetime.datetime(2012, 8, 24)
    wikiroot["Страница 1"].datetime = newdate

    assert wikiroot["Страница 1"].datetime == newdate

    wikiroot["Страница 1"].content = "бла-бла-бла"

    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta


def test_load_wiki(wikiroot: WikiDocument, tmp_path: Path) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    newdate = datetime.datetime(2012, 8, 24)
    wikiroot["Страница 1"].datetime = newdate

    newroot = loadNotesTree(tmp_path)
    assert newroot["Страница 1"].datetime == newdate


def test_old_content(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    newdate = datetime.datetime(2012, 8, 24)
    newcontent = "Бла-бла-бла"
    newcontent2 = "Бла-бла-бла-бла-бла"
    now = datetime.datetime.now()

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = newcontent
    wikiroot["Страница 1"].datetime = newdate

    wikiroot["Страница 1"].content = newcontent
    assert wikiroot["Страница 1"].datetime == newdate

    wikiroot["Страница 1"].content = newcontent2

    delta = now - wikiroot["Страница 1"].datetime
    assert delta < max_delta


def test_save_page(wikiroot: WikiDocument) -> None:
    newdate = datetime.datetime(2012, 8, 24)

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = "Бла-бла-бла"
    wikiroot["Страница 1"].datetime = newdate

    wikiroot["Страница 1"].save()
    assert wikiroot["Страница 1"].datetime == newdate


def test_change_order(wikiroot: WikiDocument) -> None:
    newdate = datetime.datetime(2012, 8, 24)

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = "Бла-бла-бла"

    wikiroot["Страница 1"].datetime = newdate

    TextPageFactory().create(wikiroot, "Страница 2", [])
    wikiroot["Страница 2"].content = "Бла-бла"

    assert wikiroot["Страница 1"].datetime == newdate

    wikiroot["Страница 1"].order += 1
    assert wikiroot["Страница 1"].datetime == newdate


def test_change_icon(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    newdate = datetime.datetime(2012, 8, 24)

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].datetime = newdate

    assert wikiroot["Страница 1"].datetime == newdate

    wikiroot["Страница 1"].icon = "testdata/images/feed.gif"

    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta


def test_change_tags(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    newdate = datetime.datetime(2012, 8, 24)

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].datetime = newdate

    assert wikiroot["Страница 1"].datetime == newdate

    # Set new tags
    wikiroot["Страница 1"].tags = ["тег 1", "тег 2", "тег 3"]
    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta

    # Change the tags to the same ones
    wikiroot["Страница 1"].datetime = newdate
    wikiroot["Страница 1"].tags = ["тег 3", "тег 1", "тег 2"]
    assert wikiroot["Страница 1"].datetime == newdate

    # Remove the tags
    wikiroot["Страница 1"].tags = []
    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta


def test_change_style(wikiroot: WikiDocument, max_delta: datetime.timedelta) -> None:
    example_style_dir = "testdata/styles/example_jblog/example_jblog"
    newdate = datetime.datetime(2012, 8, 24)

    HtmlPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].datetime = newdate

    style = Style()
    style.setPageStyle(wikiroot["Страница 1"], example_style_dir)

    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta


def test_child(wikiroot: WikiDocument) -> None:
    """Check that adding a child page does not change the modification date."""
    newdate = datetime.datetime(2012, 8, 24)
    newcontent = "Бла-бла-бла"

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = newcontent
    wikiroot["Страница 1"].datetime = newdate
    assert wikiroot["Страница 1"].datetime == newdate

    TextPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    assert wikiroot["Страница 1"].datetime == newdate

    wikiroot["Страница 1/Страница 2"].content = "Бла-бла"
    assert wikiroot["Страница 1"].datetime == newdate


def test_attachment(
    wikiroot: WikiDocument,
    samplefiles_path: Path,
    max_delta: datetime.timedelta,
) -> None:
    newdate = datetime.datetime(2012, 8, 24)
    newcontent = "Бла-бла-бла"

    TextPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = newcontent
    wikiroot["Страница 1"].datetime = newdate
    assert wikiroot["Страница 1"].datetime == newdate

    # Attach a file - the page date should change
    Attachment(wikiroot["Страница 1"]).attach([samplefiles_path / "first.jpg"])

    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
    assert delta < max_delta

    wikiroot["Страница 1"].datetime = newdate

    # Remove the file - the page date should change
    Attachment(wikiroot["Страница 1"]).removeAttach(["first.jpg"])
    delta = datetime.datetime.now() - wikiroot["Страница 1"].datetime
