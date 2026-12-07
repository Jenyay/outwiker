"""Tests for the titles and the descriptions of the actions."""

from outwiker.app.owapplication import OutWikerApplication
from outwiker.core.application import Application


def test_descriptions(
    application: Application, ow_application: OutWikerApplication
) -> None:
    """All the actions have a non-empty title and description."""
    for string_id in application.actionController.getActionsStrId():
        action = application.actionController.getAction(string_id)
        assert len(action.title) != 0, type(action)
        assert len(action.description) != 0, type(action)
