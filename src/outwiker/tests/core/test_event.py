"""Tests for the event handling."""

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree, loadNotesTree
from outwiker.core.application import Application
from outwiker.core.event import CustomEvents, Event
from outwiker.core.events import PAGE_UPDATE_CONTENT, PAGE_UPDATE_ICON, PAGE_UPDATE_TAGS
from outwiker.pages.text.textpage import TextPageFactory


class _EventState:
    """Counters and handlers for the Event class tests."""

    def __init__(self) -> None:
        self.value1 = 0
        self.value2 = 0
        self.value3 = 0
        self.value4 = 0

    def event1(self) -> None:
        self.value1 = 1

    def event2(self, param) -> None:
        self.value2 = 2

    def event3(self, param) -> None:
        self.value3 = 3

    def event4(self, param) -> None:
        self.value4 += 1

    def event_add_1(self, param) -> None:
        param.append(1)

    def event_add_2(self, param) -> None:
        param.append(2)

    def event_add_3(self, param) -> None:
        param.append(3)


class _EventsRecorder:
    """Counters and handlers of the application events."""

    def __init__(self) -> None:
        self.is_page_update = False
        self.is_page_create = False
        self.is_tree_update = False
        self.is_page_select = False

        self.page_update_sender = None
        self.page_create_sender = None
        self.tree_update_sender = None
        self.page_select_sender = None

        self.page_update_count = 0
        self.page_create_count = 0
        self.tree_update_count = 0
        self.page_select_count = 0
        self.page_attach_change_subdir_count = 0

        self.prev_kwargs = None

    def on_page_update(self, sender, **kwargs) -> None:
        self.is_page_update = True
        self.page_update_sender = sender
        self.page_update_count += 1
        self.prev_kwargs = kwargs

    def on_page_create(self, sender) -> None:
        self.is_page_create = True
        self.page_create_sender = sender
        self.page_create_count += 1

    def on_tree_update(self, sender) -> None:
        self.is_tree_update = True
        self.tree_update_sender = sender
        self.tree_update_count += 1

    def on_page_select(self, sender) -> None:
        self.is_page_select = True
        self.page_select_sender = sender
        self.page_select_count += 1

    def on_attach_subdir_changed(self, sender, params) -> None:
        self.page_attach_change_subdir_count += 1


@pytest.fixture
def events(application: Application) -> Iterator[_EventsRecorder]:
    """Subscriber to the application events."""
    recorder = _EventsRecorder()
    application.wikiroot = None

    application.onAttachSubdirChanged += recorder.on_attach_subdir_changed
    application.onTreeUpdate += recorder.on_tree_update
    application.onPageCreate += recorder.on_page_create
    application.onPageSelect += recorder.on_page_select
    application.onPageUpdate += recorder.on_page_update

    yield recorder

    application.wikiroot = None
    application.onAttachSubdirChanged -= recorder.on_attach_subdir_changed
    application.onTreeUpdate -= recorder.on_tree_update
    application.onPageCreate -= recorder.on_page_create
    application.onPageSelect -= recorder.on_page_select
    application.onPageUpdate -= recorder.on_page_update


def test_add_1() -> None:
    state = _EventState()
    event = Event()
    event += state.event1

    event()

    assert state.value1 == 1
    assert state.value2 == 0


def test_add_2() -> None:
    state = _EventState()
    event = Event()
    event += state.event2

    event(111)

    assert state.value1 == 0
    assert state.value2 == 2


def test_add_3() -> None:
    state = _EventState()
    event = Event()
    event += state.event2
    event += state.event3

    event(111)

    assert state.value2 == 2
    assert state.value3 == 3


def test_add_4() -> None:
    state = _EventState()
    event = Event()
    event += state.event4
    event += state.event4

    event(111)

    assert state.value4 == 1

    event -= state.event4
    event -= state.event4
    event -= state.event4


def test_remove_1() -> None:
    state = _EventState()
    event = Event()
    event += state.event1
    event -= state.event1

    event()

    assert state.value1 == 0


def test_remove_2() -> None:
    state = _EventState()
    event = Event()
    event += state.event2
    event += state.event3
    event -= state.event2

    event(111)

    assert state.value2 == 0
    assert state.value3 == 3


def test_remove_3() -> None:
    state = _EventState()
    event = Event()
    event -= state.event1


