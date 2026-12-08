"""Tests for the Registry class."""

import pytest

from outwiker.core.registry import Registry


def test_empty() -> None:
    reg = Registry({})
    assert not reg.has_section("параметр")
    assert not reg.has_option("раздел", "параметр")


def test_has_option_root() -> None:
    items = {"параметр": 1}
    reg = Registry(items)

    assert reg.has_option("параметр")


def test_has_section_root() -> None:
    items = {
        "параметр": 1,
        "раздел": {},
    }
    reg = Registry(items)

    assert not reg.has_section("параметр")
    assert reg.has_section("раздел")


def test_has_section_01() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    assert reg.has_section("раздел-1", "раздел-2")


def test_has_section_02() -> None:
    items = {
        "раздел-1": {
            "параметр": 1,
        },
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.has_section()


def test_has_option_01() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)
    assert reg.has_option("раздел-1", "параметр")


def test_has_option_02() -> None:
    items = {
        "раздел-1": {
            "параметр": 1,
        },
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.has_option()


def test_get_root() -> None:
    items = {
        "параметр": 1,
    }
    reg = Registry(items)

    assert reg.get("параметр") == 1


def test_get_section() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    assert reg.get("раздел-1", "параметр") == 1


def test_get_key_error_01() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("параметр")


def test_get_key_error_02() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("раздел-1", "параметр-2")


def test_get_key_error_03() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("раздел-2", "параметр")


def test_get_key_error_04() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get()


def test_get_key_error_05() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("раздел-1")


def test_get_key_error_06() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("раздел-1", default=10)


def test_get_key_error_07() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get(default=10)


def test_get_key_error_08() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
            "параметр": 1,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get("раздел-1", "раздел-2", default=10)


def test_get_default_01() -> None:
    items = {}
    reg = Registry(items)

    assert reg.get("параметр", default=1) == 1


def test_get_default_02() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 1,
            },
        },
    }
    reg = Registry(items)
    assert reg.get("раздел-1", "раздел-2", "параметр", default=10) == 1


def test_get_default_03() -> None:
    items = {
        "раздел-1": {
            "параметр": 1,
        },
    }
    reg = Registry(items)
    assert reg.get("раздел-1", "раздел-2", "параметр", default=10) == 10


def test_get_default_04() -> None:
    items = {
        "раздел-1": {
            "параметр": 1,
        },
    }
    reg = Registry(items)
    assert reg.get("раздел-1", "параметр-2", default=10) == 10


def test_get_bool_01() -> None:
    items = {
        "параметр": True,
    }
    reg = Registry(items)
    assert reg.getbool("параметр")


def test_get_bool_02() -> None:
    items = {
        "параметр": False,
    }
    reg = Registry(items)
    assert not reg.getbool("параметр")


def test_get_bool_03() -> None:
    items = {
        "параметр": True,
    }
    reg = Registry(items)
    assert reg.getbool("параметр", default=False)


def test_get_bool_04() -> None:
    items = {}
    reg = Registry(items)
    assert reg.getbool("параметр", default=True)


def test_get_bool_05() -> None:
    items = {
        "параметр": 110,
    }
    reg = Registry(items)
    assert not reg.getbool("параметр", default=False)


def test_get_bool_error_00() -> None:
    items = {
        "параметр": 110,
    }
    reg = Registry(items)
    with pytest.raises(ValueError):
        reg.getbool("параметр")


def test_get_bool_error_01() -> None:
    items = {}
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getbool("параметр")


