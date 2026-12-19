"""Tests for the order of the pages in the tree."""

from collections.abc import Iterator

import pytest

from outwiker.api.core.tree import WikiDocument, loadNotesTree
from outwiker.core.application import Application
from outwiker.core.config import IntegerOption, PageConfig
from outwiker.core.pageorder import (
    OrderCalculatorAlphabetically,
    OrderCalculatorBottom,
    OrderCalculatorIndex,
)
from outwiker.pages.text.textpage import TextPageFactory


class _PageOrderRecorder:
    """Counter of the page order change events."""

    def __init__(self) -> None:
        self.count = 0
        self.sender = None

    def on_page_order(self, sender) -> None:
        self.count += 1
        self.sender = sender


@pytest.fixture
def order_events(application: Application) -> Iterator[_PageOrderRecorder]:
    """Subscriber to the page order change events."""
    recorder = _PageOrderRecorder()
    application.onPageOrderChange += recorder.on_page_order
    application.wikiroot = None

    yield recorder

    application.wikiroot = None
    application.onPageOrderChange -= recorder.on_page_order


def test_first_page(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])

    assert wikiroot["Страница 1"].order == 0
    assert len(wikiroot.children) == 1
    assert wikiroot.children[0] == wikiroot["Страница 1"]


def test_create_order_1(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 1", [])

    assert wikiroot["Страница 2"].order == 0
    assert wikiroot["Страница 1"].order == 1

    assert len(wikiroot.children) == 2

    assert wikiroot.children[0] == wikiroot["Страница 2"]
    assert wikiroot.children[1] == wikiroot["Страница 1"]


def test_create_order_2(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 3"].order == 1
    assert wikiroot["Страница 2"].order == 2

    assert len(wikiroot.children) == 3

    assert wikiroot.children[0] == wikiroot["Страница 1"]
    assert wikiroot.children[1] == wikiroot["Страница 3"]
    assert wikiroot.children[2] == wikiroot["Страница 2"]


def test_create_order_4(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 5", [])
    TextPageFactory().create(wikiroot, "Страница 7", [])

    wikiroot["Страница 7"].order = 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3

    TextPageFactory().create(wikiroot, "Страница 2", [])

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3
    assert wikiroot["Страница 2"].order == 4


def test_create_order_5(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 5", [])
    TextPageFactory().create(wikiroot, "Страница 7", [])

    wikiroot["Страница 7"].order = 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3

    TextPageFactory().create(wikiroot, "Страница 8", [])

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3
    assert wikiroot["Страница 8"].order == 4


def test_create_order_6(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 5", [])
    TextPageFactory().create(wikiroot, "Страница 7", [])

    wikiroot["Страница 7"].order = 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3

    TextPageFactory().create(wikiroot, "Страница 4", [])

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 5"].order == 3
    assert wikiroot["Страница 4"].order == 4


def test_create_order_7(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 5", [])
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 7", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])

    wikiroot["Страница 7"].order = 1

    assert wikiroot["Страница 5"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 1"].order == 2
    assert wikiroot["Страница 3"].order == 3

    TextPageFactory().create(wikiroot, "Страница 6", [])

    assert wikiroot["Страница 5"].order == 0
    assert wikiroot["Страница 7"].order == 1
    assert wikiroot["Страница 1"].order == 2
    assert wikiroot["Страница 3"].order == 3
    assert wikiroot["Страница 6"].order == 4


def test_create_order_8(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Плагины", [])
    TextPageFactory().create(wikiroot, "Абырвалг", [])
    TextPageFactory().create(wikiroot, "Тест", [])

    assert wikiroot["Плагины"].order == 0
    assert wikiroot["Абырвалг"].order == 1
    assert wikiroot["Тест"].order == 2

    wikiroot["Абырвалг"].title = "Ррррр"

    wiki = loadNotesTree(wikiroot.path)

    assert wiki["Плагины"].order == 0
    assert wiki["Ррррр"].order == 1
    assert wiki["Тест"].order == 2


def test_create_order_9(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(
        wikiroot, "Страница 5", [], OrderCalculatorAlphabetically()
    )

    TextPageFactory().create(
        wikiroot, "Страница 1", [], OrderCalculatorAlphabetically()
    )

    TextPageFactory().create(
        wikiroot, "Страница 2", [], OrderCalculatorAlphabetically()
    )

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 2"].order == 1
    assert wikiroot["Страница 5"].order == 2


def test_create_order_10(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 5", [], OrderCalculatorIndex(0))

    TextPageFactory().create(wikiroot, "Страница 1", [], OrderCalculatorIndex(0))

    TextPageFactory().create(wikiroot, "Страница 2", [], OrderCalculatorIndex(0))

    assert wikiroot["Страница 2"].order == 0
    assert wikiroot["Страница 1"].order == 1
    assert wikiroot["Страница 5"].order == 2


def test_create_order_11(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 5", [], OrderCalculatorBottom())

    TextPageFactory().create(wikiroot, "Страница 1", [], OrderCalculatorBottom())

    TextPageFactory().create(wikiroot, "Страница 2", [], OrderCalculatorBottom())

    assert wikiroot["Страница 5"].order == 0
    assert wikiroot["Страница 1"].order == 1
    assert wikiroot["Страница 2"].order == 2


def test_change_order_1(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move down although the page is already at the bottom
    wikiroot["Страница 4"].order += 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 2"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 4"].order == 3


def test_change_order_2(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move up although the page is already at the top
    wikiroot["Страница 1"].order -= 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 2"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 4"].order == 3


def test_change_order_3(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 4"].order -= 1

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 2"].order == 1
    assert wikiroot["Страница 4"].order == 2
    assert wikiroot["Страница 3"].order == 3


def test_change_order_4(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 4"].order -= 2

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 4"].order == 1
    assert wikiroot["Страница 2"].order == 2
    assert wikiroot["Страница 3"].order == 3


def test_change_order_5(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 2"].order += 2

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 3"].order == 1
    assert wikiroot["Страница 4"].order == 2
    assert wikiroot["Страница 2"].order == 3


def test_change_order_6(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 2"].order = 0

    assert wikiroot["Страница 2"].order == 0
    assert wikiroot["Страница 1"].order == 1
    assert wikiroot["Страница 3"].order == 2
    assert wikiroot["Страница 4"].order == 3


def test_change_order_7(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 2"].order = 3

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 3"].order == 1
    assert wikiroot["Страница 4"].order == 2
    assert wikiroot["Страница 2"].order == 3


def test_change_order_8(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 2"].order = 100

    assert wikiroot["Страница 1"].order == 0
    assert wikiroot["Страница 3"].order == 1
    assert wikiroot["Страница 4"].order == 2
    assert wikiroot["Страница 2"].order == 3


def test_change_order_9(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    wikiroot["Страница 4"].order = -100

    assert wikiroot["Страница 4"].order == 0
    assert wikiroot["Страница 1"].order == 1
    assert wikiroot["Страница 2"].order == 2
    assert wikiroot["Страница 3"].order == 3


def test_event_order_1(
    application: Application,
    wikiroot: WikiDocument,
    order_events: _PageOrderRecorder,
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    application.wikiroot = wikiroot

    # Move down although the page is already at the bottom
    wikiroot["Страница 4"].order += 1

    assert order_events.count == 0


def test_no_event_order_1(
    wikiroot: WikiDocument, order_events: _PageOrderRecorder
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move down although the page is already at the bottom
    wikiroot["Страница 4"].order += 1

    assert order_events.count == 0
    assert order_events.sender is None


def test_event_order_2(
    application: Application,
    wikiroot: WikiDocument,
    order_events: _PageOrderRecorder,
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    application.wikiroot = wikiroot

    # Move up although the page is already at the top
    wikiroot["Страница 1"].order -= 1

    assert order_events.count == 0


def test_no_event_order_2(
    wikiroot: WikiDocument, order_events: _PageOrderRecorder
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move up although the page is already at the top
    wikiroot["Страница 1"].order -= 1

    assert order_events.count == 0
    assert order_events.sender is None


def test_event_order_3(
    application: Application,
    wikiroot: WikiDocument,
    order_events: _PageOrderRecorder,
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    application.wikiroot = wikiroot

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order += 1

    assert order_events.count == 1
    assert order_events.sender == wikiroot["Страница 1"]


def test_no_event_order_3(
    wikiroot: WikiDocument, order_events: _PageOrderRecorder
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order += 1

    assert order_events.count == 0
    assert order_events.sender is None


def test_event_order_4(
    application: Application,
    wikiroot: WikiDocument,
    order_events: _PageOrderRecorder,
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    application.wikiroot = wikiroot

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order += 2

    assert order_events.count == 1
    assert order_events.sender == wikiroot["Страница 1"]


def test_no_event_order_4(
    wikiroot: WikiDocument, order_events: _PageOrderRecorder
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order += 2

    assert order_events.count == 0
    assert order_events.sender is None


def test_event_order_5(
    application: Application,
    wikiroot: WikiDocument,
    order_events: _PageOrderRecorder,
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    application.wikiroot = wikiroot

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order = 2

    assert order_events.count == 1
    assert order_events.sender == wikiroot["Страница 1"]


def test_no_event_order_5(
    wikiroot: WikiDocument, order_events: _PageOrderRecorder
) -> None:
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 4", [])

    # Move down although the page is already at the bottom
    wikiroot["Страница 1"].order = 2

    assert order_events.count == 0
    assert order_events.sender is None


def test_loading_1(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 0", [])
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])

    wiki = loadNotesTree(wikiroot.path)

    assert wiki["Страница 0"].order == 0
    assert wiki["Страница 1"].order == 1
    assert wiki["Страница 2"].order == 2
    assert wiki["Страница 3"].order == 3


def test_loading_2(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 0", [])
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])

    wikiroot["Страница 0"].order += 1

    wiki = loadNotesTree(wikiroot.path)

    assert wiki["Страница 1"].order == 0
    assert wiki["Страница 0"].order == 1
    assert wiki["Страница 2"].order == 2
    assert wiki["Страница 3"].order == 3


def test_loading_3(wikiroot: WikiDocument) -> None:
    TextPageFactory().create(wikiroot, "Страница 0", [])
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])

    wikiroot["Страница 0"].order += 1
    wikiroot["Страница 3"].order -= 1

    wiki = loadNotesTree(wikiroot.path)

    assert wiki["Страница 1"].order == 0
    assert wiki["Страница 0"].order == 1
    assert wiki["Страница 3"].order == 2
    assert wiki["Страница 2"].order == 3


def test_loading_old_version(wikiroot: WikiDocument) -> None:
    """Reading a wiki of an old version without the order parameter."""
    TextPageFactory().create(wikiroot, "Страница 1", [])
    TextPageFactory().create(wikiroot, "Страница 0", [])
    TextPageFactory().create(wikiroot, "Страница 3", [])
    TextPageFactory().create(wikiroot, "Страница 2", [])

    # Remove the order parameters
    IntegerOption(
        wikiroot["Страница 0"].params,
        PageConfig.sectionName,
        PageConfig.orderParamName,
        -1,
    ).remove_option()
    IntegerOption(
        wikiroot["Страница 1"].params,
        PageConfig.sectionName,
        PageConfig.orderParamName,
        -1,
    ).remove_option()
    IntegerOption(
        wikiroot["Страница 2"].params,
        PageConfig.sectionName,
        PageConfig.orderParamName,
        -1,
    ).remove_option()
    IntegerOption(
        wikiroot["Страница 3"].params,
        PageConfig.sectionName,
        PageConfig.orderParamName,
        -1,
    ).remove_option()

    wiki = loadNotesTree(wikiroot.path)

    assert wiki["Страница 0"].order == 0
    assert wiki["Страница 1"].order == 1
    assert wiki["Страница 2"].order == 2
    assert wiki["Страница 3"].order == 3