def test_clear_1() -> None:
    event = Event()
    assert len(event) == 0

    event.clear()
    assert len(event) == 0


def test_clear_2() -> None:
    state = _EventState()
    event = Event()
    event += state.event1
    event += state.event2

    event.clear()
    assert len(event) == 0

    event(111)

    assert state.value1 == 0
    assert state.value2 == 0


def test_priority_01() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 0)
    event(items)

    assert items == [1]


def test_priority_02() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 0)
    event.bind(state.event_add_2, 0)
    event(items)

    assert items == [1, 2]


def test_priority_03() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 0)
    event.bind(state.event_add_2, 0)
    event.bind(state.event_add_3, 0)
    event(items)

    assert items == [1, 2, 3]


def test_priority_04() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 1)
    event.bind(state.event_add_2, 0)
    event(items)

    assert items == [1, 2]


def test_priority_05() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 0)
    event.bind(state.event_add_2, 1)
    event(items)

    assert items == [2, 1]


def test_priority_06() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 10)
    event.bind(state.event_add_2, 10)
    event.bind(state.event_add_3, 1)
    event(items)

    assert items == [1, 2, 3]


def test_priority_07() -> None:
    state = _EventState()
    items = []
    event = Event()
    event.bind(state.event_add_1, 10)
    event.bind(state.event_add_2, 10)
    event.bind(state.event_add_3, 20)
    event(items)

    assert items == [3, 1, 2]


def test_custom_event_01() -> None:
    state = _EventState()
    cevent = CustomEvents()
    cevent.bind("event4", state.event4)

    cevent("event4", None)
    assert state.value4 == 1

    cevent("event4", None)
    assert state.value4 == 2

    cevent.unbind("event4", state.event4)

    cevent("event4", None)
    assert state.value4 == 2


def test_custom_event_02() -> None:
    state = _EventState()
    cevent = CustomEvents()
    cevent.bind("event4", state.event4)

    cevent("event4", None)
    assert state.value4 == 1

    cevent("event4", None)
    assert state.value4 == 2

    cevent.clear("event4")

    cevent("event4", None)
    assert state.value4 == 2


def test_custom_event_03() -> None:
    state = _EventState()
    cevent = CustomEvents()
    param = []
    cevent.bind("eventAdd1", state.event_add_1)
    cevent("eventAdd1", param)

    assert param == [1]
    cevent.clear("eventAdd1")


def test_custom_event_04() -> None:
    cevent = CustomEvents()
    cevent("unknown", None)


def test_load_01(events: _EventsRecorder, wiki_copy: Callable[[str], Path]) -> None:
    path = wiki_copy("testdata/samplewiki")

    assert not events.is_tree_update
    loadNotesTree(path)

    assert not events.is_tree_update
    assert events.tree_update_sender is None
    assert events.tree_update_count == 0


def test_create_event(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)

    assert not events.is_tree_update
    assert events.tree_update_sender is None

    application.wikiroot = rootwiki

    # Create a top level page (not counting the root)
    events.is_page_create = False
    events.page_create_sender = None

    TextPageFactory().create(rootwiki, "Страница 1", [])

    assert events.is_page_create
    assert events.page_create_sender == rootwiki["Страница 1"]

    # Create one more page
    events.is_page_create = False
    events.page_create_sender = None

    TextPageFactory().create(rootwiki, "Страница 2", [])

    assert events.is_page_create
    assert events.page_create_sender == rootwiki["Страница 2"]

    # Create a subpage
    events.is_page_create = False
    events.page_create_sender = None

    TextPageFactory().create(rootwiki["Страница 2"], "Страница 3", [])

    assert events.is_page_create
    assert events.page_create_sender == rootwiki["Страница 2/Страница 3"]


def test_create_no_event(
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)

    assert not events.is_tree_update
    assert events.tree_update_sender is None

    # Create a top level page (not counting the root)
    events.is_page_create = False
    events.page_create_sender = None

    TextPageFactory().create(rootwiki, "Страница 1", [])

    assert not events.is_page_create
    assert events.page_create_sender is None


