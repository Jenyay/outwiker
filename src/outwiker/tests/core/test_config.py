"""Tests for the configuration classes."""

import configparser
import datetime
import os
import shutil
from pathlib import Path

import pytest

from outwiker.core.config import (
    BooleanOption,
    Config,
    DateTimeOption,
    IntegerOption,
    JSONOption,
    ListOption,
    StcStyleOption,
    StringListSection,
    StringOption,
)
from outwiker.core.system import getConfigPath, getCurrentDir, getOS
from outwiker.gui.guiconfig import EditorConfig, TrayConfig
from outwiker.gui.stcstyle import StcStyle


@pytest.fixture
def config_file(tmp_path: Path) -> Path:
    """Path to a new config file in a temporary directory."""
    return tmp_path / "testconfig.ini"


@pytest.fixture
def config(config_file: Path) -> Config:
    """Config over a new file in a temporary directory."""
    return Config(str(config_file))


def test_get_set(config: Config) -> None:
    config.set("Секция 1", "Параметр 1", "Значение 1")
    config.set("Секция 1", "Параметр 2", 111)

    assert config.get("Секция 1", "Параметр 1") == "Значение 1"
    assert config.getint("Секция 1", "Параметр 2") == 111


def test_write(config: Config, config_file: Path) -> None:
    """Changed values are saved to the file immediately."""
    config.set("Секция 1", "Параметр 1", "Значение 1")
    config.set("Секция 1", "Параметр 2", 111)

    config2 = Config(str(config_file))
    assert config2.get("Секция 1", "Параметр 1") == "Значение 1"
    assert config2.getint("Секция 1", "Параметр 2") == 111


def test_remove_section(config: Config, config_file: Path) -> None:
    config.set("Секция 1", "Параметр 1", "Значение 1")
    config.set("Секция 1", "Параметр 2", 111)

    config.remove_section("Секция 1")

    config2 = Config(str(config_file))
    with pytest.raises(configparser.NoSectionError):
        config2.get("Секция 1", "Параметр 1")


def test_has_section(config: Config) -> None:
    config.set("Секция 1", "Параметр 1", "Значение 1")
    config.set("Секция 1", "Параметр 2", 111)

    assert config.has_section("Секция 1") is True

    config.remove_section("Секция 1")
    assert config.has_section("Секция 1") is False


def test_portable_config() -> None:
    """
    Check that the config location is determined correctly when it is stored
    in the folder with the program.
    """
    dirname = ".outwiker_test"
    fname = "outwiker_test.ini"

    program_dir = getCurrentDir()
    local_path = os.path.join(program_dir, fname)

    # Create the file next to the executable file
    with open(local_path, "w"):
        pass

    fullpath = getConfigPath(dirname, fname)

    assert local_path == fullpath

    # Remove the created file
    os.remove(local_path)


def test_not_portable_config1() -> None:
    """
    Check that the config location is determined correctly when it is stored
    in the profile folder.
    """
    dirname = ".outwiker_test"
    fname = "outwiker_test.ini"

    program_dir = getCurrentDir()
    local_path = os.path.join(program_dir, fname)

    # Just in case, check that there is no file in the local folder,
    # otherwise remove it
    if os.path.exists(local_path):
        os.remove(local_path)

    home_dir = os.path.join(getOS().settingsDir, dirname)
    home_path = os.path.join(home_dir, fname)

    # Remove the folder in the profile
    if os.path.exists(home_dir):
        shutil.rmtree(home_dir)

    fullpath = getConfigPath(dirname, fname)

    assert home_path == fullpath
    assert os.path.exists(home_dir)

    # Remove the folder in the profile
    if os.path.exists(home_dir):
        shutil.rmtree(home_dir)


def test_invalid_config_file(tmp_path: Path, samplefiles_path: Path) -> None:
    invalid_fname = "outwiker_invalid.ini"
    src_invalid_full_path = samplefiles_path / invalid_fname

    shutil.copy(src_invalid_full_path, tmp_path)

    fullpath = tmp_path / invalid_fname

    Config(str(fullpath))
    assert fullpath.exists()
    assert (tmp_path / (invalid_fname + ".bak")).exists()


