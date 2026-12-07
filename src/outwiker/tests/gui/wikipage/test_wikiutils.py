"""Tests for the wiki helpers finding the commands and tables by position."""

from outwiker.pages.wiki.tableactions import getTableByPos
from outwiker.pages.wiki.utils import getCommandsByPos


def test_get_commands_by_pos_empty():
    text = ""
    pos = 0

    result = getCommandsByPos(text, pos)
    assert result == []


def test_get_commands_by_pos_out_01():
    text = "(:command:)(:commandend:)"
    pos = 0

    result = getCommandsByPos(text, pos)
    assert result == []


def test_get_commands_by_pos_out_02():
    text = "(:command:)(:commandend:)"
    pos = 25

    result = getCommandsByPos(text, pos)
    assert result == []


def test_get_commands_by_pos_in_01():
    text = "(:command:)(:commandend:)"
    pos = 1

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_get_commands_by_pos_in_02():
    text = "(:command:)(:commandend:)"
    pos = 24

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_get_commands_by_pos_in_03():
    text = "(:command:)"
    pos = 1

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_get_commands_by_pos_in_04():
    text = "(:command2:)(:command:)(:commandend:)"
    pos = 12

    result = getCommandsByPos(text, pos)
    assert len(result) == 0


def test_get_commands_by_pos_in_05():
    text = "(:command2:)(:command:)(:commandend:)"
    pos = 13

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_get_commands_by_pos_nested_01():
    text = "(:command:)(:comamnd2:)(:command2end:)(:commandend:)"
    pos = 1

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_get_commands_by_pos_nested_02():
    text = "(:command:)(:command2:)(:command2end:)(:commandend:)"
    pos = 13

    result = getCommandsByPos(text, pos)
    assert len(result) == 2
    assert result[0].groupdict()["name"] == "command"
    assert result[1].groupdict()["name"] == "command2"


def test_get_commands_by_pos_nested_03():
    text = "(:command:)(:command2:)(:command2end:)(:commandend:)"
    pos = 25

    result = getCommandsByPos(text, pos)
    assert len(result) == 2
    assert result[0].groupdict()["name"] == "command"
    assert result[1].groupdict()["name"] == "command2"


def test_get_commands_by_pos_nested_04():
    text = "(:command:)(:command2:)(:command2end:)(:commandend:)"
    pos = 40

    result = getCommandsByPos(text, pos)
    assert len(result) == 1
    assert result[0].groupdict()["name"] == "command"


def test_table_by_pos_01():
    text = "(:table:)(:tableend:)"
    pos = 0

    result = getTableByPos(text, pos)
    assert result is None


def test_table_by_pos_02():
    text = "(:table:)(:tableend:)"
    pos = 1

    result = getTableByPos(text, pos)
    assert result == ""


def test_table_by_pos_03():
    text = "(:table:)(:tableend:)"
    pos = 21

    result = getTableByPos(text, pos)
    assert result is None


def test_table_by_pos_04():
    text = "(:table:)(:row:)(:rowend:)(:tableend:)"
    pos = 16

    result = getTableByPos(text, pos)
    assert result == ""


def test_table_by_pos_05():
    text = "(:table20:)(:row:)(:rowend:)(:table20end:)"
    pos = 16

    result = getTableByPos(text, pos)
    assert result == "20"


def test_table_by_pos_06():
    text = "(:table20:)(:row:)(:table3:)(:table3end:)(:rowend:)(:table20end:)"
    pos = 28

    result = getTableByPos(text, pos)
    assert result == "3"


def test_table_by_pos_07():
    text = (
        "(:table1:)(:table1end:)(:table20:)(:row:)(:table3:)(:table3end:)"
        "(:rowend:)(:table20end:)(:table4:)(:table4end:)"
    )
    pos = 51

    result = getTableByPos(text, pos)
    assert result == "3"


def test_table_by_pos_08_invalid():
    text = "(:tableqqq:)(:tableqqqend:)"
    pos = 2

    result = getTableByPos(text, pos)
    assert result is None
