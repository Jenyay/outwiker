"""Tests for the hot keys of the actions."""

from outwiker.app.gui import actionslist
from outwiker.core.application import Application
from outwiker.pages.html import htmlpage
from outwiker.pages.wiki import wikipage


def _find_duplicate(actions, item):
    """Return the action with the same hot key and area as the item."""
    for other_item in actions:
        if (
            other_item != item
            and item.hotkey is not None
            and other_item.hotkey == item.hotkey
            and other_item.area == item.area
        ):
            return other_item


def test_duplicate(application: Application) -> None:
    """The actions must not have duplicate hot keys."""
    actions_list = (
        actionslist.actionsList
        + wikipage.wiki_actions
        + htmlpage.html_actions
        + actionslist.polyactionsList
    )

    duplicates = []
    for action_info in actions_list:
        if action_info not in duplicates:
            duplicate = _find_duplicate(actions_list, action_info)
            if duplicate is not None:
                print(
                    f"Hot keys duplicate: {action_info!s} <---> {duplicate!s} ---> {action_info.hotkey!s:<15}"
                )
                duplicates.append(duplicate)

    assert len(duplicates) == 0
