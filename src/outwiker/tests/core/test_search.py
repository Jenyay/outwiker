"""Tests for the search of the pages by their content and tags."""

from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.core.attachment import Attachment
from outwiker.core.search import AllTagsSearchStrategy, AnyTagSearchStrategy, Searcher
from outwiker.pages.search.searchpage import GlobalSearch, SearchPageFactory
from outwiker.pages.text.textpage import TextPageFactory


def _create_search_wiki(
    wikiroot: WikiDocument,
    page1_tags: list[str],
    page5_tags: list[str],
    samplefiles_path: Path | None = None,
) -> WikiDocument:
    """Create the test wiki with pages, content, tags and optional attachments."""
    factory = TextPageFactory()
    factory.create(wikiroot, "page 1", page1_tags)
    factory.create(wikiroot, "Страница 2", ["Метка 1", "Метка 3"])
    factory.create(wikiroot["Страница 2"], "Страница 3", ["Метка 2"])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", ["Метка 1"])
    factory.create(wikiroot["page 1"], "page 5", page5_tags)

    wikiroot[
        "page 1"
    ].content = (
        r"1  декабря.(Перечеркнуто, поправлено) 1 января 1925 г. Фотографирован \
            утром. Счастливо лает 'абыр', повторяя это слово громко и как бы радостно."
    )

    wikiroot[
        "page 1/page 5"
    ].content = (
        r"Сегодня после того, как у него отвалился хвост, он  произнес совершенно\
            отчетливо слово 'пивная'"
    )

    wikiroot[
        "Страница 2"
    ].content = r"30  Декабря. Выпадение  шерсти  приняло  характер  общего  облысения.\
            Взвешивание  дало неожиданный  результат - 30 кг  за счет роста(удлинение)\
            костей. Пес по-прежнему лежит."

    wikiroot[
        "Страница 2/Страница 3"
    ].content = r"29 Декабря. Внезапно обнаружено выпадение  шерсти на лбу  \
            и на боках туловища."

    wikiroot[
        "Страница 2/Страница 3/Страница 4"
    ].content = r"2 Января. Фотографирован во время  улыбки при магнии. \
            Встал с постели и уверенно держался полчаса на задних лапах. Моего почти роста."

    if samplefiles_path is not None:
        files = [
            "accept.png",
            "add.png",
            "anchor.png",
            "файл с пробелами.tmp",
            "dir",
        ]
        full_files_path = [samplefiles_path / fname for fname in files]

        Attachment(wikiroot["page 1"]).attach(full_files_path)
        Attachment(wikiroot["Страница 2/Страница 3"]).attach(full_files_path[0:3])
        Attachment(wikiroot["Страница 2"]).attach([full_files_path[0]])

    return wikiroot


@pytest.fixture
def search_wiki_1(wikiroot: WikiDocument, samplefiles_path: Path) -> WikiDocument:
    """Wiki with the pages, their content, tags and attachments for the search."""
    return _create_search_wiki(
        wikiroot,
        page1_tags=["метка 1", "Метка 2"],
        page5_tags=["Метка 1", "метка 2"],
        samplefiles_path=samplefiles_path,
    )


