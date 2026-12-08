"""Tests for the token names of the wiki parser tokens."""

from collections.abc import Callable, Iterator

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.pages.wiki.parser.tokenadhoc import AdHocFactory
from outwiker.pages.wiki.parser.tokenalign import AlignFactory
from outwiker.pages.wiki.parser.tokenattach import AttachFactory, AttachImagesFactory
from outwiker.pages.wiki.parser.tokencommand import CommandFactory
from outwiker.pages.wiki.parser.tokenfonts import FontsFactory
from outwiker.pages.wiki.parser.tokenheading import HeadingFactory
from outwiker.pages.wiki.parser.tokenhorline import HorLineFactory
from outwiker.pages.wiki.parser.tokenlinebreak import LineBreakFactory
from outwiker.pages.wiki.parser.tokenlinejoin import LineJoinFactory
from outwiker.pages.wiki.parser.tokenlink import LinkFactory
from outwiker.pages.wiki.parser.tokenlist import ListFactory
from outwiker.pages.wiki.parser.tokennoformat import NoFormatFactory
from outwiker.pages.wiki.parser.tokenpreformat import PreFormatFactory
from outwiker.pages.wiki.parser.tokenquote import QuoteFactory
from outwiker.pages.wiki.parser.tokentable import TableFactory
from outwiker.pages.wiki.parser.tokenthumbnail import ThumbnailFactory
from outwiker.pages.wiki.parser.tokenurl import UrlFactory
from outwiker.pages.wiki.parser.tokenurlimage import UrlImageFactory
from outwiker.pages.wiki.parserfactory import ParserFactory


class FakeParser:
    """Fake parser stub."""

    def __init__(self):
        pass

    def parseWikiMarkup(self, text):
        return ""

    def parseTextLevelMarkup(self, text):
        return ""


def check_token(testtoken, text: str, validname: str) -> None:
    """Check that all the tokens found in the text have the given name."""
    tokens_result = testtoken.scan_string(text)

    is_ok = False
    for token in tokens_result:
        tokenname = token[0].getName()
        assert tokenname == validname
        is_ok = True

    assert is_ok


@pytest.fixture
def page(page_with_attachments: Callable[[list[str]], WikiPage]) -> WikiPage:
    """Wiki page with the attached files used by the attach token tests."""
    return page_with_attachments(
        [
            "accept.png",
            "add.png",
            "anchor.png",
            "filename.tmp",
            "файл с пробелами.tmp",
            "картинка с пробелами.png",
            "image.jpg",
            "image.jpeg",
            "image.png",
            "image.tif",
            "image.tiff",
            "image.gif",
            "image_01.JPG",
            "dir",
            "dir.xxx",
            "dir.png",
        ]
    )


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Iterator:
    """Parser over the page with the attached files."""
    yield ParserFactory().make(page, application)


def test_link_name_1() -> None:
    testtoken = LinkFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "[[бла-бла-бла -> http://jenyay.net]]"
    validname = "link"

    check_token(testtoken, text, validname)


def test_link_name_2() -> None:
    testtoken = LinkFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "[[http://jenyay.net | бла-бла-бла]]"
    validname = "link"

    check_token(testtoken, text, validname)


def test_link_name_3() -> None:
    testtoken = LinkFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "[[http://jenyay.net]]"
    validname = "link"

    check_token(testtoken, text, validname)


