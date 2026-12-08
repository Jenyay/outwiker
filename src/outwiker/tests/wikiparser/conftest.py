"""Common fixtures for the wiki parser tests."""

import pytest

from outwiker.api.core.tree import WikiPage
from outwiker.core.application import Application
from outwiker.pages.wiki.parser.wikiparser import Parser
from outwiker.pages.wiki.parserfactory import ParserFactory


@pytest.fixture
def parser(application: Application, page: WikiPage) -> Parser:
    """
    Wiki parser of the page defined by the test module.

    The page fixture is defined by each test module on its own (a page with
    the attachments, with the known dates, etc.), so the parser is created
    over the page of the module using it.
    """
    return ParserFactory().make(page, application)