@pytest.fixture
def search_wiki_2(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages and their content for the search page tests."""
    return _create_search_wiki(
        wikiroot,
        page1_tags=["Метка 1", "Метка 2"],
        page5_tags=["Метка 4"],
    )


def test_search_content_all(search_wiki_1: WikiDocument) -> None:
    phrase = "Декабря"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 3
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages


def test_search_attach_1(search_wiki_1: WikiDocument) -> None:
    phrase = "accept"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 3

    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages
    assert search_wiki_1["Страница 2"] in pages


def test_search_attach_2(search_wiki_1: WikiDocument) -> None:
    phrase = "anchor"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 2

    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages


def test_search_attach_3(search_wiki_1: WikiDocument) -> None:
    phrase = "файл с пробелами"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 1

    assert search_wiki_1["page 1"] in pages


def test_search_attach_4(search_wiki_1: WikiDocument) -> None:
    phrase = "dir.xxx"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 1

    assert search_wiki_1["page 1"] in pages


def test_search_attach_5(search_wiki_1: WikiDocument) -> None:
    phrase = "SubdIr2"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 1

    assert search_wiki_1["page 1"] in pages


def test_search_attach_6(search_wiki_1: WikiDocument) -> None:
    phrase = "ApplicAtiOn.pY"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 1

    assert search_wiki_1["page 1"] in pages


def test_search_tags_content_1(search_wiki_1: WikiDocument) -> None:
    phrase = "метка"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 5


def test_search_tags_content_2(search_wiki_1: WikiDocument) -> None:
    phrase = "МеТкА 1"
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 4
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3/Страница 4"] in pages
    assert search_wiki_1["page 1/page 5"] in pages


def test_search_content_any(search_wiki_1: WikiDocument) -> None:
    phrase = "Декабря"
    tags = []

    searcher = Searcher(phrase, tags, AnyTagSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 3
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages


def test_search_all_all(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = []

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 5


def test_search_all_any(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = []

    searcher = Searcher(phrase, tags, AnyTagSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 5


def test_search_single_tag_all(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = ["Метка 1"]

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 4
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3/Страница 4"] in pages
    assert search_wiki_1["page 1/page 5"] in pages


def test_search_single_tag_any(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = ["Метка 1"]

    searcher = Searcher(phrase, tags, AnyTagSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 4
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3/Страница 4"] in pages
    assert search_wiki_1["page 1/page 5"] in pages


def test_search_tag_2_all(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = ["МеткА 1", "МетКа 2"]

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 2
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["page 1/page 5"] in pages


def test_search_tag_2_any(search_wiki_1: WikiDocument) -> None:
    phrase = ""
    tags = ["МеткА 1", "МетКа 3"]

    searcher = Searcher(phrase, tags, AnyTagSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 4
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2"] in pages
    assert search_wiki_1["Страница 2/Страница 3/Страница 4"] in pages
    assert search_wiki_1["page 1/page 5"] in pages


def test_search_full_all(search_wiki_1: WikiDocument) -> None:
    phrase = "Декабря"
    tags = ["Метка 2"]

    searcher = Searcher(phrase, tags, AllTagsSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 2
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages


def test_search_full_any(search_wiki_1: WikiDocument) -> None:
    phrase = "Декабря"
    tags = ["Метка 2"]

    searcher = Searcher(phrase, tags, AnyTagSearchStrategy)
    pages = searcher.find(search_wiki_1)

    assert len(pages) == 2
    assert search_wiki_1["page 1"] in pages
    assert search_wiki_1["Страница 2/Страница 3"] in pages


def test_create_default_page(search_wiki_2: WikiDocument) -> None:
    """The search page is created with the default parameters."""
    page = GlobalSearch.create(search_wiki_2)
    assert page is not None

    page_adapter = SearchPageFactory().createPageAdapter(page)
    assert search_wiki_2.selectedPage == page
    assert page_adapter.phrase == ""
    assert len(page_adapter.searchTags) == 0
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_create_search_tags_page(search_wiki_2: WikiDocument) -> None:
    page = GlobalSearch.create(search_wiki_2, tags=["Метка 1", "Метка 2"])
    assert page is not None

    page_adapter = SearchPageFactory().createPageAdapter(page)
    assert search_wiki_2.selectedPage == page
    assert page_adapter.phrase == ""
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_create_search_phrase_page(search_wiki_2: WikiDocument) -> None:
    page = GlobalSearch.create(search_wiki_2, phrase="декабрь")
    assert page is not None

    page_adapter = SearchPageFactory().createPageAdapter(page)
    assert search_wiki_2.selectedPage == page
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 0
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_create_search_all_page(search_wiki_2: WikiDocument) -> None:
    page = GlobalSearch.create(
        search_wiki_2,
        phrase="декабрь",
        tags=["Метка 1", "Метка 2"],
        strategy=AllTagsSearchStrategy,
    )
    assert page is not None

    page_adapter = SearchPageFactory().createPageAdapter(page)
    assert search_wiki_2.selectedPage == page
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_load_search_page(search_wiki_2: WikiDocument) -> None:
    newpage = GlobalSearch.create(
        search_wiki_2,
        phrase="декабрь",
        tags=["Метка 1", "Метка 2"],
        strategy=AllTagsSearchStrategy,
    )
    search_title = newpage.title

    wiki = loadNotesTree(search_wiki_2.path)
    page = wiki[search_title]
    page_adapter = SearchPageFactory().createPageAdapter(page)

    assert page is not None
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_many_search_pages_1(search_wiki_2: WikiDocument) -> None:
    GlobalSearch.create(search_wiki_2)

    new_page = GlobalSearch.create(
        search_wiki_2,
        phrase="декабрь",
        tags=["Метка 1", "Метка 2"],
        strategy=AllTagsSearchStrategy,
    )
    search_title = new_page.title

    wiki = loadNotesTree(search_wiki_2.path)
    page = wiki[search_title]
    page_adapter = SearchPageFactory().createPageAdapter(page)

    assert wiki[search_title + " 2"] is None
    assert page is not None
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_many_search_pages_2(search_wiki_2: WikiDocument) -> None:
    TextPageFactory().create(search_wiki_2, "# Search", [])

    GlobalSearch.create(
        search_wiki_2,
        phrase="декабрь",
        tags=["Метка 1", "Метка 2"],
        strategy=AllTagsSearchStrategy,
    )

    wiki = loadNotesTree(search_wiki_2.path)
    page = wiki["_ Search" + " (1)"]
    page_adapter = SearchPageFactory().createPageAdapter(page)

    assert page is not None
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_many_search_pages_3(search_wiki_2: WikiDocument) -> None:
    factory = TextPageFactory()
    factory.create(search_wiki_2, "# Search", [])
    factory.create(search_wiki_2, "# Search", [])
    factory.create(search_wiki_2, "# Search", [])
    factory.create(search_wiki_2, "# Search", [])

    GlobalSearch.create(
        search_wiki_2,
        phrase="декабрь",
        tags=["Метка 1", "Метка 2"],
        strategy=AllTagsSearchStrategy,
    )

    wiki = loadNotesTree(search_wiki_2.path)
    page = wiki["_ Search" + " (4)"]
    assert page is not None

    page_adapter = SearchPageFactory().createPageAdapter(page)
    assert page_adapter.phrase == "декабрь"
    assert len(page_adapter.searchTags) == 2
    assert "метка 1" in page_adapter.searchTags
    assert "метка 2" in page_adapter.searchTags
    assert page_adapter.strategy == AllTagsSearchStrategy


def test_set_phrase(search_wiki_2: WikiDocument) -> None:
    """The search phrase is saved in the page parameters."""
    page = GlobalSearch.create(search_wiki_2)
    search_title = page.title
    page_adapter = SearchPageFactory().createPageAdapter(page)

    assert page_adapter.phrase == ""
    assert page_adapter.searchTags == []

    # Change the parameters through the properties
    page_adapter.phrase = "Абырвалг"
    assert page_adapter.phrase == "Абырвалг"

    # Load the wiki and read the saved parameters
    wiki = loadNotesTree(search_wiki_2.path)
    search_page = wiki[search_title]
    assert search_page is not None

    page_adapter2 = SearchPageFactory().createPageAdapter(search_page)
    assert page_adapter2.phrase == "Абырвалг"


def test_set_tags(search_wiki_2: WikiDocument) -> None:
    """The search tags are saved in the page parameters."""
    page = GlobalSearch.create(search_wiki_2)
    page_adapter = SearchPageFactory().createPageAdapter(page)
    search_title = page.title

    assert page_adapter.phrase == ""
    assert page_adapter.searchTags == []

    # Change the parameters through the properties
    page_adapter.searchTags = ["тег1", "тег2"]
    assert page_adapter.searchTags == ["тег1", "тег2"]

    # Load the wiki and read the saved parameters
    wiki = loadNotesTree(search_wiki_2.path)
    search_page = wiki[search_title]
    assert search_page is not None

    page_adapter2 = SearchPageFactory().createPageAdapter(search_page)
    assert page_adapter2.searchTags == ["тег1", "тег2"]


def test_set_strategy_1(search_wiki_2: WikiDocument) -> None:
    """The search strategy is saved in the page parameters."""
    page = GlobalSearch.create(search_wiki_2)
    page_adapter = SearchPageFactory().createPageAdapter(page)
    search_title = page.title

    assert page_adapter.phrase == ""
    assert page_adapter.searchTags == []

    # Change the parameters through the properties
    page_adapter.strategy = AllTagsSearchStrategy
    assert page_adapter.strategy == AllTagsSearchStrategy

    # Load the wiki and read the saved parameters
    wiki = loadNotesTree(search_wiki_2.path)
    search_page = wiki[search_title]
    assert search_page is not None

    page_adapter2 = SearchPageFactory().createPageAdapter(search_page)
    assert page_adapter2.strategy == AllTagsSearchStrategy


def test_set_strategy_2(search_wiki_2: WikiDocument) -> None:
    """The search strategy is saved in the page parameters."""
    page = GlobalSearch.create(search_wiki_2)
    page_adapter = SearchPageFactory().createPageAdapter(page)
    search_title = page.title

    assert page_adapter.phrase == ""
    assert page_adapter.searchTags == []

    # Change the parameters through the properties
    page_adapter.strategy = AnyTagSearchStrategy
    assert page_adapter.strategy == AnyTagSearchStrategy

    # Load the wiki and read the saved parameters
    wiki = loadNotesTree(search_wiki_2.path)
    search_page = wiki[search_title]
    assert search_page is not None

    page_adapter2 = SearchPageFactory().createPageAdapter(search_page)
    assert page_adapter2.strategy == AnyTagSearchStrategy