@pytest.fixture
def options_config_file(tmp_path: Path) -> Path:
    """Config file with a small set of test values in a temporary directory."""
    path = tmp_path / "testconfig.ini"

    with open(path, "w", encoding="utf8") as fp:
        fp.write("[Test]\n")
        fp.write("intval=100\n")
        fp.write("boolval=True\n")
        fp.write("datetimeval=2012-08-25 16:18:24.171654\n")
        fp.write("datetimeerror=sdfasdfasdf\n")
        fp.write("strval=тест\n")

        fp.write("style_01=fore:#AAAAAA,back:#111111,bold,italic,underline\n")
        fp.write("style_02=back:#111111,bold,italic,underline\n")
        fp.write("style_03=bold\n")
        fp.write("style_invalid_01=asdfadsfads\n")

        fp.write("list1=элемент 1;элемент 2;элемент 3\n")
        fp.write("list2=элемент 1\n")
        fp.write("list3=\n")
        fp.write("list4=;\n")
        fp.write("list5=;;\n")
        fp.write("list6=элемент 1;\n")

        fp.write("list8=элемент 1|элемент 2|элемент 3\n")
        fp.write("list9=элемент 1\n")
        fp.write("list10=\n")
        fp.write("list11=|\n")
        fp.write("list12=элемент 1|\n")
        fp.write("list13=элемент 1 , элемент 2, элемент 3\n")

        fp.write("jsonval_01={}\n")
        fp.write('jsonval_02="строка"\n')
        fp.write("jsonval_03=[]\n")
        fp.write("jsonval_04=[1, 2, 3]\n")
        fp.write('jsonval_05={"x": 100}\n')

    return path


@pytest.fixture
def options_config(options_config_file: Path) -> Config:
    """Config over the file with the test values."""
    return Config(str(options_config_file))


# String options


def test_string_opt1(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "strval", "defaultval")
    assert opt.value == "тест"


def test_string_opt2(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "strval2", "defaultval")
    assert opt.value == "defaultval"


def test_string_opt3(options_config: Config, options_config_file: Path) -> None:
    opt = StringOption(options_config, "Test", "strval3", "defaultval")
    opt.value = "проверка"

    newconfig = Config(str(options_config_file))
    newopt = StringOption(newconfig, "Test", "strval3", "defaultval")

    assert newopt.value == "проверка"


def test_string_opt4(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "strval3", "defaultval")
    newopt = StringOption(options_config, "Test", "strval3", "defaultval")

    opt.value = "проверка"

    assert newopt.value == "проверка"


# Integer options


def test_int_opt1(options_config: Config) -> None:
    opt = IntegerOption(options_config, "Test", "intval", 777)
    assert opt.value == 100


def test_int_opt2(options_config: Config) -> None:
    opt = IntegerOption(options_config, "Test", "intval2", 777)
    assert opt.value == 777


def test_int_opt3(options_config: Config, options_config_file: Path) -> None:
    opt = IntegerOption(options_config, "Test", "intval3", 777)
    opt.value = 666

    newconfig = Config(str(options_config_file))
    newopt = IntegerOption(newconfig, "Test", "intval3", 888)

    assert newopt.value == 666


def test_int_opt4(options_config: Config) -> None:
    opt = IntegerOption(options_config, "Test", "intval3", 777)
    newopt = IntegerOption(options_config, "Test", "intval3", 888)

    opt.value = 666

    assert newopt.value == 666


# Date/time options


def test_date_time_opt1(options_config: Config) -> None:
    strdatetime = "2012-08-25 16:18:24.171654"

    opt = DateTimeOption(options_config, "Test", "datetimeval", None)
    assert opt.value == datetime.datetime.strptime(
        strdatetime, DateTimeOption.formatDate
    )


def test_date_time_opt2(options_config: Config) -> None:
    opt = DateTimeOption(options_config, "Test", "datetimeval_invalid", None)
    assert opt.value is None


def test_date_time_opt3(options_config: Config) -> None:
    default_value = datetime.datetime(2012, 8, 25)

    opt = DateTimeOption(options_config, "Test", "datetimeval_invalid", default_value)
    assert opt.value == default_value


def test_date_time_opt4(options_config: Config, options_config_file: Path) -> None:
    newdate = datetime.datetime(2012, 8, 25)
    opt = DateTimeOption(options_config, "Test", "datetimeval2", None)
    opt.value = newdate

    newconfig = Config(str(options_config_file))
    newopt = DateTimeOption(newconfig, "Test", "datetimeval2", None)

    assert newopt.value == newdate


def test_date_time_opt5(options_config: Config) -> None:
    default_value = datetime.datetime(2012, 8, 25)

    opt = DateTimeOption(options_config, "Test", "datetimeerror", default_value)
    assert opt.value == default_value


# Boolean options


def test_bool_opt1(options_config: Config) -> None:
    opt = BooleanOption(options_config, "Test", "Boolval", False)
    assert opt.value is True


def test_bool_opt2(options_config: Config) -> None:
    opt = BooleanOption(options_config, "Test", "Boolval2", False)
    assert opt.value is False


