"""Tests for the Statistics plugin: the statistics of a single page."""

from pathlib import Path
from typing import Any

import pytest

from outwiker.api.core.attachment import Attachment
from outwiker.api.core.tree import WikiDocument, WikiPage
from outwiker.core.factory import PageFactory
from outwiker.core.pluginsloader import PluginsLoader
from outwiker.pages.html.htmlpage import HtmlPageFactory
from outwiker.pages.search.searchpage import SearchPageFactory
from outwiker.pages.text.textpage import TextPageFactory
from outwiker.pages.wiki.wikipage import WikiPageFactory


@pytest.fixture(scope="module")
def page_stat_class(plugin_loader: PluginsLoader) -> Any:
    """Statistics of a single page (importable only after loading the plugin)."""
    from statistics_ow.pagestat import PageStat

    return PageStat


@pytest.fixture(scope="module")
def sample_files(samplefiles_path: Path) -> list[Path]:
    """Files attached to the pages by the attachment tests."""
    names = ["accept.png", "add.png", "anchor.png", "dir"]
    return [samplefiles_path / name for name in names]


def _create_page(
    wikiroot: WikiDocument, factory: PageFactory, content: str | None = None
) -> WikiPage:
    """Create the only page of the wiki and fill it with the content."""
    page = factory.create(wikiroot, "Страница 1", [])
    if content is not None:
        page.content = content
    return page


def test_plugin_load(plugin_loader: PluginsLoader) -> None:
    """The plugin is loaded into the application."""
    assert len(plugin_loader) == 1