def test_update_content_event(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events firing on the page content update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    application.wikiroot = rootwiki

    # Change the page content
    rootwiki["Страница 1"].content = "1111"

    assert events.is_page_update
    assert events.page_update_sender == rootwiki["Страница 1"]
    assert events.prev_kwargs["change"] == PAGE_UPDATE_CONTENT


def test_update_content_no_event(
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events not firing on the page content update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    # Change the page content
    rootwiki["Страница 1"].content = "1111"

    assert not events.is_page_update
    assert events.page_update_sender is None


def test_update_tags_event(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events firing on the page tags update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    application.wikiroot = rootwiki

    # Change the page tags
    rootwiki["Страница 1"].tags = ["test"]

    assert events.is_page_update
    assert events.page_update_sender == rootwiki["Страница 1"]
    assert events.prev_kwargs["change"] == PAGE_UPDATE_TAGS


def test_update_tags_no_event(
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events not firing on the page tags update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    # Change the page tags
    rootwiki["Страница 1"].tags = ["test"]

    assert not events.is_page_update
    assert events.page_update_sender is None


def test_update_icon(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events firing on the page icon update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    application.wikiroot = rootwiki

    # Change the page icon
    rootwiki["Страница 1"].icon = "testdata/images/feed.gif"

    assert events.is_page_update
    assert events.page_update_sender == rootwiki["Страница 1"]
    assert events.prev_kwargs["change"] == PAGE_UPDATE_ICON

    assert not events.is_tree_update


def test_update_icon_no_event(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    """Test the events not firing on the page icon update."""
    assert not events.is_tree_update
    assert not events.is_page_update
    assert not events.is_page_create

    # Create a wiki
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])

    application.wikiroot = rootwiki

    # Change the page icon
    rootwiki["Страница 1"].icon = "testdata/images/feed.gif"

    assert events.is_page_update
    assert events.page_update_sender == rootwiki["Страница 1"]

    assert not events.is_tree_update


def test_page_select_create(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])
    TextPageFactory().create(rootwiki, "Страница 2", [])
    TextPageFactory().create(rootwiki["Страница 2"], "Страница 3", [])

    application.wikiroot = rootwiki

    assert rootwiki.selectedPage is None

    rootwiki.selectedPage = rootwiki["Страница 1"]

    assert rootwiki.selectedPage == rootwiki["Страница 1"]
    assert events.is_page_select
    assert events.page_select_sender == rootwiki["Страница 1"]
    assert events.page_select_count == 1

    rootwiki.selectedPage = rootwiki["Страница 2/Страница 3"]

    assert rootwiki.selectedPage == rootwiki["Страница 2/Страница 3"]
    assert events.is_page_select
    assert events.page_select_sender == rootwiki["Страница 2/Страница 3"]
    assert events.page_select_count == 2


def test_page_select_create_no_event(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])
    TextPageFactory().create(rootwiki, "Страница 2", [])
    TextPageFactory().create(rootwiki["Страница 2"], "Страница 3", [])

    application.wikiroot = rootwiki

    assert rootwiki.selectedPage is None

    rootwiki.selectedPage = rootwiki["Страница 1"]

    assert rootwiki.selectedPage == rootwiki["Страница 1"]
    assert events.is_page_select


def test_page_select_load(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    rootwiki = createNotesTree(wikiroot.path)
    TextPageFactory().create(rootwiki, "Страница 1", [])
    TextPageFactory().create(rootwiki, "Страница 2", [])
    TextPageFactory().create(rootwiki["Страница 2"], "Страница 3", [])

    document = loadNotesTree(wikiroot.path)
    application.wikiroot = document

    assert document.selectedPage is None

    document.selectedPage = document["Страница 1"]

    assert document.selectedPage == document["Страница 1"]
    assert events.is_page_select
    assert events.page_select_sender == document["Страница 1"]
    assert events.page_select_count == 1

    document.selectedPage = document["Страница 2/Страница 3"]

    assert document.selectedPage == document["Страница 2/Страница 3"]
    assert events.is_page_select
    assert events.page_select_sender == document["Страница 2/Страница 3"]
    assert events.page_select_count == 2


def test_change_attach_subdir(
    application: Application,
    wikiroot: WikiDocument,
    events: _EventsRecorder,
) -> None:
    rootwiki = createNotesTree(wikiroot.path)
    page = TextPageFactory().create(rootwiki, "Страница 1", [])
    application.wikiroot = rootwiki

    page.currentAttachSubdir = "xxx"

    assert events.page_attach_change_subdir_count == 1
