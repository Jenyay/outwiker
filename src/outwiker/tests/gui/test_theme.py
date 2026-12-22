import pytest

from outwiker.core.config import Config
from outwiker.gui.guiconfig import ThemeConfig
from outwiker.gui.theme import Theme, ThemeChangedParams


@pytest.fixture
def config(tmp_path) -> Config:
    return Config(str(tmp_path / "testconfig.ini"))


class EventHandler:
    def __init__(self):
        self.call_count = 0
        self.changed_sections: set[str] | None = None

    def __call__(self, params: ThemeChangedParams):
        self.call_count += 1
        self.changed_sections = params.changed_sections


def test_changed_init():
    theme = Theme()
    assert theme.changed == False


def test_changed_set():
    theme = Theme()
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, "#123456")
    assert theme.changed == True


def test_changed_set_none():
    theme = Theme()
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, None)
    assert theme.changed == False


def test_changed_set_default():
    theme = Theme()
    default = theme.getDefaults(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, default)
    assert theme.changed == False


def test_get_defaults_none():
    theme = Theme()
    default = theme.getDefaults(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, None)
    val = theme.get(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    assert val == default


def test_get_defaults_none_str():
    theme = Theme()
    default = theme.getDefaults(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, "None")
    val = theme.get(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    assert val == default


def test_get_defaults_empty():
    theme = Theme()
    default = theme.getDefaults(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, "")
    val = theme.get(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR)
    assert val == default


def test_event_changed():
    theme = Theme()
    handler = EventHandler()
    theme.onThemeChanged += handler
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, "#123456")
    theme.sendEvent()
    assert handler.call_count == 1
    assert Theme.SECTION_GENERAL in handler.changed_sections


def test_event_not_changed():
    theme = Theme()
    handler = EventHandler()
    theme.onThemeChanged += handler
    theme.sendEvent()
    assert handler.call_count == 0


def test_clear():
    theme = Theme()
    theme.set(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR, "#123456")
    handler = EventHandler()
    theme.onThemeChanged += handler
    theme.clear()
    theme.sendEvent()
    assert theme.changed == False
    assert handler.call_count == 0


def test_load_from_config(config: Config):
    theme_config = ThemeConfig(config)
    theme_config.mainPanesBackgroundColor.value = "#112233"
    theme_config.mainPanesTextColor.value = "#445566"
    theme_config.buttonsIconSize.value = 24
    theme_config.treeFontSize.value = 18
    theme_config.treeShowNoteIcons.value = False
    theme_config.treeExtraIconBookmark.value = False
    theme_config.treeExtraIconReadOnly.value = False
    theme_config.treeIconSize.value = 20
    theme_config.tabsBackColorNormal.value = "#010203"
    theme_config.tabsFontColorNormal.value = "#040506"
    theme_config.tabsFontSize.value = 14
    theme_config.tabsMinTabWidth.value = 200
    theme_config.tabsMaxTabWidth.value = 600
    theme_config.tabsShowIcon.value = False
    theme_config.tabsShowCloseButton.value = False
    theme_config.tagsNormalFontColor.value = "#070809"
    theme_config.tagsMarkedBackColor.value = "#0A0B0C"

    theme = Theme()
    theme.loadFromConfig(theme_config)

    assert theme.get(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR) == "#112233"
    assert theme.get(Theme.SECTION_GENERAL, Theme.TEXT_COLOR) == "#445566"
    assert theme.get(Theme.SECTION_GENERAL, Theme.TOOLBAR_ICON_SIZE) == 24
    assert (
        theme.get(Theme.SECTION_NOTIFICATION, Theme.NOTIFICATION_BACKGROUND_COLOR)
        == "#112233"
    )
    assert (
        theme.get(Theme.SECTION_NOTIFICATION, Theme.NOTIFICATION_TEXT_COLOR)
        == "#445566"
    )
    assert theme.get(Theme.SECTION_TREE, Theme.TREE_FONT_SIZE) == 18
    assert theme.get(Theme.SECTION_TREE, Theme.TREE_SHOW_NOTE_ICONS) is False
    assert theme.get(Theme.SECTION_TREE, Theme.TREE_EXTRA_ICON_BOOKMARK) is False
    assert theme.get(Theme.SECTION_TREE, Theme.TREE_EXTRA_ICON_READ_ONLY) is False
    assert theme.get(Theme.SECTION_TREE, Theme.TREE_ICON_SIZE) == 20
    assert (
        theme.get(Theme.SECTION_TABS, Theme.TABS_BACKGROUND_NORMAL_COLOR) == "#010203"
    )
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_FONT_NORMAL_COLOR) == "#040506"
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_FONT_SIZE) == 14
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_MIN_WIDTH) == 200
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_MAX_WIDTH) == 600
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_SHOW_ICONS) is False
    assert theme.get(Theme.SECTION_TABS, Theme.TABS_SHOW_CLOSE_BUTTON) is False
    assert theme.get(Theme.SECTION_TAGS, Theme.TAGS_NORMAL_FONT_COLOR) == "#070809"
    assert theme.get(Theme.SECTION_TAGS, Theme.TAGS_MARKED_BACK_COLOR) == "#0A0B0C"


def test_load_from_config_invalid_color(config: Config):
    theme_config = ThemeConfig(config)
    theme_config.mainPanesBackgroundColor.value = "invalid"
    theme_config.tabsBackColorNormal.value = "invalid"

    theme = Theme()
    theme.loadFromConfig(theme_config)

    assert theme.get(Theme.SECTION_GENERAL, Theme.BACKGROUND_COLOR) == "#FFFFFF"
    assert (
        theme.get(Theme.SECTION_TABS, Theme.TABS_BACKGROUND_NORMAL_COLOR) == "#D4D4CE"
    )


def test_load_from_config_toolbar_icon_size_first_load(config: Config):
    theme_config = ThemeConfig(config)
    theme_config.buttonsIconSize.value = 24

    theme = Theme()
    theme.loadFromConfig(theme_config)

    assert theme.get(Theme.SECTION_GENERAL, Theme.TOOLBAR_ICON_SIZE) == 24


def test_load_from_config_toolbar_icon_size_not_first_load(config: Config):
    theme_config = ThemeConfig(config)
    theme_config.buttonsIconSize.value = 24

    theme = Theme()
    theme.set(Theme.SECTION_GENERAL, Theme.TOOLBAR_ICON_SIZE, 20)
    theme.loadFromConfig(theme_config, first_load=False)

    assert theme.get(Theme.SECTION_GENERAL, Theme.TOOLBAR_ICON_SIZE) == 20
