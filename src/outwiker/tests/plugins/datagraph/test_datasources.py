"""Tests for the data sources of the DataGraph plugin."""

from pathlib import Path
from typing import Any

import pytest

from outwiker.core.pluginsloader import PluginsLoader


@pytest.fixture
def file_source(plugin_loader: PluginsLoader) -> Any:
    """FileSource of the plugin (importable only after loading the plugin)."""
    from datagraph.datasources import FileSource

    return FileSource


@pytest.fixture
def string_source(plugin_loader: PluginsLoader) -> Any:
    """StringSource of the plugin (importable only after loading the plugin)."""
    from datagraph.datasources import StringSource

    return StringSource


@pytest.fixture
def data_file(tmp_path: Path) -> Path:
    """File the FileSource reads the data from."""
    return tmp_path / "data.txt"


def test_file_source_empty_01(file_source, data_file) -> None:
    data = """"""

    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 0, items


def test_file_source_empty_02(file_source, data_file) -> None:
    data = """
        
        
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_file_source_single_01(file_source, data_file) -> None:
    data = """123"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_file_source_single_02(file_source, data_file) -> None:
    data = """123    """
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_file_source_single_03(file_source, data_file) -> None:
    data = """   123    """
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_file_source_single_04(file_source, data_file) -> None:
    data = """123
        
        """
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_file_source_single_05(file_source, data_file) -> None:
    data = """123
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_file_source_one_col_01(file_source, data_file) -> None:
    data = """123
234
456"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_file_source_one_col_02(file_source, data_file) -> None:
    data = """123
234
456
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_file_source_one_col_03(file_source, data_file) -> None:
    data = """123
234
456

"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_file_source_one_col_04(file_source, data_file) -> None:
    data = """
    
123
234
4560

1000
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 4
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["4560"]
    assert items[3] == ["1000"]


def test_file_source_col_01(file_source, data_file) -> None:
    data = """123    456    789
234    100      111
456    101   99
-10\t55    66
20    30    40    """
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 5

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]
    assert items[2] == ["456", "101", "99"]
    assert items[3] == ["-10", "55", "66"]
    assert items[4] == ["20", "30", "40"]


def test_file_source_col_02(file_source, data_file) -> None:
    data = """
123    456    789
234    100      111
456    101   99
-10\t55    66
20    30    40    


"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 5

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]
    assert items[2] == ["456", "101", "99"]
    assert items[3] == ["-10", "55", "66"]
    assert items[4] == ["20", "30", "40"]


def test_file_source_col_03(file_source, data_file) -> None:
    data = """123    456    789
234    100      111
456    101
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 2

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_file_source_col_04(file_source, data_file) -> None:
    data = """123    456    789
234    100      111
456    101    99      78
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 2

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_file_source_skiprows_01(file_source, data_file) -> None:
    data = """
123    456    789
234    100      111
456    101    99
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file))

    items = list(source.getRowsIterator())
    assert len(items) == 3

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_file_source_skiprows_02(file_source, data_file) -> None:
    data = """Абырвалг
----
123    456    789
234    100      111
456    101    99
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file), skiprows=2)

    items = list(source.getRowsIterator())
    assert len(items) == 3

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_file_source_skiprows_03(file_source, data_file) -> None:
    data = """Абырвалг Абыр
----
123    456    789
234    100      111
456    101    99
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file), skiprows=0)

    items = list(source.getRowsIterator())
    assert len(items) == 1

    assert items[0] == ["Абырвалг", "Абыр"]


def test_file_source_skiprows_04(file_source, data_file) -> None:
    data = """Абырвалг Абыр
----
123    456    789
234    100      111
456    101    99
"""
    data_file.write_text(data, encoding="utf-8")
    source = file_source(str(data_file), skiprows=5)

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_file_source_invalid_01(file_source) -> None:
    source = file_source("invalid_fname.txt")

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_file_source_invalid_02(file_source, samplefiles_path: Path) -> None:
    source = file_source(str(samplefiles_path / "image.png"))

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_file_source_invalid_03(file_source, samplefiles_path: Path) -> None:
    source = file_source(str(samplefiles_path / "invalid.exe"))

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_file_source_invalid_04(file_source, samplefiles_path: Path) -> None:
    source = file_source(str(samplefiles_path / "text_1251.txt"))

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_string_source_empty_01(string_source) -> None:
    data = """"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_string_source_empty_02(string_source) -> None:
    data = """
        
        
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 0


def test_string_source_single_01(string_source) -> None:
    data = """123"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_string_source_single_02(string_source) -> None:
    data = """123    """
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_string_source_single_03(string_source) -> None:
    data = """   123    """
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_string_source_single_04(string_source) -> None:
    data = """123
        
        """
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_string_source_single_05(string_source) -> None:
    data = """123
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 1
    assert items[0] == ["123"]


def test_string_source_one_col_01(string_source) -> None:
    data = """123
234
456"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_string_source_one_col_02(string_source) -> None:
    data = """123
234
456
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_string_source_one_col_03(string_source) -> None:
    data = """123
234
456

"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 3
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["456"]


def test_string_source_one_col_04(string_source) -> None:
    data = """
    
123
234
4560

1000
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 4
    assert items[0] == ["123"]
    assert items[1] == ["234"]
    assert items[2] == ["4560"]
    assert items[3] == ["1000"]


def test_string_source_col_01(string_source) -> None:
    data = """123    456    789
234    100      111
456    101   99
-10\t55    66
20    30    40    """
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 5

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]
    assert items[2] == ["456", "101", "99"]
    assert items[3] == ["-10", "55", "66"]
    assert items[4] == ["20", "30", "40"]


def test_string_source_col_02(string_source) -> None:
    data = """
123    456    789
234    100      111
456    101   99
-10\t55    66
20    30    40    


"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 5

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]
    assert items[2] == ["456", "101", "99"]
    assert items[3] == ["-10", "55", "66"]
    assert items[4] == ["20", "30", "40"]


def test_string_source_col_03(string_source) -> None:
    data = """123    456    789
234    100      111
456    101
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 2

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_string_source_col_04(string_source) -> None:
    data = """123    456    789
234    100      111
456    101    99      78
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 2

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_string_source_skiprows_01(string_source) -> None:
    data = """
123    456    789
234    100      111
456    101    99
"""
    source = string_source(data)

    items = list(source.getRowsIterator())
    assert len(items) == 3

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_string_source_skiprows_02(string_source) -> None:
    data = """Абырвалг
----
123    456    789
234    100      111
456    101    99
"""
    source = string_source(data, skiprows=2)

    items = list(source.getRowsIterator())
    assert len(items) == 3

    assert items[0] == ["123", "456", "789"]
    assert items[1] == ["234", "100", "111"]


def test_string_source_skiprows_03(string_source) -> None:
    data = """Абырвалг Абыр
----
123    456    789
234    100      111
456    101    99
"""
    source = string_source(data, skiprows=0)

    items = list(source.getRowsIterator())
    assert len(items) == 1

    assert items[0] == ["Абырвалг", "Абыр"]


def test_string_source_skiprows_04(string_source) -> None:
    data = """Абырвалг Абыр
----
123    456    789
234    100      111
456    101    99
"""
    source = string_source(data, skiprows=5)

    items = list(source.getRowsIterator())
    assert len(items) == 0
