"""Tests for the Statistics plugin: the statistics of the whole tree."""

import datetime
from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.attachment import Attachment
from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(scope="module")
def tree_stat_class(plugin_loader: PluginsLoader) -> Any:
    """Statistics of the whole tree (importable only after loading the plugin)."""
    from statistics_ow.treestat import TreeStat

    return TreeStat


@pytest.fixture(scope="module")
def sample_files(samplefiles_path: Path) -> list[Path]:
    """Files attached to the pages by the attachment tests."""
    names = ["accept.png", "add.png", "anchor.png", "dir"]
    return [samplefiles_path / name for name in names]


@pytest.fixture
def wikiroot(tmp_path: Path) -> WikiDocument:
    """Empty wiki in a temporary directory."""
    return createNotesTree(tmp_path)


def test_page_count_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The wiki with one page has the page count 1."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.pageCount == 1


def test_page_count_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The page count of a single page is 1."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    testPage = wikiroot["Страница 1"]

    treeStat = tree_stat_class(testPage)

    assert treeStat.pageCount == 1


def test_page_count_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The wiki with three pages has the page count 3."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot, "Страница 2", [])
    WikiPageFactory().create(wikiroot, "Страница 3", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.pageCount == 3


def test_page_count_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The nested pages are counted."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.pageCount == 3


def test_page_count_5(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The pages of the whole wiki are counted."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 5", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.pageCount == 5


def test_max_depth_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The maximum depth of the wiki with one page is 1."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.maxDepth) == 1

    assert treeStat.maxDepth[0][0] == 1
    assert treeStat.maxDepth[0][1] == wikiroot["Страница 1"]


def test_max_depth_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The maximum depth of the wiki with two nested pages is 2."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.maxDepth) == 1
    assert treeStat.maxDepth[0][0] == 2
    assert treeStat.maxDepth[0][1] == wikiroot["Страница 1/Страница 2"]


def test_max_depth_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The pages of the same depth are in the maximum depth list."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot, "Страница 2", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.maxDepth) == 2
    assert treeStat.maxDepth[0][0] == 1


def test_max_depth_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The maximum depth is the depth of the deepest page."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 5", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.maxDepth) == 1
    assert treeStat.maxDepth[0][0] == 3
    assert treeStat.maxDepth[0][1] == wikiroot["Страница 1/Страница 2/Страница 3"]


def test_max_depth_5(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The empty wiki has no pages at the maximum depth."""
    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.maxDepth) == 0


def test_tags_count_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The wiki without tags has no tags."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.tagsCount == 0


def test_tags_count_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """A page with one tag adds one tag."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["Тег 1"])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.tagsCount == 1


def test_tags_count_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The three tags of a page are counted."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["Тег 1", "Тег 2", "Тег 3"])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.tagsCount == 3


def test_tags_count_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The tags of the whole wiki are counted."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["Тег 1", "Тег 2", "Тег 3"])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", ["Тег 4"])
    WikiPageFactory().create(
        wikiroot["Страница 1/Страница 2"], "Страница 3", ["Тег 1", "Тег 2"]
    )
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 5", [])

    treeStat = tree_stat_class(wikiroot)

    assert treeStat.tagsCount == 4


def test_frequent_tags_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The wiki without tags has no frequent tags."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.frequentTags) == 0


def test_frequent_tags_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The only tag is the most frequent one."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["тег 1"])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.frequentTags) == 1
    assert treeStat.frequentTags[0][0] == "тег 1"
    assert treeStat.frequentTags[0][1] == 1


def test_frequent_tags_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The two different tags are the frequent tags."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["тег 1", "тег2"])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.frequentTags) == 2


def test_frequent_tags_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The frequent tags are sorted by the number of pages."""
    WikiPageFactory().create(wikiroot, "Страница 1", ["тег 1", "тег 2", "тег 3"])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", ["тег 1", "тег 3"])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", ["тег 3"])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 5", [])

    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.frequentTags) == 3
    assert treeStat.frequentTags[0][0] == "тег 3"
    assert treeStat.frequentTags[0][1] == 3

    assert treeStat.frequentTags[1][0] == "тег 1"
    assert treeStat.frequentTags[1][1] == 2

    assert treeStat.frequentTags[2][0] == "тег 2"
    assert treeStat.frequentTags[2][1] == 1


def test_page_date_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The empty wiki has no pages sorted by the date."""
    treeStat = tree_stat_class(wikiroot)

    assert len(treeStat.pageDate) == 0


def test_page_date_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The page is the only page sorted by the date."""
    treeStat = tree_stat_class(wikiroot)
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    assert len(treeStat.pageDate) == 1
    assert treeStat.pageDate[0] == wikiroot["Страница 1"]


def test_page_date_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The pages are sorted by the date, the newest page is first."""
    treeStat = tree_stat_class(wikiroot)
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])

    wikiroot["Страница 1"].datetime = datetime.datetime(2013, 4, 23)
    wikiroot["Страница 1/Страница 2"].datetime = datetime.datetime(2013, 4, 20)
    wikiroot["Страница 1/Страница 2/Страница 3"].datetime = datetime.datetime(
        2013, 4, 30
    )

    assert len(treeStat.pageDate) == 3
    assert treeStat.pageDate[0] == wikiroot["Страница 1/Страница 2/Страница 3"]
    assert treeStat.pageDate[1] == wikiroot["Страница 1"]
    assert treeStat.pageDate[2] == wikiroot["Страница 1/Страница 2"]