def test_bool_opt3(options_config: Config, options_config_file: Path) -> None:
    opt = BooleanOption(options_config, "Test", "Boolval3", False)
    opt.value = True

    newconfig = Config(str(options_config_file))
    newopt = BooleanOption(newconfig, "Test", "Boolval3", False)

    assert newopt.value is True


def test_bool_opt4(options_config: Config) -> None:
    opt = BooleanOption(options_config, "Test", "Boolval3", False)
    newopt = BooleanOption(options_config, "Test", "Boolval3", False)

    opt.value = True

    assert newopt.value is True


def test_bool_opt5(options_config: Config) -> None:
    options_config.set("Test", "Boolval", True)
    assert options_config.getbool("Test", "Boolval") is True


def test_bool_opt6(options_config: Config) -> None:
    options_config.set("Test", "Boolval", False)
    assert options_config.getbool("Test", "Boolval") is False


def test_bool_opt7(options_config: Config) -> None:
    options_config.set("Test", "Boolval", "True")
    assert options_config.getbool("Test", "Boolval") is True


def test_bool_opt8(options_config: Config) -> None:
    options_config.set("Test", "Boolval", "False")
    assert options_config.getbool("Test", "Boolval") is False


def test_bool_opt9(options_config: Config) -> None:
    options_config.set("Test", "Boolval", "   True   ")
    assert options_config.getbool("Test", "Boolval") is True


def test_bool_opt10(options_config: Config) -> None:
    options_config.set("Test", "Boolval", "   False   ")
    assert options_config.getbool("Test", "Boolval") is False


def test_bool_opt11(options_config: Config) -> None:
    options_config.set("Test", "Boolval", "   sdfasgfadsf   ")
    assert options_config.getbool("Test", "Boolval") is False


def test_remove_option1(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "strval", "Значение по умолчанию")
    assert opt.value == "тест"

    opt.remove_option()
    assert opt.value == "Значение по умолчанию"


def test_remove_option2(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "strval", "Значение по умолчанию")
    opt.remove_option()

    opt2 = StringOption(options_config, "Test", "strval", "Значение по умолчанию")
    assert opt2.value == "Значение по умолчанию"


def test_remove_option3(options_config: Config) -> None:
    opt = StringOption(options_config, "Test", "invalid", "Значение по умолчанию")
    opt.remove_option()


def test_list_option1(options_config: Config) -> None:
    opt1 = ListOption(options_config, "Test", "list1", [])
    assert opt1.value == ["элемент 1", "элемент 2", "элемент 3"]

    opt2 = ListOption(options_config, "Test", "list2", [])
    assert opt2.value == ["элемент 1"]

    opt3 = ListOption(options_config, "Test", "list3", [])
    assert opt3.value == [""]

    opt4 = ListOption(options_config, "Test", "list4", [])
    assert opt4.value == ["", ""]

    opt5 = ListOption(options_config, "Test", "list5", [])
    assert opt5.value == ["", "", ""]

    opt6 = ListOption(options_config, "Test", "list6", [])
    assert opt6.value == ["элемент 1", ""]

    opt7 = ListOption(options_config, "Test", "list7", [])
    assert opt7.value == []


def test_list_option2(options_config: Config) -> None:
    opt8 = ListOption(options_config, "Test", "list8", [], separator="|")
    assert opt8.value == ["элемент 1", "элемент 2", "элемент 3"]

    opt9 = ListOption(options_config, "Test", "list9", [], separator="|")
    assert opt9.value == ["элемент 1"]

    opt10 = ListOption(options_config, "Test", "list10", [], separator="|")
    assert opt10.value == [""]

    opt11 = ListOption(options_config, "Test", "list11", [], separator="|")
    assert opt11.value == ["", ""]

    opt12 = ListOption(options_config, "Test", "list12", [], separator="|")
    assert opt12.value == ["элемент 1", ""]


def test_list_option_strip(options_config: Config) -> None:
    opt13_1 = ListOption(
        options_config, "Test", "list13", [], separator=",", strip=False
    )
    assert opt13_1.value == ["элемент 1 ", " элемент 2", " элемент 3"]

    opt13_2 = ListOption(
        options_config, "Test", "list13", [], separator=",", strip=True
    )
    assert opt13_2.value == ["элемент 1", "элемент 2", "элемент 3"]


def test_save_list_option1(options_config: Config, options_config_file: Path) -> None:
    testlist = ["элемент 1", "элемент 2", "элемент 3"]

    opt = ListOption(options_config, "Test", "savelist", [])
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [])

    assert newopt.value == testlist

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == "элемент 1;элемент 2;элемент 3"


