"""Tests related to the creation of a wiki."""

import os
import stat
from collections.abc import Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree, loadNotesTree
from outwiker.core.application import Application
from outwiker.core.attachment import Attachment
from outwiker.core.defines import PAGE_OPT_FILE
from outwiker.pages.html.defines import PAGE_TYPE_STRING as HTML_TS
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.search.defines import PAGE_TYPE_STRING as SEARCH_TS
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.text.defines import PAGE_TYPE_STRING as TEXT_TS
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.defines import PAGE_TYPE_STRING as WIKI_TS
from outwiker.pages.wiki.wikipage import WikiPageFactory


def _get_config_path(page: WikiDocument) -> str:
    """Full path to the configuration file of the page."""
    return os.path.join(page.path, PAGE_OPT_FILE)


class PageUpdateCounter:
    """Counts the onPageUpdate events of the pages."""

    def __init__(self) -> None:
        self.count = 0

    def __call__(self, page, **kwargs) -> None:
        self.count += 1


@pytest.fixture
def application() -> Iterator[Application]:
    """Bare application without initialization, isolated per test."""
    application = Application()
    application.wikiroot = None

    yield application

    application.wikiroot = None


@pytest.fixture
def wiki(tmp_path: Path) -> Iterator[WikiDocument]:
    """Wiki with a tree of text pages, isolated per test."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])

    wikiroot["Страница 1"].content = "1234567"
    wikiroot["Страница 2/Страница 3"].content = "Абырвалг"
    wikiroot["Страница 2/Страница 3/Страница 4"].content = "Тарам-пам-пам"
    wikiroot["Страница 1/Страница 5"].content = "111111"

    wikiroot["Страница 1"].tags = ["метка 1"]
    wikiroot["Страница 2/Страница 3"].tags = ["метка 2", "метка 3"]
    wikiroot["Страница 2/Страница 3/Страница 4"].tags = [
        "метка 1",
        "метка 2",
        "метка 4",
    ]

    wikiroot["Страница 2/Страница 3/Страница 4"].icon = "testdata/images/feed.gif"

    wikiroot["Страница 1"].alias = "page 1"
    wikiroot["Страница 1/Страница 5"].alias = "page 5"
    wikiroot["Страница 2/Страница 3"].alias = "page 3"

    yield wikiroot

    # Make the configuration files writable again so that the
    # temporary directory can be removed.
    for page in (wikiroot, wikiroot["Страница 1"], wikiroot["Страница 2"]):
        if page is not None:
            os.chmod(
                _get_config_path(page),
                stat.S_IRUSR | stat.S_IXUSR | stat.S_IWUSR,
            )


def test_display_subpath(wiki: WikiDocument) -> None:
    assert wiki.display_subpath == "/"

    assert wiki["Страница 1"].display_subpath == "page 1"

    assert wiki["Страница 1/Страница 5"].display_subpath == "page 1/page 5"

    assert wiki["Страница 2/Страница 3"].display_subpath == "Страница 2/page 3"


def test_event_change_content(application: Application, wiki: WikiDocument) -> None:
    counter = PageUpdateCounter()
    application.wikiroot = wiki
    application.onPageUpdate += counter

    wiki["Страница 1"].content = "тарам-там-там"
    assert counter.count == 1

    application.onPageUpdate -= counter


def test_no_event_change_content(application: Application, wiki: WikiDocument) -> None:
    counter = PageUpdateCounter()
    application.onPageUpdate += counter

    wiki["Страница 1"].content = "тарам-там-там"
    assert counter.count == 0

    application.onPageUpdate -= counter


def test_event_change_tags(application: Application, wiki: WikiDocument) -> None:
    counter = PageUpdateCounter()
    application.wikiroot = wiki
    application.onPageUpdate += counter

    wiki["Страница 1"].tags = ["метка 1", "метка 2", "метка 4"]
    assert counter.count == 1

    # The same content
    wiki["Страница 1"].tags = ["метка 1", "метка 2", "метка 4"]
    assert counter.count == 1

    application.onPageUpdate -= counter


def test_no_event_change_tags(application: Application, wiki: WikiDocument) -> None:
    counter = PageUpdateCounter()
    application.onPageUpdate += counter

    wiki["Страница 1"].tags = ["метка 1", "метка 2", "метка 4"]
    assert counter.count == 0

    application.onPageUpdate -= counter


def test_attach_1(wiki: WikiDocument) -> None:
    # Get the path to the attached files without creating the directory
    path = Attachment(wiki["Страница 2"]).getAttachPath()
    # There are no attached files yet, so there is no directory
    assert not os.path.exists(path)


def test_attach_2(wiki: WikiDocument) -> None:
    # Get the path to the attached files without creating the directory
    path = Attachment(wiki["Страница 2"]).getAttachPath(create=False)
    # There are no attached files yet, so there is no directory
    assert not os.path.exists(path)


def test_attach_3(wiki: WikiDocument) -> None:
    # Get the path to the attached files, creating the directory
    path = Attachment(wiki["Страница 2"]).getAttachPath(create=True)
    assert os.path.exists(path)


def test_type_creation(wiki: WikiDocument) -> None:
    text_page = TextPageFactory().create(wiki, "Текстовая страница", [])
    assert TEXT_TS == text_page.getTypeString()

    wiki_page = WikiPageFactory().create(wiki, "Вики-страница", [])
    assert WIKI_TS == wiki_page.getTypeString()

    html_page = HtmlPageFactory().create(wiki, "HTML-страница", [])
    assert HTML_TS == html_page.getTypeString()

    search_page = SearchPageFactory().create(wiki, "Поисковая страница", [])
    assert SEARCH_TS == search_page.getTypeString()


def test_icon(wiki: WikiDocument) -> None:
    loaded_wiki = loadNotesTree(wiki.path)
    assert (
        os.path.basename(loaded_wiki["Страница 2/Страница 3/Страница 4"].icon)
        == "__icon.gif"
    )


def test_replace_icon(wiki: WikiDocument) -> None:
    icons = [
        "testdata/images/icon.gif",
        "testdata/images/icon.png",
        "testdata/images/icon.jpg",
        "testdata/images/icon.ico",
    ]
    loaded_wiki = loadNotesTree(wiki.path)

    loaded_wiki["Страница 1"].icon = icons[3]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.ico"

    loaded_wiki["Страница 1"].icon = icons[1]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.png"

    loaded_wiki["Страница 1"].icon = icons[0]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.gif"

    loaded_wiki["Страница 1"].icon = icons[2]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.jpg"

    loaded_wiki["Страница 1"].icon = icons[3]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.ico"

    loaded_wiki["Страница 1"].icon = icons[0]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.gif"

    loaded_wiki["Страница 1"].icon = icons[1]
    assert os.path.basename(loaded_wiki["Страница 1"].icon) == "__icon.png"


def test_tags(wiki: WikiDocument) -> None:
    loaded_wiki = loadNotesTree(wiki.path)
    assert "метка 1" in loaded_wiki["Страница 1"].tags
    assert len(loaded_wiki["Страница 1"].tags) == 1

    assert "метка 2" in loaded_wiki["Страница 2/Страница 3"].tags
    assert "метка 3" in loaded_wiki["Страница 2/Страница 3"].tags
    assert len(loaded_wiki["Страница 2/Страница 3"].tags) == 2

    assert "метка 1" in loaded_wiki["Страница 2/Страница 3/Страница 4"].tags
    assert "метка 2" in loaded_wiki["Страница 2/Страница 3/Страница 4"].tags
    assert "метка 4" in loaded_wiki["Страница 2/Страница 3/Страница 4"].tags

    assert len(loaded_wiki["Страница 2/Страница 3/Страница 4"].tags) == 3


def test_creation(wiki: WikiDocument) -> None:
    assert os.path.exists(wiki.path)
    assert os.path.exists(os.path.join(wiki.path, PAGE_OPT_FILE))


def test_invalid_page_name(wiki: WikiDocument) -> None:
    children = len(wiki.children)
    with pytest.raises(Exception) as exc_info:
        TextPageFactory.create(wiki, "+*5name:/\0", [])

    assert exc_info.type is not None
    assert len(wiki.children) == children


def test_page_create(wiki: WikiDocument) -> None:
    loaded_wiki = loadNotesTree(wiki.path)
    assert loaded_wiki["Страница 1"].title == "Страница 1"
    assert loaded_wiki["Страница 2"].title == "Страница 2"
    assert loaded_wiki["Страница 2/Страница 3"].title == "Страница 3"


def test_create_text_content(wiki: WikiDocument) -> None:
    loaded_wiki = loadNotesTree(wiki.path)
    assert loaded_wiki["Страница 1"].content == "1234567"
    assert loaded_wiki["Страница 2/Страница 3"].content == "Абырвалг"
    assert loaded_wiki["Страница 2/Страница 3/Страница 4"].content == "Тарам-пам-пам"
    assert loaded_wiki["Страница 1/Страница 5"].content == "111111"


def test_selection_1(wiki: WikiDocument) -> None:
    wiki.selectedPage = wiki["Страница 2/Страница 3"]
    assert wiki.selectedPage == wiki["Страница 2/Страница 3"]


def test_selection_3(wiki: WikiDocument) -> None:
    wiki.selectedPage = None
    wiki2 = loadNotesTree(wiki.path)

    assert wiki2.selectedPage is None


def test_selection_5(wiki: WikiDocument) -> None:
    wiki.selectedPage = wiki["Страница 2/Страница 3"]
    wiki["Страница 2"].remove()

    wiki2 = loadNotesTree(wiki.path)

    assert wiki2.selectedPage is None


def test_read_only_01(wiki: WikiDocument) -> None:
    os.chmod(
        _get_config_path(wiki["Страница 1"]),
        stat.S_IRUSR | stat.S_IXUSR,
    )

    wiki2 = loadNotesTree(wiki.path)
    assert wiki2["Страница 1"].readonly
    assert not wiki2["Страница 1/Страница 5"].readonly
    assert not wiki2["Страница 2"].readonly


def test_read_only_02(wiki: WikiDocument) -> None:
    os.chmod(_get_config_path(wiki), stat.S_IRUSR | stat.S_IXUSR)

    wiki2 = loadNotesTree(wiki.path)
    assert wiki2["Страница 1"].readonly
    assert wiki2["Страница 1/Страница 5"].readonly
    assert wiki2["Страница 2"].readonly


def test_read_only_03(wiki: WikiDocument) -> None:
    os.chmod(
        _get_config_path(wiki["Страница 2"]),
        stat.S_IRUSR | stat.S_IXUSR,
    )

    wiki2 = loadNotesTree(wiki.path)
    assert wiki2["Страница 2"].readonly
    assert not wiki2["Страница 2/Страница 3"].readonly
    assert not wiki2["Страница 2/Страница 3/Страница 4"].readonly
