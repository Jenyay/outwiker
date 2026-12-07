"""Tests for the PolyAction class."""

from collections.abc import Iterator

import pytest

from outwiker.app.gui.mainwindow import MainWindow
from outwiker.core.application import Application
from outwiker.gui.actioncontroller import ActionController
from outwiker.gui.hotkey import HotKey
from outwiker.gui.polyaction import PolyAction
from outwiker.gui.theme import Theme


class ActionCounter:
    """Counter incremented by the polyaction callbacks."""

    def __init__(self) -> None:
        self.value = 0

    def add_one(self, params) -> None:
        self.value += 1

    def add_two(self, params) -> None:
        self.value += 2

    def add(self, param) -> None:
        self.value += param


@pytest.fixture
def counter() -> ActionCounter:
    """Counter of the polyaction calls."""
    return ActionCounter()


@pytest.fixture
def action_controller(
    application: Application, main_window: MainWindow
) -> Iterator[ActionController]:
    """
    Separate action controller with the removed configuration section.

    The configuration section is removed before and after the test.
    """
    controller = ActionController(main_window, application.config, Theme())
    application.config.remove_section(controller.configSection)

    yield controller

    application.config.remove_section(controller.configSection)


def test_empty(application: Application, action_controller: ActionController) -> None:
    """A registered polyaction returns its title and description."""
    strid = "test_id"
    title = "title"
    description = "description"
    hotkey = HotKey("F1")

    polyaction = PolyAction(application, strid, title, description)
    action_controller.register(polyaction, hotkey)

    assert action_controller.getAction(strid).title == title
    assert action_controller.getAction(strid).description == description

    polyaction.run(None)


def test_polymorph(application: Application) -> None:
    """The polyaction calls the function set by setFunc()."""
    strid = "test_id"
    title = "title"
    description = "description"
    polyaction = PolyAction(application, strid, title, description)
    counter = ActionCounter()

    polyaction.run(None)
    assert counter.value == 0

    polyaction.setFunc(counter.add_one)
    polyaction.run(None)
    assert counter.value == 1

    polyaction.run(None)
    assert counter.value == 2

    counter.value = 0
    polyaction.setFunc(counter.add_two)
    polyaction.run(0)
    assert counter.value == 2

    polyaction.setFunc(None)
    polyaction.run(0)
    assert counter.value == 2


def test_polymorph_param_1(application: Application) -> None:
    """The parameter passed to run() is passed to the callback."""
    strid = "test_id"
    title = "title"
    description = "description"
    polyaction = PolyAction(application, strid, title, description)

    counter = ActionCounter()
    polyaction.run(None)
    assert counter.value == 0

    polyaction.setFunc(counter.add)
    polyaction.run(5)
    assert counter.value == 5


def test_polymorph_param_2(
    application: Application,
    action_controller: ActionController,
) -> None:
    """The callback is set through the registered action."""
    strid = "test_id"
    title = "title"
    description = "description"
    counter = ActionCounter()

    polyaction = PolyAction(application, strid, title, description)
    action_controller.register(polyaction, None)

    action_controller.getAction(strid).run(None)
    assert counter.value == 0

    action_controller.getAction(strid).setFunc(counter.add)
    action_controller.getAction(strid).run(5)
    assert counter.value == 5
