"""Tests for the controller of the tags panel."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument
from outwiker.app.gui.tagspanelcontroller import TagsPanelController
from outwiker.core.application import Application
from outwiker.core.tagslist import TagsList
from outwiker.pages.text.textpage import TextPageFactory


class FakeTagsPanel:
    """Tags panel stub storing the tags and the marks."""

    def __init__(self):
        self.tags = []
        self.marks = []

    def Bind(self, eventClass, handler):
        pass

    def clearTags(self):
        self.tags = []

    def setTags(self, tagsList: TagsList):
        self.tags = tagsList.tags

    def clearMarks(self):
        self.marks = []

    def mark(self, tag, marked=True):
        if marked:
            self.__setMark(tag)
        else:
            self.__removeMark(tag)

    def mark_list(self, tags, marked=True):
        for tag in tags:
            self.mark(tag, marked)

    def __setMark(self, tag):
        self.marks.append(tag)

    def __removeMark(self, tag):
        self.marks.remove(tag)

    def SetBackgroundColour(self, colour):
        pass

    def SetForegroundColour(self, colour):
        pass


@pytest.fixture
def tags_wiki(wikiroot: WikiDocument) -> WikiDocument:
    """Wiki with the pages carrying different tags."""
    factory = TextPageFactory()
    factory.create(wikiroot, "Страница 1", ["тег 1"])
    factory.create(wikiroot, "Страница 2", ["тег 1", "тег 2"])
    factory.create(wikiroot["Страница 2"], "Страница 3", ["тег 3"])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", [])
    factory.create(wikiroot["Страница 1"], "Страница 5", ["тег 4", "тег 1"])

    return wikiroot


@pytest.fixture
def opened_wiki(
    application: Application, tags_wiki: WikiDocument
) -> Iterator[WikiDocument]:
    """
    Wiki opened in the application without the selected page.

    The application is shared between the tests of the module, so the wiki is
    closed on teardown.
    """
    application.wikiroot = tags_wiki

    yield tags_wiki

    application.wikiroot = None


def test_create_tags_panel_controller(
    application: Application, opened_wiki: WikiDocument
):
    panel = FakeTagsPanel()

    assert panel.tags == []

    TagsPanelController(panel, application)

    assert "тег 1" in panel.tags
    assert "тег 2" in panel.tags
    assert "тег 3" in panel.tags
    assert "тег 4" in panel.tags

    assert panel.marks == []


def test_select_page_1(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    opened_wiki.selectedPage = opened_wiki["Страница 1"]
    assert "тег 1" in panel.marks

    opened_wiki.selectedPage = opened_wiki["Страница 2/Страница 3"]
    assert "тег 3" in panel.marks

    opened_wiki.selectedPage = opened_wiki["Страница 1/Страница 5"]
    assert "тег 1" in panel.marks
    assert "тег 4" in panel.marks

    opened_wiki.selectedPage = None
    assert panel.marks == []


def test_select_page_2(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    opened_wiki.selectedPage = opened_wiki["Страница 1"]
    assert "тег 1" in panel.marks

    application.wikiroot = None
    assert panel.marks == []


def test_tags_change(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    opened_wiki.selectedPage = opened_wiki["Страница 1"]
    assert "тег 1" in panel.marks

    opened_wiki["Страница 1"].tags = ["тег 1", "тег 2", "тег 666"]
    assert "тег 1" in panel.marks
    assert "тег 2" in panel.marks
    assert "тег 666" in panel.marks


def test_change_tags(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    opened_wiki["Страница 2"].tags = ["бла-бла-бла"]

    assert "тег 1" in panel.tags
    assert "тег 2" not in panel.tags
    assert "тег 3" in panel.tags
    assert "тег 4" in panel.tags
    assert "бла-бла-бла" in panel.tags


def test_page_remove(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    opened_wiki["Страница 2"].remove()

    assert "тег 1" in panel.tags
    assert "тег 2" not in panel.tags
    assert "тег 3" not in panel.tags
    assert "тег 4" in panel.tags


def test_page_create(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    TextPageFactory().create(opened_wiki, "Страница 10", ["тег 10"])

    assert "тег 10" in panel.tags
    assert "тег 1" in panel.tags
    assert "тег 2" in panel.tags
    assert "тег 3" in panel.tags
    assert "тег 4" in panel.tags


def test_clear(application: Application, opened_wiki: WikiDocument):
    panel = FakeTagsPanel()
    TagsPanelController(panel, application)

    assert len(panel.tags) > 0

    application.wikiroot = None

    assert len(panel.tags) == 0
