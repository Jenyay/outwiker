"""Tests for the factory of the HTML improvers."""

from collections.abc import Iterator

import pytest

from outwiker.core.application import Application
from outwiker.core.htmlimprover import BrHtmlImprover, HtmlImprover
from outwiker.core.htmlimproverfactory import HtmlImproverFactory


class ExampleImprover1(HtmlImprover):
    def _appendLineBreaks(self, text):
        pass


class ExampleImprover2(HtmlImprover):
    def _appendLineBreaks(self, text):
        pass


@pytest.fixture
def with_test_improvers(application: Application) -> Iterator[None]:
    """Register the test improvers for the factories created inside the test."""
    application.onPrepareHtmlImprovers += _add_test_improvers

    yield

    application.onPrepareHtmlImprovers -= _add_test_improvers


def _add_test_improvers(factory: HtmlImproverFactory) -> None:
    factory.add("test1", ExampleImprover1(), "")
    factory.add("test2", ExampleImprover2(), "")


def test_type(application: Application):
    """Unknown improver names produce the default line breaks improver."""
    factory = HtmlImproverFactory(application)
    assert type(factory["brimprover"]) == BrHtmlImprover
    assert type(factory["pimprover"]) == BrHtmlImprover
    assert type(factory["test1"]) == BrHtmlImprover
    assert type(factory["test2"]) == BrHtmlImprover


def test_type_default(application: Application):
    """An empty improver name produces the default improver."""
    improver = HtmlImproverFactory(application)[""]
    assert type(improver) == BrHtmlImprover


def test_type_none(application: Application):
    """The None improver name produces the default improver."""
    improver = HtmlImproverFactory(application)[None]
    assert type(improver) == BrHtmlImprover


def test_add_improvers(application: Application, with_test_improvers: None):
    """The improvers registered by the event handlers are available."""
    factory = HtmlImproverFactory(application)

    assert type(factory["test1"]) == ExampleImprover1
    assert type(factory["test2"]) == ExampleImprover2
