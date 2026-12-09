"""Tests for loading the wiki tree in the read-only mode."""

from collections.abc import Callable
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.core.attachment import Attachment
from outwiker.core.config import StringOption
from outwiker.core.exceptions import ReadonlyException
from outwiker.core.style import Style
from outwiker.pages.html.defines import PAGE_TYPE_STRING as HTML_TS
from outwiker.pages.search.defines import PAGE_TYPE_STRING as SEARCH_TS
from outwiker.pages.text.defines import PAGE_TYPE_STRING as TEXT_TS
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.defines import PAGE_TYPE_STRING as WIKI_TS


def _change_title(page, new_title: str) -> None:
    page.title = new_title


def _change_tags(page, new_tags: list[str]) -> None:
    page.tags = new_tags


def _change_icon(page, new_icon: str) -> None:
    page.icon = new_icon


def _change_content(page, new_content: str) -> None:
    page.content = new_content


def _change_order(page, new_order: int) -> None:
    page.order = new_order


@pytest.fixture
def samplewiki_path(wiki_copy: Callable[[str], Path]) -> Path:
    """Path to a copy of the sample wiki used by the tests."""
    return wiki_copy("testdata/samplewiki")


@pytest.fixture
def readonly_root(samplewiki_path: Path) -> WikiDocument:
    """Sample wiki loaded in the read-only mode."""
    return loadNotesTree(samplewiki_path, readonly=True)


