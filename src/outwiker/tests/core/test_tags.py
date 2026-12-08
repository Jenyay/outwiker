"""Tests for the tags list and tag commands."""

from pathlib import Path

import pytest

from outwiker.api.core.tree import WikiDocument, createNotesTree
from outwiker.core.tagscommands import (
    appendTag,
    appendTagsList,
    parseTagsList,
    removeTag,
    removeTagsFromBranch,
    renameTag,
    tagBranch,
)
from outwiker.core.tagslist import TagsList
from outwiker.pages.text.textpage import TextPageFactory


@pytest.fixture
def wikiroot(tmp_path: Path) -> WikiDocument:
    """Wiki with the fixed page tree used by the tag tests."""
    wikiroot = createNotesTree(tmp_path)

    factory = TextPageFactory()
    factory.create(wikiroot, "page 1", ["Метка 1", "Метка 2"])
    factory.create(wikiroot, "Страница 2", ["Метка 1", "Метка 3"])
    factory.create(wikiroot["Страница 2"], "Страница 3", ["Метка 2"])
    factory.create(wikiroot["Страница 2/Страница 3"], "Страница 4", ["Метка 1"])
    factory.create(wikiroot["page 1"], "page 5", ["Метка 4"])

    return wikiroot


def test_1(wikiroot: WikiDocument) -> None:
    tags = TagsList(wikiroot)

    assert len(tags) == 4

    assert len(tags["Метка 1"]) == 3
    assert wikiroot["page 1"] in tags["Метка 1"]
    assert wikiroot["Страница 2"] in tags["Метка 1"]
    assert wikiroot["Страница 2/Страница 3/Страница 4"] in tags["Метка 1"]


def test_parse_tags() -> None:
    tags_string = " метка 1 , Метка 2, метка 3,, , "

    tags = parseTagsList(tags_string)

    assert len(tags) == 3

    assert "метка 1" in tags
    assert "метка 2" in tags
    assert "метка 3" in tags


def test_append_tag(wikiroot: WikiDocument) -> None:
    appendTag(wikiroot["Страница 2"], "Метка 666")

    assert len(wikiroot["Страница 2"].tags) == 3
    assert "Метка 666".lower() in wikiroot["Страница 2"].tags
    assert "Метка 1".lower() in wikiroot["Страница 2"].tags
    assert "Метка 3".lower() in wikiroot["Страница 2"].tags


def test_append_tags_list(wikiroot: WikiDocument) -> None:
    appendTagsList(wikiroot["Страница 2"], ["Метка 111", "Метка 222", "Метка 333"])

    assert len(wikiroot["Страница 2"].tags) == 5
    assert "Метка 111".lower() in wikiroot["Страница 2"].tags
    assert "Метка 222".lower() in wikiroot["Страница 2"].tags
    assert "Метка 333".lower() in wikiroot["Страница 2"].tags
    assert "Метка 1".lower() in wikiroot["Страница 2"].tags
    assert "Метка 3".lower() in wikiroot["Страница 2"].tags


def test_copy_tags(wikiroot: WikiDocument) -> None:
    assert len(wikiroot["page 1"].tags) == 2

    appendTag(wikiroot["page 1"], "Метка 1")

    assert len(wikiroot["page 1"].tags) == 2


def test_tag_branch(wikiroot: WikiDocument) -> None:
    tagBranch(wikiroot["Страница 2"], ["Метка 111", "Метка 222"])

    assert len(wikiroot["Страница 2"].tags) == 4
    assert len(wikiroot["Страница 2/Страница 3"].tags) == 3
    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 3

    assert "Метка 111".lower() in wikiroot["Страница 2"].tags
    assert "Метка 111".lower() in wikiroot["Страница 2/Страница 3"].tags
    assert "Метка 111".lower() in wikiroot["Страница 2/Страница 3/Страница 4"].tags

    assert "Метка 222".lower() in wikiroot["Страница 2"].tags
    assert "Метка 222".lower() in wikiroot["Страница 2/Страница 3"].tags
    assert "Метка 222".lower() in wikiroot["Страница 2/Страница 3/Страница 4"].tags


def test_tag_root(wikiroot: WikiDocument) -> None:
    tagBranch(wikiroot, ["Метка 111", "Метка 222"])

    assert len(wikiroot["Страница 2"].tags) == 4
    assert len(wikiroot["Страница 2/Страница 3"].tags) == 3
    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 3

    assert "Метка 111".lower() in wikiroot["Страница 2"].tags
    assert "Метка 111".lower() in wikiroot["Страница 2/Страница 3"].tags
    assert "Метка 111".lower() in wikiroot["Страница 2/Страница 3/Страница 4"].tags

    assert "Метка 222".lower() in wikiroot["Страница 2"].tags
    assert "Метка 222".lower() in wikiroot["Страница 2/Страница 3"].tags
    assert "Метка 222".lower() in wikiroot["Страница 2/Страница 3/Страница 4"].tags

    assert "Метка 222".lower() in wikiroot["page 1"].tags
    assert "Метка 222".lower() in wikiroot["page 1/page 5"].tags


