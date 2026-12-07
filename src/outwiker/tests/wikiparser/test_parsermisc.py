"""Miscellaneous tests for the wiki parser."""

from outwiker.pages.wiki.parser.wikiparser import Parser


def test_hor_line(wiki_parser: Parser) -> None:
    text = "бла-бла-бла \nкхм ---- бла-бла-бла\nбла-бла-бла"
    result = "бла-бла-бла \nкхм <hr> бла-бла-бла\nбла-бла-бла"

    assert wiki_parser.toHtml(text) == result, wiki_parser.toHtml(text)


def test_parse_without_attaches(wiki_parser: Parser) -> None:
    wiki_parser.toHtml("Attach:bla-bla-bla")
