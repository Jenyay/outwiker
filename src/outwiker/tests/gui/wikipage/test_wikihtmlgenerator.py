"""Tests for the generator of the wiki page HTML."""

from collections.abc import Callable, Iterator

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.core.style import Style
from outwiker.gui.guiconfig import HtmlRenderConfig
from outwiker.pages.wiki.emptycontent import EmptyContent
from outwiker.pages.wiki.htmlgenerator import HtmlGenerator
from outwiker.pages.wiki.parser.command import Command
from outwiker.pages.wiki.wikiconfig import WikiConfig


class ExampleFooterWikiCommand(Command):
    """Command appending its content to the footer of the page."""

    def execute(self, params, content):
        self.parser.appendToFooter(content)
        return ""

    @property
    def name(self):
        return "footer"


class ExampleHeadWikiCommand(Command):
    """Command appending its content to the head of the page."""

    def execute(self, params, content):
        self.parser.appendToHead(content)
        return ""

    @property
    def name(self):
        return "head"


@pytest.fixture
def default_config(application: Application) -> Iterator[HtmlRenderConfig]:
    """
    HTML render and wiki settings reset to the default values.

    The application is shared between the tests of the module, so every option
    changed by the tests is removed on teardown.
    """
    html_config = HtmlRenderConfig(application.config)
    wiki_config = WikiConfig(application.config)
    empty_content = EmptyContent(application.config)

    wiki_config.thumbSizeOptions.value = WikiConfig.THUMB_SIZE_DEFAULT
    html_config.fontName.value = HtmlRenderConfig.FONT_NAME_DEFAULT

    yield html_config

    html_config.fontName.remove_option()
    wiki_config.thumbSizeOptions.remove_option()
    empty_content.option.remove_option()


@pytest.fixture
def test_page(
    page_with_attachments: Callable[[list[str]], WikiPage],
) -> WikiPage:
    """Wiki page with the attached files and the wiki notation content."""
    page = page_with_attachments(["image.jpg", "dir"])

    page.content = """Бла-бла-бла
        %thumb maxsize=250%Attach:image.jpg%%
        Бла-бла-бла"""

    return page


@pytest.fixture
def parser_commands(application: Application) -> Iterator[None]:
    """Footer and head commands added to every wiki parser."""
    commands = [ExampleFooterWikiCommand, ExampleHeadWikiCommand]

    def _on_wiki_parser_prepare(parser) -> None:
        for command in commands:
            parser.addCommand(command(parser))

    application.onWikiParserPrepare += _on_wiki_parser_prepare

    yield

    application.onWikiParserPrepare -= _on_wiki_parser_prepare


def _make_html(application: Application, page: WikiPage) -> str:
    """Generate the HTML code of the page."""
    generator = HtmlGenerator(page, application)
    return generator.makeHtml(Style().getPageStyle(page))


def test_empty_1(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The template of the empty content is used for an empty page."""
    text = "бла-бла-бла"

    content = EmptyContent(application.config)
    content.content = text

    # Clear the content to use EmptyContent
    test_page.content = ""

    result = _make_html(application, test_page)

    assert text in result


def test_empty_2(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The attach list command works inside the empty content template."""
    text = "(:attachlist:)"

    content = EmptyContent(application.config)
    content.content = text

    # Clear the content to use EmptyContent
    test_page.content = ""

    result = _make_html(application, test_page)

    assert "image.jpg" in result


def test_footer_01(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The footer command adds its content to the end of the body."""
    text = "Бла-бла-бла(:footer:)Подвал 1(:footerend:)"
    test_page.content = text

    result = _make_html(application, test_page)

    assert "Бла-бла-бла<br/>\nПодвал 1\n</body>" in result.replace("\r\n", "\n")


def test_footer_02(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The contents of several footer commands are joined in the footer."""
    text = (
        "Бла-бла-бла(:footer:)Подвал 1(:footerend:)(:footer:)Подвал 2(:footerend:)11111"
    )
    test_page.content = text

    result = _make_html(application, test_page)

    assert "Бла-бла-бла11111<br/>\nПодвал 1Подвал 2\n</body>" in result.replace(
        "\r\n", "\n"
    )


def test_head_01(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The head command adds its content to the end of the head."""
    text = "Бла-бла-бла(:head:)Заголовок 1(:headend:)"
    test_page.content = text

    result = _make_html(application, test_page)

    assert "Заголовок 1\n</head>" in result.replace("\r\n", "\n")


def test_head_02(
    application: Application,
    test_page: WikiPage,
    default_config: HtmlRenderConfig,
    parser_commands: None,
) -> None:
    """The contents of several head commands are joined in the head."""
    text = """Бла-бла-бла
(:head:)Заголовок 1(:headend:)
(:head:)Заголовок 2(:headend:)
"""
    test_page.content = text

    result = _make_html(application, test_page)

    assert "Заголовок 1Заголовок 2\n</head>" in result.replace("\r\n", "\n")