def test_remove_tag_1(wikiroot: WikiDocument) -> None:
    assert "Метка 3".lower() in wikiroot["Страница 2"].tags
    removeTag(wikiroot["Страница 2"], "Метка 3")
    assert "Метка 3".lower() not in wikiroot["Страница 2"].tags


def test_remove_tag_2(wikiroot: WikiDocument) -> None:
    assert "Метка 3".lower() in wikiroot["Страница 2"].tags
    removeTag(wikiroot["Страница 2"], "МеТкА 3")
    assert "Метка 3".lower() not in wikiroot["Страница 2"].tags


def test_remove_not_exists(wikiroot: WikiDocument) -> None:
    assert "Метка 333".lower() not in wikiroot["Страница 2"].tags
    removeTag(wikiroot["Страница 2"], "Метка 333")
    assert "Метка 333".lower() not in wikiroot["Страница 2"].tags


def test_append_exists(wikiroot: WikiDocument) -> None:
    appendTag(wikiroot["Страница 2"], "Метка 1")
    assert "Метка 1".lower() in wikiroot["Страница 2"].tags

    removeTag(wikiroot["Страница 2"], "Метка 1")
    assert "Метка 1".lower() not in wikiroot["Страница 2"].tags


def test_remove_tags_from_branch_1(wikiroot: WikiDocument) -> None:
    removeTagsFromBranch(wikiroot["Страница 2"], ["Метка 1"])

    assert len(wikiroot["Страница 2"].tags) == 1
    assert "метка 3" in wikiroot["Страница 2"].tags

    assert len(wikiroot["Страница 2/Страница 3"].tags) == 1
    assert "метка 2" in wikiroot["Страница 2/Страница 3"].tags

    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 0


def test_remove_tags_from_root(wikiroot: WikiDocument) -> None:
    removeTagsFromBranch(wikiroot, ["МеТкА 1"])

    assert len(wikiroot["Страница 2"].tags) == 1
    assert "метка 3" in wikiroot["Страница 2"].tags

    assert len(wikiroot["Страница 2/Страница 3"].tags) == 1
    assert "метка 2" in wikiroot["Страница 2/Страница 3"].tags

    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 0


def test_remove_tags_from_branch_2(wikiroot: WikiDocument) -> None:
    removeTagsFromBranch(wikiroot["Страница 2"], ["МеТкА 1", "Метка 1000"])

    assert len(wikiroot["Страница 2"].tags) == 1
    assert "метка 3" in wikiroot["Страница 2"].tags

    assert len(wikiroot["Страница 2/Страница 3"].tags) == 1
    assert "метка 2" in wikiroot["Страница 2/Страница 3"].tags

    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 0


def test_remove_tags_empty(wikiroot: WikiDocument) -> None:
    removeTagsFromBranch(wikiroot, [])

    assert len(wikiroot["page 1"].tags) == 2
    assert len(wikiroot["page 1/page 5"].tags) == 1
    assert len(wikiroot["Страница 2"].tags) == 2
    assert len(wikiroot["Страница 2/Страница 3"].tags) == 1
    assert len(wikiroot["Страница 2/Страница 3/Страница 4"].tags) == 1


def test_rename_tag(wikiroot: WikiDocument) -> None:
    renameTag(wikiroot, "МеТкА 1", "Черная метка")

    tags = TagsList(wikiroot)

    assert len(tags) == 4

    assert len(tags["Метка 1"]) == 0
    assert len(tags["Черная метка"]) == 3

    assert wikiroot["page 1"] in tags["Черная метка"]
    assert wikiroot["Страница 2"] in tags["Черная метка"]
    assert wikiroot["Страница 2/Страница 3/Страница 4"] in tags["Черная метка"]


def test_rename_tag_branch(wikiroot: WikiDocument) -> None:
    renameTag(wikiroot["Страница 2"], "МеТкА 1", "Черная метка")

    tags = TagsList(wikiroot)

    assert len(tags["Метка 1"]) == 1
    assert len(tags["Черная метка"]) == 2

    assert wikiroot["page 1"] in tags["Метка 1"]
    assert wikiroot["Страница 2"] in tags["Черная метка"]
    assert wikiroot["Страница 2/Страница 3/Страница 4"] in tags["Черная метка"]


def test_rename_not_exists(wikiroot: WikiDocument) -> None:
    renameTag(wikiroot, "МеТкА 666", "Черная метка")

    tags = TagsList(wikiroot)

    assert len(tags["Метка 1"]) == 3
    assert len(tags["Метка 666"]) == 0

    assert wikiroot["page 1"] in tags["Метка 1"]
    assert wikiroot["Страница 2"] in tags["Метка 1"]
    assert wikiroot["Страница 2/Страница 3/Страница 4"] in tags["Метка 1"]