def test_symbols_count_wiki(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Symbols in the content of the wiki page."""
    page = _create_page(wikiroot, WikiPageFactory(), "Бла бла бла")

    assert page_stat_class(page).symbols == 11


def test_symbols_count_html(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Symbols in the content of the HTML page."""
    page = _create_page(wikiroot, HtmlPageFactory(), "Бла бла бла")

    assert page_stat_class(page).symbols == 11


def test_symbols_count_text(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Symbols in the content of the text page."""
    page = _create_page(wikiroot, TextPageFactory(), "Бла бла бла")

    assert page_stat_class(page).symbols == 11


def test_symbols_count_search(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The search page has no symbols statistic."""
    page = _create_page(wikiroot, SearchPageFactory())

    with pytest.raises(TypeError):
        _ = page_stat_class(page).symbols


def test_symbols_not_white_spaces_wiki(
    page_stat_class: Any, wikiroot: WikiDocument
) -> None:
    """Symbols except white spaces in the content of the wiki page."""
    content = "Бла бла бла\r\n\t\t\tАбырвалг  "
    page = _create_page(wikiroot, WikiPageFactory(), content)

    assert page_stat_class(page).symbolsNotWhiteSpaces == 17


def test_symbols_not_white_spaces_html(
    page_stat_class: Any, wikiroot: WikiDocument
) -> None:
    """Symbols except white spaces in the content of the HTML page."""
    content = "Бла бла бла\r\n\t\t\tАбырвалг  "
    page = _create_page(wikiroot, HtmlPageFactory(), content)

    assert page_stat_class(page).symbolsNotWhiteSpaces == 17


def test_symbols_not_white_spaces_text(
    page_stat_class: Any, wikiroot: WikiDocument
) -> None:
    """Symbols except white spaces in the content of the text page."""
    content = "Бла бла бла\r\n\t\t\tАбырвалг  "
    page = _create_page(wikiroot, TextPageFactory(), content)

    assert page_stat_class(page).symbolsNotWhiteSpaces == 17


def test_symbols_not_white_spaces_search(
    page_stat_class: Any, wikiroot: WikiDocument
) -> None:
    """The search page has no symbols except white spaces statistic."""
    page = _create_page(wikiroot, SearchPageFactory())

    with pytest.raises(TypeError):
        _ = page_stat_class(page).symbolsNotWhiteSpaces


def test_lines_wiki_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Every line of the wiki page is not empty."""
    content = "Бла бла бла\nЕще одна строка\nИ еще строка\nПоследняя строка"
    page = _create_page(wikiroot, WikiPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_lines_wiki_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Empty lines of the wiki page are not counted."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, WikiPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_lines_html_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Every line of the HTML page is not empty."""
    content = "Бла бла бла\nЕще одна строка\nИ еще строка\nПоследняя строка"
    page = _create_page(wikiroot, HtmlPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_lines_html_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Empty lines of the HTML page are not counted."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, HtmlPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_lines_text_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Every line of the text page is not empty."""
    content = "Бла бла бла\nЕще одна строка\nИ еще строка\nПоследняя строка"
    page = _create_page(wikiroot, TextPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_lines_text_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Empty lines of the text page are not counted."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, TextPageFactory(), content)

    assert page_stat_class(page).lines == 4


def test_words_wiki_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Words of the wiki page."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, WikiPageFactory(), content)

    assert page_stat_class(page).words == 11


def test_words_wiki_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Punctuation marks and numbers are not words of the wiki page."""
    content = (
        "Бла бла бла.\n"
        "Еще одна строка111 222 333\n"
        "\n"
        "И еще строка ... ... ;;; @#$%#$\n"
        "\n"
        "Последняя строка\n"
        "\n"
    )
    page = _create_page(wikiroot, WikiPageFactory(), content)

    assert page_stat_class(page).words == 13


def test_words_html_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Words of the HTML page."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, HtmlPageFactory(), content)

    assert page_stat_class(page).words == 11


def test_words_html_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Punctuation marks and numbers are not words of the HTML page."""
    content = (
        "Бла бла бла.\n"
        "Еще одна строка111 222 333\n"
        "\n"
        "И еще строка ... ... ;;; @#$%#$\n"
        "\n"
        "Последняя строка\n"
        "\n"
    )
    page = _create_page(wikiroot, HtmlPageFactory(), content)

    assert page_stat_class(page).words == 13


def test_words_text_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Words of the text page."""
    content = "Бла бла бла\nЕще одна строка\n\nИ еще строка\n\nПоследняя строка\n\n"
    page = _create_page(wikiroot, TextPageFactory(), content)

    assert page_stat_class(page).words == 11


def test_words_text_2(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """Punctuation marks and numbers are not words of the text page."""
    content = (
        "Бла бла бла.\n"
        "Еще одна строка111 222 333\n"
        "\n"
        "И еще строка ... ... ;;; @#$%#$\n"
        "\n"
        "Последняя строка\n"
        "\n"
    )
    page = _create_page(wikiroot, TextPageFactory(), content)

    assert page_stat_class(page).words == 13


def test_words_search(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The search page has no words statistic."""
    page = _create_page(wikiroot, SearchPageFactory())

    with pytest.raises(TypeError):
        _ = page_stat_class(page).words


def test_attachments_count_wiki_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The page without attachments has no attached files."""
    page = _create_page(wikiroot, WikiPageFactory())

    assert page_stat_class(page).attachmentsCount == 0


def test_attachments_count_wiki_2(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """One attached file is counted."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files[0:1])

    assert page_stat_class(page).attachmentsCount == 1


def test_attachments_count_wiki_3(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Three attached files are counted."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files[0:3])

    assert page_stat_class(page).attachmentsCount == 3


def test_attachments_count_wiki_4(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Files of the attached directory are counted too."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files)

    assert page_stat_class(page).attachmentsCount == 9


def test_attachments_count_search_1(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Attachments of the search page are counted."""
    page = _create_page(wikiroot, SearchPageFactory())
    Attachment(page).attach(sample_files)

    assert page_stat_class(page).attachmentsCount == 9


def test_attachments_size_wiki_1(page_stat_class: Any, wikiroot: WikiDocument) -> None:
    """The page without attachments has no attached files size."""
    page = _create_page(wikiroot, WikiPageFactory())

    assert page_stat_class(page).attachmentsSize == 0


def test_attachments_size_wiki_2(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Size of one attached file."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files[0:1])

    assert page_stat_class(page).attachmentsSize == 781


def test_attachments_size_wiki_3(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Size of three attached files."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files[0:3])

    assert page_stat_class(page).attachmentsSize == 2037


def test_attachments_size_wiki_4(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Size of the files of the attached directory is added to the total size."""
    page = _create_page(wikiroot, WikiPageFactory())
    Attachment(page).attach(sample_files)

    assert page_stat_class(page).attachmentsSize == pytest.approx(13071, abs=300)


def test_attachments_size_search_1(
    page_stat_class: Any, wikiroot: WikiDocument, sample_files: list[Path]
) -> None:
    """Attachments size of the search page."""
    page = _create_page(wikiroot, SearchPageFactory())
    Attachment(page).attach(sample_files)

    assert page_stat_class(page).attachmentsSize == pytest.approx(13071, abs=300)