def test_font_italic() -> None:
    testtoken = FontsFactory.makeItalic(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "''Бла-бла-бла''"
    validname = "italic"

    check_token(testtoken, text, validname)


def test_font_bold() -> None:
    testtoken = FontsFactory.makeBold(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "'''Бла-бла-бла'''"
    validname = "bold"

    check_token(testtoken, text, validname)


def test_font_bold_italic() -> None:
    testtoken = FontsFactory.makeBoldItalic(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "''''Бла-бла-бла''''"
    validname = "bold_italic"

    check_token(testtoken, text, validname)


def test_font_underline() -> None:
    testtoken = FontsFactory.makeUnderline(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "{+Бла-бла-бла+}"
    validname = "underline"

    check_token(testtoken, text, validname)


def test_font_strike() -> None:
    testtoken = FontsFactory.makeStrike(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "{-Бла-бла-бла-}"
    validname = "strike"

    check_token(testtoken, text, validname)


def test_font_subscript() -> None:
    testtoken = FontsFactory.makeSubscript(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "'_Бла-бла-бла_'"
    validname = "subscript"

    check_token(testtoken, text, validname)


def test_font_superscript() -> None:
    testtoken = FontsFactory.makeSuperscript(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "'^Бла-бла-бла^'"
    validname = "superscript"

    check_token(testtoken, text, validname)


def test_font_code() -> None:
    testtoken = FontsFactory.makeCode(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "@@Бла-бла-бла@@"
    validname = "code"

    check_token(testtoken, text, validname)


def test_font_small() -> None:
    testtoken = FontsFactory.makeSmall(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "[-Бла-бла-бла-]"
    validname = "small"

    check_token(testtoken, text, validname)


def test_font_big() -> None:
    testtoken = FontsFactory.makeBig(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "[+Бла-бла-бла+]"
    validname = "big"

    check_token(testtoken, text, validname)


def test_quote() -> None:
    testtoken = QuoteFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "[>Бла-бла-бла<]"
    validname = "quote"

    check_token(testtoken, text, validname)


def test_heading() -> None:
    testtoken = HeadingFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "!! Бла-бла-бла"
    validname = "heading"

    check_token(testtoken, text, validname)


def test_no_format() -> None:
    testtoken = NoFormatFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "[=Бла-бла-бла=]"
    validname = "noformat"

    check_token(testtoken, text, validname)


def test_pre_format() -> None:
    testtoken = PreFormatFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "[@Бла-бла-бла@]"
    validname = "preformat"

    check_token(testtoken, text, validname)


def test_horline() -> None:
    testtoken = HorLineFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = """Бла-бла-бла
----"""
    validname = "horline"

    check_token(testtoken, text, validname)


def test_align_center() -> None:
    testtoken = AlignFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = """%center% Бла-бла-бла"""
    validname = "alignment"

    check_token(testtoken, text, validname)


def test_align_left() -> None:
    testtoken = AlignFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "%left% Бла-бла-бла"
    validname = "alignment"

    check_token(testtoken, text, validname)


def test_align_right() -> None:
    testtoken = AlignFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "%right% Бла-бла-бла"
    validname = "alignment"

    check_token(testtoken, text, validname)


def test_url() -> None:
    testtoken = UrlFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "http://jenyay.net"
    validname = "url"

    check_token(testtoken, text, validname)


def test_url_image() -> None:
    testtoken = UrlImageFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "http://jenyay.net/image.png"
    validname = "image"

    check_token(testtoken, text, validname)


def test_bold_subscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "''''_Бла-бла-бла_''''"
    validname = "bold_subscript"

    check_token(testtoken, text, validname)


def test_bold_superscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "''''^Бла-бла-бла^''''"
    validname = "bold_superscript"

    check_token(testtoken, text, validname)


def test_italic_subscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "'''_Бла-бла-бла_'''"
    validname = "italic_subscript"

    check_token(testtoken, text, validname)


def test_italic_superscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "'''^Бла-бла-бла^'''"
    validname = "italic_superscript"

    check_token(testtoken, text, validname)


def test_bold_italic_subscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "'''''_Бла-бла-бла_'''''"
    validname = "bold_italic_subscript"

    check_token(testtoken, text, validname)


def test_bold_italic_superscript() -> None:
    testtoken = AdHocFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "'''''^Бла-бла-бла^'''''"
    validname = "bold_italic_superscript"

    check_token(testtoken, text, validname)


def test_list_1() -> None:
    testtoken = ListFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = """* Бла-бла-бла
** фвывфаыва
"""
    validname = "list"

    check_token(testtoken, text, validname)


def test_list_2() -> None:
    testtoken = ListFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = """# Бла-бла-бла
## фвывфаыва
"""
    validname = "list"

    check_token(testtoken, text, validname)


def test_table() -> None:
    testtoken = TableFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = """||border=1
||Бла-бла-бла || asdfasdfsdaf ||
||Бла-бла-бла || asdfasdfsdaf ||"""
    validname = "table"

    check_token(testtoken, text, validname)


def test_line_break_1() -> None:
    testtoken = LineBreakFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "Бла-бла-бла [[<<]]"
    validname = "linebreak"

    check_token(testtoken, text, validname)


def test_line_break_2() -> None:
    testtoken = LineBreakFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "Бла-бла-бла [[&lt;&lt;]]"
    validname = "linebreak"

    check_token(testtoken, text, validname)


def test_line_join() -> None:
    testtoken = LineJoinFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "Бла-бла-бла \\\ndfaadsfdasf"
    validname = "linejoin"

    check_token(testtoken, text, validname)


def test_command() -> None:
    testtoken = CommandFactory.make(FakeParser()).set_parse_action(lambda s, l, t: None)
    text = "(:command:)Бла-бла-бла(:commandend:)"
    validname = "command"

    check_token(testtoken, text, validname)


def test_thumbnail() -> None:
    testtoken = ThumbnailFactory.make(FakeParser()).set_parse_action(
        lambda s, l, t: None
    )
    text = "%thumb%Attach:fname.png%%"
    validname = "thumbnail"

    check_token(testtoken, text, validname)


def test_attachment_simple(parser) -> None:
    testtoken = AttachFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = "бла-бла-бла Attach:xxx.tmp ыфваыфвафв"
    validname = "attach"

    check_token(testtoken, text, validname)


def test_attachment_single_quotes(parser) -> None:
    testtoken = AttachFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = "бла-бла-бла Attach:'xxx.tmp' ыфваыфвафв"
    validname = "attach"

    check_token(testtoken, text, validname)


def test_attachment_double_quotes(parser) -> None:
    testtoken = AttachFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = 'бла-бла-бла Attach:"xxx.tmp" ыфваыфвафв'
    validname = "attach"

    check_token(testtoken, text, validname)


def test_attachment_with_space(parser) -> None:
    testtoken = AttachFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = "бла-бла-бла Attach:'файл с пробелами.tmp' ыфваыфвафв"
    validname = "attach"

    check_token(testtoken, text, validname)


def test_image_attachment_simple(parser) -> None:
    testtoken = AttachImagesFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = "бла-бла-бла Attach:image.jpg ыфваыфвафв"
    validname = "attachImage"

    check_token(testtoken, text, validname)


def test_image_attachment_single_quotes(parser) -> None:
    testtoken = AttachImagesFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = "бла-бла-бла Attach:'image.jpg' ыфваыфвафв"
    validname = "attachImage"

    check_token(testtoken, text, validname)


def test_image_attachment_double_quotes(parser) -> None:
    testtoken = AttachImagesFactory.make(parser).set_parse_action(lambda s, l, t: None)
    text = 'бла-бла-бла Attach:"image.jpg" ыфваыфвафв'
    validname = "attachImage"

    check_token(testtoken, text, validname)