def test_get_bool_error_02() -> None:
    items = {
        "раздел": {},
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getbool("раздел")


def test_get_bool_error_04() -> None:
    items = {}
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getbool()


def test_get_int_error_00() -> None:
    items = {
        "параметр": "111",
    }
    reg = Registry(items)
    with pytest.raises(ValueError):
        reg.getint("параметр")


def test_get_int_error_01() -> None:
    items = {
        "параметр": {},
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getint("параметр")


def test_get_int_01() -> None:
    items = {
        "параметр": 100,
    }
    reg = Registry(items)
    assert reg.getint("параметр") == 100


def test_get_int_02() -> None:
    items = {}
    reg = Registry(items)
    assert reg.getint("параметр", default=100) == 100


def test_get_float_error_00() -> None:
    items = {
        "параметр": "111",
    }
    reg = Registry(items)
    with pytest.raises(ValueError):
        reg.getfloat("параметр")


def test_get_float_error_01() -> None:
    items = {
        "параметр": {},
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getfloat("параметр")


def test_get_float_01() -> None:
    items = {
        "параметр": 100.0,
    }
    reg = Registry(items)
    assert reg.getfloat("параметр") == 100.0


def test_get_float_02() -> None:
    items = {}
    reg = Registry(items)
    assert reg.getfloat("параметр", default=100.0) == 100.0


def test_get_float_03() -> None:
    items = {
        "параметр": 100,
    }
    reg = Registry(items)
    assert reg.getfloat("параметр") == 100


def test_get_str_error_00() -> None:
    items = {
        "параметр": 111,
    }
    reg = Registry(items)
    with pytest.raises(ValueError):
        reg.getstr("параметр")


def test_get_str_error_01() -> None:
    items = {
        "параметр": {},
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.getstr("параметр")


def test_get_str_01() -> None:
    items = {
        "параметр": "абырвалг",
    }
    reg = Registry(items)
    assert reg.getstr("параметр") == "абырвалг"


def test_get_str_02() -> None:
    items = {}
    reg = Registry(items)
    assert reg.getstr("параметр", default="абырвалг") == "абырвалг"


def test_create_section_error_01() -> None:
    items = {}
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.create_section()


def test_create_error_02() -> None:
    items = {
        "параметр": 111,
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.create_section("параметр")


def test_create_error_03() -> None:
    items = {
        "раздел": {
            "параметр": 1000,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.create_section("раздел", "параметр")


def test_create_error_04() -> None:
    items = {
        "параметр": 111,
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.create_section("параметр", "раздел")


def test_create_section_01() -> None:
    items = {}
    reg = Registry(items)
    reg.create_section("раздел")

    assert reg.has_section("раздел")


def test_create_section_02() -> None:
    items = {}
    reg = Registry(items)
    reg.create_section("раздел-1", "раздел-2")

    assert reg.has_section("раздел-1")
    assert reg.has_section("раздел-1", "раздел-2")


def test_create_section_03() -> None:
    items = {
        "раздел": {},
    }
    reg = Registry(items)
    reg.create_section("раздел")

    assert reg.has_section("раздел")


def test_create_section_04() -> None:
    items = {}
    reg = Registry(items)
    reg.create_section("раздел-1", "раздел-2")
    reg.create_section("раздел-1", "раздел-2")

    assert reg.has_section("раздел-1")
    assert reg.has_section("раздел-1", "раздел-2")


def test_remove_option_error_01() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_option()


def test_remove_option_error_02() -> None:
    items = {}
    reg = Registry(items)

    assert not reg.remove_option("параметр")


def test_remove_option_error_03() -> None:
    items = {
        "раздел": {},
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_option("раздел")


def test_remove_option_error_04() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_option("раздел-1", "раздел-2")


def test_remove_option_01() -> None:
    items = {
        "параметр": 100,
    }
    reg = Registry(items)
    result = reg.remove_option("параметр")

    assert result
    assert not reg.has_option("параметр")


def test_remove_option_02() -> None:
    items = {
        "раздел": {
            "параметр": 100,
        },
    }
    reg = Registry(items)
    result = reg.remove_option("раздел", "параметр")

    assert result
    assert not reg.has_option("раздел", "параметр")


def test_remove_option_03() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 100,
            },
        },
    }
    reg = Registry(items)
    result = reg.remove_option("раздел-1", "раздел-2", "параметр")

    assert result
    assert not reg.has_option("раздел-1", "раздел-2", "параметр")


def test_remove_section_error_01() -> None:
    items = {}
    reg = Registry(items)

    result = reg.remove_section("раздел")
    assert not result


def test_remove_section_error_02() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_section()


def test_remove_section_error_03() -> None:
    items = {
        "параметр": 100,
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_section()


def test_remove_section_error_04() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 100,
            }
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.remove_section("раздел-1", "раздел-2", "параметр")


def test_remove_section_01() -> None:
    items = {
        "раздел": {},
    }
    reg = Registry(items)
    result = reg.remove_section("раздел")

    assert result
    assert not reg.has_section("раздел")


def test_remove_section_02() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 100,
            }
        },
    }
    reg = Registry(items)
    result = reg.remove_section("раздел-1")

    assert result
    assert not reg.has_section("раздел-1")


def test_remove_section_03() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 100,
            }
        },
    }
    reg = Registry(items)
    result = reg.remove_section("раздел-1", "раздел-2")

    assert result
    assert reg.has_section("раздел-1")
    assert not reg.has_section("раздел-1", "раздел-2")


