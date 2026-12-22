"""Tests for ThemeConfig."""

import pytest

from outwiker.core.config import Config
from outwiker.gui.guiconfig import ThemeConfig

OPTIONS = [
    ("mainPanesBackgroundColor", "MainWindow", "main_panes_background_color", ""),
    ("mainPanesTextColor", "MainWindow", "main_panes_text_color", ""),
    ("buttonsIconSize", "MainWindow", "ButtonsIconSize", 16),
    ("treeFontSize", "NotesTree", "FontSize", None),
    ("treeShowNoteIcons", "NotesTree", "ShowNoteIcons", True),
    ("treeExtraIconBookmark", "NotesTree", "ExtraIconBookmark", True),
    ("treeExtraIconReadOnly", "NotesTree", "ExtraIconReadOnly", True),
    ("treeIconSize", "NotesTree", "IconSize", 16),
    ("tabsMinTabWidth", "Tabs", "MinTabWidth", 150),
    ("tabsMaxTabWidth", "Tabs", "MaxTabWidth", 450),
    ("tabsMarginHorizontal", "Tabs", "MarginHorizontal", 8),
    ("tabsMarginVertical", "Tabs", "MarginVertical", 5),
    ("tabsIconSize", "Tabs", "IconSize", 16),
    ("tabsBackColorNormal", "Tabs", "BackColorNormal", ""),
    ("tabsBackColorHover", "Tabs", "BackColorHover", ""),
    ("tabsBackColorDowned", "Tabs", "BackColorDowned", ""),
    ("tabsBackColorDragged", "Tabs", "BackColorDragged", ""),
    ("tabsBackColorSelected", "Tabs", "BackColorSelected", ""),
    ("tabsFontColorNormal", "Tabs", "FontColorNormal", ""),
    ("tabsFontColorHover", "Tabs", "FontColorHover", ""),
    ("tabsFontColorDowned", "Tabs", "FontColorDowned", ""),
    ("tabsFontColorDragged", "Tabs", "FontColorDragged", ""),
    ("tabsFontColorSelected", "Tabs", "FontColorSelected", ""),
    ("tabsFontSize", "Tabs", "FontSize", 0),
    ("tabsBorderColor", "Tabs", "BorderColor", ""),
    ("tabsShowIcon", "Tabs", "showIcon", True),
    ("tabsShowCloseButton", "Tabs", "showCloseButton", True),
    ("tagsNormalFontColor", "Tags", "NormalFontColor", ""),
    ("tagsNormalHoverBackColor", "Tags", "NormalHoverBackColor", ""),
    ("tagsNormalHoverBorderColor", "Tags", "NormalHoverBorderColor", ""),
    ("tagsNormalHoverFontColor", "Tags", "NormalHoverFontColor", ""),
    ("tagsAddButtonColor", "Tags", "AddButtonColor", ""),
    ("tagsHoverAddButtonColor", "Tags", "HoverAddButtonColor", ""),
    ("tagsMarkedBackColor", "Tags", "MarkedBackColor", ""),
    ("tagsMarkedBorderColor", "Tags", "MarkedBorderColor", ""),
    ("tagsMarkedFontColor", "Tags", "MarkedFontColor", ""),
    ("tagsMarkedHoverBackColor", "Tags", "MarkedHoverBackColor", ""),
    ("tagsMarkedHoverBorderColor", "Tags", "MarkedHoverBorderColor", ""),
    ("tagsMarkedHoverFontColor", "Tags", "MarkedHoverFontColor", ""),
    ("tagsRemoveButtonColor", "Tags", "RemoveButtonColor", ""),
    ("tagsHoverRemoveButtonColor", "Tags", "HoverRemoveButtonColor", ""),
]


@pytest.fixture
def config(tmp_path) -> Config:
    return Config(str(tmp_path / "testconfig.ini"))


@pytest.mark.parametrize("attr, section, key, default", OPTIONS)
def test_theme_config_section_and_defaults(config, attr, section, key, default):
    theme_config = ThemeConfig(config)
    option = getattr(theme_config, attr)

    assert option.section == section
    assert option.param == key
    assert option.value == default


@pytest.mark.parametrize("attr, section, key, default", OPTIONS)
def test_theme_config_save_and_load(config, attr, section, key, default):
    theme_config = ThemeConfig(config)
    option = getattr(theme_config, attr)

    if default is None:
        new_value = 14
    elif isinstance(default, bool):
        new_value = not default
    elif isinstance(default, int):
        new_value = default + 1
    else:
        new_value = "#123456"

    option.value = new_value

    assert option.value == new_value
    assert config.get(section, key) == str(new_value)