def test_page_date_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The pages are sorted by the date, the newest page is first."""
    treeStat = tree_stat_class(wikiroot)
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    WikiPageFactory().create(wikiroot["Страница 4"], "Страница 5", [])

    wikiroot["Страница 1"].datetime = datetime.datetime(2013, 4, 23)
    wikiroot["Страница 1/Страница 2"].datetime = datetime.datetime(2013, 4, 20)
    wikiroot["Страница 1/Страница 2/Страница 3"].datetime = datetime.datetime(
        2013, 4, 30
    )
    wikiroot["Страница 4"].datetime = datetime.datetime(2010, 1, 1)
    wikiroot["Страница 4/Страница 5"].datetime = datetime.datetime(2009, 1, 1)

    assert len(treeStat.pageDate) == 5
    assert treeStat.pageDate[0] == wikiroot["Страница 1/Страница 2/Страница 3"]
    assert treeStat.pageDate[1] == wikiroot["Страница 1"]
    assert treeStat.pageDate[2] == wikiroot["Страница 1/Страница 2"]
    assert treeStat.pageDate[3] == wikiroot["Страница 4"]
    assert treeStat.pageDate[4] == wikiroot["Страница 4/Страница 5"]


def test_page_content_length_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The empty wiki has no page content length."""
    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageContentLength
    assert len(pagesList) == 0


def test_page_content_length_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The content length of a page is counted."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    wikiroot["Страница 1"].content = "Бла"

    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageContentLength

    assert len(pagesList) == 1
    assert pagesList[0][0] == wikiroot["Страница 1"]
    assert pagesList[0][1] == 3


def test_page_content_length_3(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The pages are sorted by the content length, the longest is first."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 1"].content = "Бла"
    wikiroot["Страница 1/Страница 2"].content = "   Бла-бла-бла   "
    wikiroot["Страница 1/Страница 2/Страница 3"].content = "Бла-"
    wikiroot["Страница 4"].content = " Бла-бла                                  "

    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageContentLength

    assert len(pagesList) == 4

    assert pagesList[0][0] == wikiroot["Страница 1/Страница 2"]
    assert pagesList[0][1] == 11

    assert pagesList[1][0] == wikiroot["Страница 4"]
    assert pagesList[1][1] == 7

    assert pagesList[2][0] == wikiroot["Страница 1/Страница 2/Страница 3"]
    assert pagesList[2][1] == 4

    assert pagesList[3][0] == wikiroot["Страница 1"]
    assert pagesList[3][1] == 3


def test_page_content_length_4(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The search page is sorted last with the zero content length."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    SearchPageFactory().create(wikiroot, "Страница 5", [])

    wikiroot["Страница 1"].content = "Бла"
    wikiroot["Страница 1/Страница 2"].content = "   Бла-бла-бла   "
    wikiroot["Страница 1/Страница 2/Страница 3"].content = "Бла-"
    wikiroot["Страница 4"].content = " Бла-бла                                  "

    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageContentLength

    assert len(pagesList) == 5

    assert pagesList[4][0] == wikiroot["Страница 5"]
    assert pagesList[4][1] == 0


def test_attachment_size_1(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The empty wiki has no page attachment size."""
    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageAttachmentsSize
    assert len(pagesList) == 0


def test_attachment_size_2(tree_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The page without attachments has the zero attachment size."""
    treeStat = tree_stat_class(wikiroot)
    WikiPageFactory().create(wikiroot, "Страница 1", [])

    pagesList = treeStat.pageAttachmentsSize

    assert len(pagesList) == 1
    assert pagesList[0][0] == wikiroot["Страница 1"]
    assert pagesList[0][1] == 0


def test_attachment_size_3(
    tree_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """The attachment size of a page is counted."""
    treeStat = tree_stat_class(wikiroot)
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    Attachment(wikiroot["Страница 1"]).attach(sample_files[0:1])

    pagesList = treeStat.pageAttachmentsSize

    assert len(pagesList) == 1
    assert pagesList[0][0] == wikiroot["Страница 1"]
    assert pagesList[0][1] == 781


def test_attachment_size_4(
    tree_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """The pages are sorted by the attachment size, the largest is first."""
    WikiPageFactory().create(wikiroot, "Страница 1", [])
    WikiPageFactory().create(wikiroot["Страница 1"], "Страница 2", [])
    WikiPageFactory().create(wikiroot["Страница 1/Страница 2"], "Страница 3", [])
    WikiPageFactory().create(wikiroot, "Страница 4", [])
    SearchPageFactory().create(wikiroot, "Страница 5", [])

    Attachment(wikiroot["Страница 1"]).attach([])
    Attachment(wikiroot["Страница 1/Страница 2"]).attach(sample_files[0:1])
    Attachment(wikiroot["Страница 1/Страница 2/Страница 3"]).attach(sample_files[0:2])
    Attachment(wikiroot["Страница 4"]).attach(sample_files[0:3])
    Attachment(wikiroot["Страница 5"]).attach(sample_files)

    treeStat = tree_stat_class(wikiroot)

    pagesList = treeStat.pageAttachmentsSize

    assert len(pagesList) == 5

    assert pagesList[4][0] == wikiroot["Страница 1"]
    assert pagesList[4][1] == 0

    assert pagesList[0][0] == wikiroot["Страница 5"]
    assert pagesList[0][1] == pytest.approx(13071, abs=300)

    assert pagesList[1][0] == wikiroot["Страница 4"]
    assert pagesList[1][1] == 2037