def test_set_error_01() -> None:
    items = {}
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.set()
    with pytest.raises(KeyError):
        reg.set("bla-bla-bla")


def test_set_error_02() -> None:
    items = {"раздел": {}}
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.set("раздел", 100)
    assert reg.has_section("раздел")


def test_set_error_03() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {},
        }
    }
    reg = Registry(items)
    with pytest.raises(KeyError):
        reg.set("раздел-1", "раздел-2", 100)
    assert reg.has_section("раздел-1", "раздел-2")


def test_set_01() -> None:
    items = {}
    reg = Registry(items)
    reg.set("параметр", 100)

    assert reg.has_option("параметр")
    assert reg.getint("параметр") == 100


def test_set_02() -> None:
    items = {
        "параметр": "111",
    }
    reg = Registry(items)
    reg.set("параметр", 100)

    assert reg.has_option("параметр")
    assert reg.getint("параметр") == 100


def test_set_03() -> None:
    items = {
        "раздел-1": {
            "параметр": "111",
        }
    }
    reg = Registry(items)
    reg.set("раздел-1", "параметр", 100)

    assert reg.has_option("раздел-1", "параметр")
    assert reg.getint("раздел-1", "параметр") == 100


def test_set_04() -> None:
    items = {}
    reg = Registry(items)
    reg.set("раздел-1", "параметр", 100)

    assert reg.has_option("раздел-1", "параметр")
    assert reg.getint("раздел-1", "параметр") == 100


def test_set_05() -> None:
    items = {}
    reg = Registry(items)
    reg.set("раздел-1", "раздел-2", "параметр", 100)

    assert reg.has_option("раздел-1", "раздел-2", "параметр")
    assert reg.getint("раздел-1", "раздел-2", "параметр") == 100


def test_get_subregistry_error_01() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get_subregistry()


def test_get_subregistry_error_02() -> None:
    items = {}
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get_subregistry("раздел")


def test_get_subregistry_error_03() -> None:
    items = {
        "параметр": 10,
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get_subregistry("параметр")


def test_get_subregistry_error_04() -> None:
    items = {
        "раздел": {
            "параметр": 10,
        },
    }
    reg = Registry(items)

    with pytest.raises(KeyError):
        reg.get_subregistry("раздел", "параметр")


def test_get_subregistry_01() -> None:
    items = {
        "раздел": {
            "параметр": 10,
        },
    }
    reg = Registry(items)
    subreg = reg.get_subregistry("раздел")

    assert subreg.has_option("параметр")


def test_get_subregistry_02() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 10,
            },
        },
    }
    reg = Registry(items)
    subreg = reg.get_subregistry("раздел-1")

    assert subreg.has_option("раздел-2", "параметр")


def test_get_subregistry_03_change() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 10,
            },
        },
    }
    reg = Registry(items)

    subreg = reg.get_subregistry("раздел-1")
    subreg.set("раздел-2", "параметр", 1000)

    assert subreg.getint("раздел-2", "параметр") == 1000
    assert reg.getint("раздел-1", "раздел-2", "параметр") == 1000


def test_get_subregistry_04_change() -> None:
    items = {
        "раздел-1": {
            "раздел-2": {
                "параметр": 10,
            },
        },
    }
    reg = Registry(items)

    subreg = reg.get_subregistry("раздел-1")
    subreg.create_section("раздел-2", "раздел-3")

    assert reg.has_section("раздел-1", "раздел-2", "раздел-3")