def test_save_list_option2(options_config: Config, options_config_file: Path) -> None:
    testlist = ["элемент 1"]

    opt = ListOption(options_config, "Test", "savelist", [])
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [])

    assert newopt.value == testlist

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == "элемент 1"


def test_save_list_option3(options_config: Config, options_config_file: Path) -> None:
    testlist: list[str] = []

    opt = ListOption(options_config, "Test", "savelist", [])
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [])

    assert newopt.value == [""]

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == ""


def test_save_list_option4(options_config: Config, options_config_file: Path) -> None:
    testlist = ["элемент 1", "элемент 2", "элемент 3"]

    opt = ListOption(options_config, "Test", "savelist", [], separator="|")
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [], separator="|")

    assert newopt.value == testlist

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == "элемент 1|элемент 2|элемент 3"


def test_save_list_option_strip(
    options_config: Config, options_config_file: Path
) -> None:
    testlist = [" элемент 1 ", " элемент 2", "элемент 3 "]

    opt = ListOption(options_config, "Test", "savelist", [], separator="|", strip=True)
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [], separator="|")

    assert newopt.value == ["элемент 1", "элемент 2", "элемент 3"]

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == "элемент 1|элемент 2|элемент 3"


def test_save_list_option5(options_config: Config, options_config_file: Path) -> None:
    testlist = ["элемент 1"]

    opt = ListOption(options_config, "Test", "savelist", [], separator="|")
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [], separator="|")

    assert newopt.value == testlist

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == "элемент 1"


def test_save_list_option6(options_config: Config, options_config_file: Path) -> None:
    testlist: list[str] = []

    opt = ListOption(options_config, "Test", "savelist", [], separator="|")
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [], separator="|")

    assert newopt.value == [""]

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == ""


def test_save_list_option7(options_config: Config, options_config_file: Path) -> None:
    testlist = [""]

    opt = ListOption(options_config, "Test", "savelist", [], separator="|")
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [], separator="|")

    assert newopt.value == testlist

    stringopt = StringOption(newconfig, "Test", "savelist", "")
    assert stringopt.value.strip() == ""


def test_save_list_option8(options_config: Config, options_config_file: Path) -> None:
    testlist = [""]

    opt = ListOption(options_config, "Test", "savelist", [])
    opt.value = testlist

    newconfig = Config(str(options_config_file))
    newopt = ListOption(newconfig, "Test", "savelist", [])

    assert newopt.value == testlist

    stringopt = StringOption(options_config, "Test", "savelist", "")
    assert stringopt.value.strip() == ""


def test_string_list_section1(options_config: Config) -> None:
    section = "listSection"
    paramname = "param_"

    testlist = ["Бла-бла-бла", "Строка 1", "Строка 2"]

    options_config.remove_section(section)
    opt = StringListSection(options_config, section, paramname)
    assert opt.value == []

    # Set the list
    opt.value = testlist
    assert len(opt.value) == 3
    assert opt.value[0] == "Бла-бла-бла"
    assert opt.value[1] == "Строка 1"
    assert opt.value[2] == "Строка 2"

    assert options_config.has_section(section)
    assert options_config.get(section, "param_0") == "Бла-бла-бла"
    assert options_config.get(section, "param_1") == "Строка 1"
    assert options_config.get(section, "param_2") == "Строка 2"
    options_config.remove_section(section)


def test_string_list_section2(options_config: Config) -> None:
    section = "listSection"
    paramname = "param_"

    testlist = ["Бла-бла-бла", "Строка 1", "Строка 2"]

    options_config.remove_section(section)
    opt = StringListSection(options_config, section, paramname)
    assert opt.value == []

    # Set the list
    opt.value = testlist

    opt_other = StringListSection(options_config, section, paramname)
    assert len(opt_other.value) == 3
    assert opt_other.value[0] == "Бла-бла-бла"
    assert opt_other.value[1] == "Строка 1"
    assert opt_other.value[2] == "Строка 2"
    options_config.remove_section(section)


def test_stc_style_01(options_config: Config) -> None:
    default_style = StcStyle()

    opt = StcStyleOption(options_config, "Test", "style_01", default_style)
    assert opt.value.fore == "#AAAAAA"
    assert opt.value.back == "#111111"
    assert opt.value.bold is True
    assert opt.value.italic is True
    assert opt.value.underline is True


def test_stc_style_02(options_config: Config) -> None:
    default_style = StcStyle()

    opt = StcStyleOption(options_config, "Test", "style_02", default_style)
    assert opt.value.fore == "#000000"
    assert opt.value.back == "#111111"
    assert opt.value.bold is True
    assert opt.value.italic is True
    assert opt.value.underline is True