@pytest.fixture
def readonly_wiki(wikiroot: WikiDocument, samplefiles_path: Path) -> WikiDocument:
    """Wiki created in a temporary directory and loaded in the read-only mode."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", [])
    factory.create(wikiroot, "Страница 2", [])
    factory.create(wikiroot["Страница 2"], "Страница 3", [])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", [])
    factory.create(wikiroot, "страница 4", [])

    files = ["accept.png", "add.png", "anchor.png"]

    full_files = [str(samplefiles_path / fname) for fname in files]

    Attachment(wikiroot["Страница 4"]).attach(full_files)
    Attachment(wikiroot["Страница 1/Страница 5"]).attach(full_files)

    return loadNotesTree(wikiroot.path, readonly=True)


def test_load_wiki(readonly_root: WikiDocument) -> None:
    assert len(readonly_root) == 7


def test_page_type(readonly_root: WikiDocument) -> None:
    assert readonly_root["Типы страниц/HTML-страница"].getTypeString() == HTML_TS

    assert readonly_root["Типы страниц/wiki-страница"].getTypeString() == WIKI_TS

    assert readonly_root["Типы страниц/wiki-страница"].getTypeString() == WIKI_TS

    assert readonly_root["Типы страниц/Страница поиска"].getTypeString() == SEARCH_TS

    assert readonly_root["Типы страниц/Текстовая страница"].getTypeString() == TEXT_TS


def test_pages_access(readonly_root: WikiDocument) -> None:
    """Check access to the separate pages and their titles."""
    assert readonly_root["page 4"].title == "page 4"
    assert readonly_root["Страница 1"].title == "Страница 1"
    assert readonly_root["стрАниЦа 3"].title == "Страница 3"
    assert readonly_root["Страница 1/Страница 2"].title == "Страница 2"
    assert readonly_root["СтраНица 1/стРаниЦА 2/СтраНицА 5"].title == "Страница 5"
    assert readonly_root["Страница 1"]["Страница 2"].title == "Страница 2"

    assert readonly_root["Страница 111"] is None


def test_pages_parent(readonly_root: WikiDocument) -> None:
    """Check access to the separate pages and their parents."""
    assert readonly_root["page 4"].parent == readonly_root
    assert readonly_root["Страница 1"].parent == readonly_root
    assert readonly_root["Страница 1/Страница 2"].parent == readonly_root["Страница 1"]
    assert (
        readonly_root["Страница 1/Страница 2/Страница 5"].parent
        == readonly_root["Страница 1/Страница 2"]
    )

    assert readonly_root.parent is None


def test_pages_path(readonly_root: WikiDocument, samplewiki_path: Path) -> None:
    """Check the paths to the pages."""
    assert readonly_root["page 4"].path == str(samplewiki_path / "page 4")
    assert readonly_root["Страница 1"].path == str(samplewiki_path / "Страница 1")
    assert readonly_root["Страница 3"].path == str(samplewiki_path / "Страница 3")

    fullpath = str(samplewiki_path / "Страница 1")
    fullpath = str(Path(fullpath) / "Страница 2")

    assert readonly_root["Страница 1/Страница 2"].path == fullpath


def test_tags(readonly_root: WikiDocument) -> None:
    assert "тест" in readonly_root["Страница 1"].tags
    assert "test" in readonly_root["Страница 1"].tags, readonly_root["Страница 1"].tags
    assert "двойной тег" in readonly_root["Страница 1"].tags
    assert len(readonly_root["Страница 1"].tags) == 3

    assert "test" in readonly_root["Страница 1/Страница 2"].tags
    assert len(readonly_root["Страница 1/Страница 2"].tags) == 1

    assert "test" in readonly_root["Страница 3"].tags
    assert "тест" in readonly_root["Страница 3"].tags
    assert len(readonly_root["Страница 3"].tags) == 2

    assert len(readonly_root["page 4"].tags) == 0


def test_types(readonly_root: WikiDocument) -> None:
    assert readonly_root["Страница 1"].getTypeString() == HTML_TS
    assert readonly_root["Страница 1/Страница 2"].getTypeString() == TEXT_TS
    assert readonly_root["Страница 3"].getTypeString() == HTML_TS
    assert readonly_root["page 4"].getTypeString() == TEXT_TS
    assert readonly_root["Страница 1/Страница 2/Страница 5"].getTypeString() == TEXT_TS


def test_children(readonly_root: WikiDocument) -> None:
    assert len(readonly_root["Страница 1"].children) == 1
    assert (
        readonly_root["Страница 1"].children[0]
        == readonly_root["Страница 1/Страница 2"]
    )

    assert len(readonly_root["Страница 1/Страница 2"].children) == 2
    assert len(readonly_root["Страница 3"].children) == 0
    assert len(readonly_root["page 4"].children) == 0


def test_icons(readonly_root: WikiDocument) -> None:
    assert Path(readonly_root["Страница 1"].icon).name == "__icon.png"
    assert Path(readonly_root["Страница 1/Страница 2"].icon).name == "__icon.gif"
    assert readonly_root["Страница 3"].icon is None


def test_params(readonly_root: WikiDocument) -> None:
    type_option = StringOption(
        readonly_root["Страница 1"].params, "General", "type", ""
    )
    tags_option = StringOption(
        readonly_root["Страница 1"].params, "General", "tags", ""
    )

    assert type_option.value == "html"
    assert tags_option.value == "Тест, test, двойной тег"


def test_get_root(readonly_root: WikiDocument) -> None:
    assert readonly_root["Страница 1"].root == readonly_root
    assert readonly_root["Страница 1/Страница 2/Страница 5"].root == readonly_root


def test_subpath(readonly_root: WikiDocument) -> None:
    assert readonly_root["Страница 1"].subpath == "Страница 1"

    assert (
        readonly_root["Страница 1/Страница 2/Страница 5"].subpath
        == "Страница 1/Страница 2/Страница 5"
    )


def test_move_to(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        readonly_wiki["Страница 1/Страница 5"].moveTo(readonly_wiki)


def test_change_title_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_title(readonly_wiki["Страница 1"], "Страница 666")


def test_change_title_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_title(readonly_wiki["Страница 2/Страница 3"], "Страница 666")


def test_change_tags_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_tags(readonly_wiki["Страница 1"], ["111", "222"])


def test_change_tags_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_tags(readonly_wiki["Страница 2/Страница 3"], ["111", "222"])


def test_set_parameter_1(readonly_wiki: WikiDocument) -> None:
    param = StringOption(readonly_wiki["Страница 1"].params, "section", "param", "")
    param.value = "value"


def test_set_parameter_2(readonly_wiki: WikiDocument) -> None:
    param = StringOption(
        readonly_wiki["Страница 2/Страница 3"].params, "section", "param", ""
    )
    param.value = "value"


def test_change_icon_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_icon(readonly_wiki["Страница 1"], "testdata/images/feed.gif")


def test_change_icon_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_icon(readonly_wiki["Страница 2/Страница 3"], "testdata/images/feed.gif")


def test_attach_1(readonly_wiki: WikiDocument, samplefiles_path: Path) -> None:
    files = ["accept.png", "add.png", "anchor.png"]

    full_files = [str(samplefiles_path / fname) for fname in files]

    with pytest.raises(ReadonlyException):
        Attachment(readonly_wiki["Страница 1"]).attach(full_files)


def test_attach_2(readonly_wiki: WikiDocument, samplefiles_path: Path) -> None:
    files = ["accept.png", "add.png", "anchor.png"]

    full_files = [str(samplefiles_path / fname) for fname in files]

    with pytest.raises(ReadonlyException):
        Attachment(readonly_wiki["Страница 2/Страница 3"]).attach(full_files)


def test_change_style_1(readonly_wiki: WikiDocument) -> None:
    style = Style()
    with pytest.raises(ReadonlyException):
        style.setPageStyle(readonly_wiki["Страница 1"], "../styles/example_jblog")


def test_change_style_2(readonly_wiki: WikiDocument) -> None:
    style = Style()
    with pytest.raises(ReadonlyException):
        style.setPageStyleDefault(readonly_wiki["Страница 1"])


def test_remove_attach_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        Attachment(readonly_wiki["Страница 4"]).removeAttach("add.png")


def test_remove_attach_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        Attachment(readonly_wiki["Страница 1/Страница 5"]).removeAttach("anchor.png")


def test_create_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        TextPageFactory().create(readonly_wiki["Страница 1"], "Страница 666", [])


def test_create_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        TextPageFactory().create(
            readonly_wiki["Страница 2/Страница 3"], "Страница 666", []
        )


def test_change_content_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_content(readonly_wiki["Страница 1"], "бла-бла-бла")


def test_change_content_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_content(readonly_wiki["Страница 2/Страница 3"], "бла-бла-бла")


def test_selected_page_1(readonly_wiki: WikiDocument) -> None:
    readonly_wiki.root.selectedPage = readonly_wiki["Страница 1"]


def test_selected_page_2(readonly_wiki: WikiDocument) -> None:
    readonly_wiki.root.selectedPage = readonly_wiki["Страница 2/Страница 3"]


def test_remove_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        readonly_wiki["Страница 1"].remove()

    assert readonly_wiki["Страница 1"] is not None


def test_remove_2(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        readonly_wiki["Страница 2/Страница 3"].remove()

    assert readonly_wiki["Страница 2/Страница 3"] is not None


def test_order_1(readonly_wiki: WikiDocument) -> None:
    with pytest.raises(ReadonlyException):
        _change_order(readonly_wiki["Страница 1"], 3)
