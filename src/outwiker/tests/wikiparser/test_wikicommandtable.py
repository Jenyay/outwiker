"""Tests for the (:table:) wiki command."""

from outwiker.pages.wiki.parser.commands.table import TableCommand
from outwiker.pages.wiki.parser.wikiparser import Parser


def test_command_empty(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    result = cmd.execute("", "")

    valid = """<table></table>"""
    assert result == valid


def test_parser_empty(wiki_parser: Parser) -> None:
    text = "(:table:)(:tableend:)"
    result = wiki_parser.toHtml(text)

    valid = """<table></table>"""
    assert result == valid


def test_table_empty_params(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    result = cmd.execute("border=1", "")

    valid = """<table border=1></table>"""
    assert result == valid


def test_parser_empty_params(wiki_parser: Parser) -> None:
    text = "(:table border=1:)(:tableend:)"
    result = wiki_parser.toHtml(text)

    valid = """<table border=1></table>"""
    assert result == valid


def test_table_empty_params_2(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    result = cmd.execute("border=1 width=100", "")

    valid = """<table border=1 width=100></table>"""
    assert result == valid


def test_parser_empty_params_2(wiki_parser: Parser) -> None:
    text = "(:table border=1 width=100:)(:tableend:)"
    result = wiki_parser.toHtml(text)

    valid = """<table border=1 width=100></table>"""
    assert result == valid


def test_parser_suffix(wiki_parser: Parser) -> None:
    text = "(:table2:)(:table2end:)"
    result = wiki_parser.toHtml(text)

    valid = """<table></table>"""
    assert result == valid


def test_parser_suffix_invalid(wiki_parser: Parser) -> None:
    text = "(:table20:)(:table20end:)"
    result = wiki_parser.toHtml(text)

    valid = """(:table20:)(:table20end:)"""
    assert result == valid


def test_command_single_row_01(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:cell:)ааа(:cell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_command_single_row_02(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:cell:)ааа(:cell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_command_many_row_01(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:cell:)ааа(:cell:)ббб(:row:)(:cell:)ввв(:cell:)ггг"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr><tr><td>ввв</td><td>ггг</td></tr></table>"""
    assert result == valid, result


def test_command_many_row_02(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:cell:)ааа(:cell:)ббб(:row:)(:cell:)ввв(:cell:)ггг(:cell:)"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr><tr><td>ввв</td><td>ггг</td><td></td></tr></table>"""
    assert result == valid, result


def test_command_many_row_03(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:cell:)ааа(:cell:)ббб(:row:)(:cell:)ввв(:cell:)ггг(:row:)"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr><tr><td>ввв</td><td>ггг</td></tr><tr></tr></table>"""
    assert result == valid, result


def test_command_many_row_04_params(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row rowparam=один:)(:cell cellparam=два:)ааа(:cell cellparam2=три cellparam3=четыре:)ббб(:row:)(:cell:)ввв(:cell:)ггг(:cell:)"""

    result = cmd.execute("", text)

    valid = """<table><tr rowparam=один><td cellparam=два>ааа</td><td cellparam2=три cellparam3=четыре>ббб</td></tr><tr><td>ввв</td><td>ггг</td><td></td></tr></table>"""
    assert result == valid, result


def test_command_many_row_05(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)
(:cell:)ааа
(:cell:)ббб
(:row:)
(:cell:)ввв
(:cell:)ггг"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr><tr><td>ввв</td><td>ггг</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_01(wiki_parser: Parser) -> None:
    text = """(:table:)(:row:)(:cell:)ааа(:cell:)ббб(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_02(wiki_parser: Parser) -> None:
    text = """(:table:)(:cell:)ааа(:cell:)ббб(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_03(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_04(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_05(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа(:cellend:)
(:cell:)ббб(:cellend:)
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_06(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа(:cellend:)ййй
(:cell:)ббб(:cellend:)ццц
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>аааййй</td><td>бббццц</td></tr></table>"""
    assert result == valid, result


def test_parser_single_row_07(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)''ааа''(:cellend:)
(:cell:)ббб(:cellend:)
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td><i>ааа</i></td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_command_many_row_08(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)
(:cell:)ааа
(:cell:)ббб
(:rowend:)(:row:)
(:cell:)ввв
(:cell:)ггг
(:rowend:)"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><td>ббб</td></tr><tr><td>ввв</td><td>ггг</td></tr></table>"""
    assert result == valid, result


def test_parser_nested_01(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа(:table2:)(:table2end:)
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа<table></table></td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_nested_02(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа(:table2:)(:row2:)(:cell2:)111(:cell2:)222(:table2end:)
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа<table><tr><td>111</td><td>222</td></tr></table></td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_nested_03(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа(:table2:)(:row2:)(:cell2:)111(:cell2:)222(:row2:)(:cell2:)Абырвалг(:cell2:)Главрыба(:table2end:)
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа<table><tr><td>111</td><td>222</td></tr><tr><td>Абырвалг</td><td>Главрыба</td></tr></table></td><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_command_hcell_01(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:hcell:)ааа(:hcell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><th>ааа</th><th>ббб</th></tr></table>"""
    assert result == valid, result


def test_command_hcell_02(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:hcell:)ааа(:hcell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><th>ааа</th><th>ббб</th></tr></table>"""
    assert result == valid, result


def test_command_cell_hcell(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:cell:)ааа(:hcell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><td>ааа</td><th>ббб</th></tr></table>"""
    assert result == valid, result


def test_command_hcell_cell(wiki_parser: Parser) -> None:
    cmd = TableCommand(wiki_parser)
    text = """(:row:)(:hcell:)ааа(:cell:)ббб"""

    result = cmd.execute("", text)

    valid = """<table><tr><th>ааа</th><td>ббб</td></tr></table>"""
    assert result == valid, result


def test_parser_cell_hcell(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:cell:)ааа
(:hcell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><td>ааа</td><th>ббб</th></tr></table>"""
    assert result == valid, result


def test_parser_hcell_cell(wiki_parser: Parser) -> None:
    text = """(:table:)
(:row:)
(:hcell:)ааа
(:cell:)ббб
(:tableend:)"""
    result = wiki_parser.toHtml(text)

    valid = """<table><tr><th>ааа</th><td>ббб</td></tr></table>"""
    assert result == valid, result