def test_stc_style_03(options_config: Config) -> None:
    default_style = StcStyle()

    opt = StcStyleOption(options_config, "Test", "style_03", default_style)
    assert opt.value.fore == "#000000"
    assert opt.value.back == "#FFFFFF"
    assert opt.value.bold is True
    assert opt.value.italic is False
    assert opt.value.underline is False


def test_stc_style_invalid_01(options_config: Config) -> None:
    default_style = StcStyle()

    opt = StcStyleOption(options_config, "Test", "style_invalid_01", default_style)
    assert opt.value.fore == "#000000"
    assert opt.value.back == "#FFFFFF"
    assert opt.value.bold is False
    assert opt.value.italic is False
    assert opt.value.underline is False


def test_json_01(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_none", None)
    assert opt.value is None


def test_json_02(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_01", None)
    assert opt.value == {}


def test_json_03(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_02", None)
    assert opt.value == "строка"


def test_json_04(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_03", None)
    assert opt.value == []


def test_json_05(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_04", None)
    assert opt.value == [1, 2, 3]


def test_json_06(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "jsonval_05", None)
    assert opt.value["x"] == 100


def test_json_07(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "json_test", None)
    newopt = JSONOption(options_config, "Test", "json_test", None)

    opt.value = [1, 2, 3]

    assert newopt.value == [1, 2, 3]


def test_json_08(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "json_test", None)
    newopt = JSONOption(options_config, "Test", "json_test", None)

    opt.value = {"x": 100, "y": 200}

    assert newopt.value == {"x": 100, "y": 200}


def test_json_09(options_config: Config) -> None:
    opt = JSONOption(options_config, "Test", "json_test", None)
    newopt = JSONOption(options_config, "Test", "json_test", None)

    opt.value = "111\n222\n333"

    assert newopt.value == "111\n222\n333"


@pytest.fixture
def tray_config_file(tmp_path: Path) -> Path:
    """Path to a new config file for the tray config tests."""
    return tmp_path / "testconfig.ini"


@pytest.fixture
def tray_config(tray_config_file: Path) -> TrayConfig:
    """TrayConfig over a new config file in a temporary directory."""
    return TrayConfig(Config(str(tray_config_file)))


def test_tray_config_default(tray_config: TrayConfig) -> None:
    assert tray_config.minimizeToTray.value == 0
    assert tray_config.startIconized.value is False
    assert tray_config.alwaysShowTrayIcon.value is False


def test_tray_config_change(tray_config_file: Path) -> None:
    config = Config(str(tray_config_file))
    trayConfig = TrayConfig(config)

    newConfig = TrayConfig(config)

    newConfig.minimizeToTray.value = False
    # minimizeToTray is an IntegerOption, False is stored as 0
    assert trayConfig.minimizeToTray.value == 0

    newConfig.startIconized.value = True
    assert trayConfig.startIconized.value is True

    newConfig.alwaysShowTrayIcon.value = True
    assert trayConfig.alwaysShowTrayIcon.value is True


@pytest.fixture
def editor_config_file(tmp_path: Path) -> Path:
    """Path to a new config file for the editor config tests."""
    return tmp_path / "testconfig.ini"


@pytest.fixture
def editor_config(editor_config_file: Path) -> EditorConfig:
    """EditorConfig over a new config file in a temporary directory."""
    return EditorConfig(Config(str(editor_config_file)))


def test_editor_config_default(editor_config: EditorConfig) -> None:
    assert editor_config.lineNumbers.value is False
    assert editor_config.tabWidth.value == 4
    assert editor_config.fontSize.value == 10
    assert editor_config.fontName.value == ""
    assert editor_config.fontIsBold.value is False
    assert editor_config.fontIsItalic.value is False


def test_editor_config_change(editor_config_file: Path) -> None:
    config = Config(str(editor_config_file))
    editorConfig = EditorConfig(config)

    newConfig = EditorConfig(config)

    newConfig.lineNumbers.value = True
    assert editorConfig.lineNumbers.value is True

    newConfig.tabWidth.value = 8
    assert editorConfig.tabWidth.value == 8

    newConfig.fontSize.value = 12
    assert editorConfig.fontSize.value == 12

    newConfig.fontName.value = "Arial"
    assert editorConfig.fontName.value == "Arial"

    newConfig.fontIsBold.value = True
    assert editorConfig.fontIsBold.value is True

    newConfig.fontIsItalic.value = True
    assert editorConfig.fontIsItalic.value is True
