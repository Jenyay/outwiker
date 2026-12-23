import logging
from collections.abc import Callable
from typing import Any

import wx

from outwiker.core.event import Event
from outwiker.gui.colors import sanitize_color
from outwiker.gui.guiconfig import ThemeConfig

logger = logging.getLogger("outwiker.gui.theme")


class Theme:
    # Sections
    SECTION_GENERAL = "General"
    SECTION_TREE = "Tree"
    SECTION_RENDER = "Render"
    SECTION_EDITOR = "Editor"
    SECTION_HTML_EDITOR = "HtmlEditor"
    SECTION_WIKI_EDITOR = "WikiEditor"
    SECTION_NOTIFICATION = "Notification"
    SECTION_TABS = "Tabs"
    SECTION_TAGS = "Tags"

    # General section
    BACKGROUND_COLOR = "BackgroundColor"
    TEXT_COLOR = "FontColor"
    HYPERLINK_COLOR = "HyperlinkColor"
    SELECTION_COLOR = "SelectionColor"
    SELECTION_TEXT_COLOR = "SelectionTextColor"
    SHADOW_COLOR = "ShadowColor"
    CONTROL_BORDER_COLOR = "ControlBorderColor"
    CONTROL_BORDER_SELECTED_COLOR = "ControlBorderSelectedColor"
    STATIC_LINE_COLOR = "StaticLineColor"
    ROUND_RADIUS = "RoundRadius"
    TOOLBAR_ICON_SIZE = "ButtonIconSize"
    BITMAP_BUTTON_PADDING = "BitmapButtonPadding"

    # Tree section
    HIGHLIGHTING_COLOR = "HighlightingColor"
    HIGHLIGHTING_TEXT_COLOR = "HighlightingTextColor"
    TREE_FONT_SIZE = "FontSize"
    TREE_SHOW_NOTE_ICONS = "ShowIcons"
    TREE_EXTRA_ICON_BOOKMARK = "ExtraIconBookmark"
    TREE_EXTRA_ICON_READ_ONLY = "ExtraIconReadOnly"
    TREE_ICON_SIZE = "IconSize"

    # Notification
    NOTIFICATION_BACKGROUND_COLOR = "BackgroundColor"
    NOTIFICATION_TEXT_COLOR = "TextColor"
    NOTIFICATION_ERROR_CAPTION_BACKGROUND_COLOR = "ErrorCaptionBackgroundColor"
    NOTIFICATION_ERROR_CAPTION_TEXT_COLOR = "ErrorCaptionTextColor"
    NOTIFICATION_INFO_CAPTION_BACKGROUND_COLOR = "InfoCaptionBackgroundColor"
    NOTIFICATION_INFO_CAPTION_TEXT_COLOR = "InfoCaptionTextColor"

    # Tabs
    TABS_BACKGROUND_NORMAL_COLOR = "BackgroundNormalColor"
    TABS_BACKGROUND_HOVER_COLOR = "BackgroundHoverColor"
    TABS_BACKGROUND_DOWNED_COLOR = "BackgroundDownedColor"
    TABS_BACKGROUND_DRAGGED_COLOR = "BackgroundDraggedColor"
    TABS_BACKGROUND_SELECTED_COLOR = "BackgroundSelectedColor"
    TABS_FONT_NORMAL_COLOR = "FontNormalColor"
    TABS_FONT_HOVER_COLOR = "FontHoverColor"
    TABS_FONT_DOWNED_COLOR = "FontDownedColor"
    TABS_FONT_DRAGGED_COLOR = "FontDraggedColor"
    TABS_FONT_SELECTED_COLOR = "FontSelectedColor"
    TABS_FONT_SIZE = "FontSize"
    TABS_BORDER_COLOR = "BorderColor"
    TABS_ICON_SIZE = "IconSize"
    TABS_CLOSE_BUTTON_SIZE = "CloseButtonSize"
    TABS_ADD_BUTTON_SIZE = "AddButtonSize"
    TABS_MIN_WIDTH = "MinWidth"
    TABS_MAX_WIDTH = "MaxWidth"
    TABS_MARGIN_HORIZONTAL = "MarginHorizontal"
    TABS_MARGIN_VERTICAL = "MarginVertical"
    TABS_SHOW_ICONS = "ShowIcons"
    TABS_SHOW_CLOSE_BUTTON = "ShowCloseButton"

    # Tags section
    TAGS_NORMAL_FONT_COLOR = "NormalFontColor"
    TAGS_NORMAL_HOVER_BACK_COLOR = "NormalHoverBackColor"
    TAGS_NORMAL_HOVER_BORDER_COLOR = "NormalHoverBorderColor"
    TAGS_NORMAL_HOVER_FONT_COLOR = "NormalHoverFontColor"
    TAGS_ADD_BUTTON_COLOR = "AddButtonColor"
    TAGS_HOVER_ADD_BUTTON_COLOR = "HoverAddButtonColor"
    TAGS_MARKED_BACK_COLOR = "MarkedBackColor"
    TAGS_MARKED_BORDER_COLOR = "MarkedBorderColor"
    TAGS_MARKED_FONT_COLOR = "MarkedFontColor"
    TAGS_MARKED_HOVER_BACK_COLOR = "MarkedHoverBackColor"
    TAGS_MARKED_HOVER_BORDER_COLOR = "MarkedHoverBorderColor"
    TAGS_MARKED_HOVER_FONT_COLOR = "MarkedHoverFontColor"
    TAGS_REMOVE_BUTTON_COLOR = "RemoveButtonColor"
    TAGS_HOVER_REMOVE_BUTTON_COLOR = "HoverRemoveButtonColor"

    def __init__(self):
        self._data: dict[str, tuple[Any, Any]] = {}
        self._default_params: list[tuple[str, str, Any]] = [
            # Notification
            (self.SECTION_NOTIFICATION, self.NOTIFICATION_BACKGROUND_COLOR, "#FFFFFF"),
            (self.SECTION_NOTIFICATION, self.NOTIFICATION_TEXT_COLOR, "#000000"),
            (
                self.SECTION_NOTIFICATION,
                self.NOTIFICATION_ERROR_CAPTION_BACKGROUND_COLOR,
                "#C80003",
            ),
            (
                self.SECTION_NOTIFICATION,
                self.NOTIFICATION_ERROR_CAPTION_TEXT_COLOR,
                "#E3E3E3",
            ),
            (
                self.SECTION_NOTIFICATION,
                self.NOTIFICATION_INFO_CAPTION_BACKGROUND_COLOR,
                "#1989FF",
            ),
            (
                self.SECTION_NOTIFICATION,
                self.NOTIFICATION_INFO_CAPTION_TEXT_COLOR,
                "#E3E3E3",
            ),
            # General
            (self.SECTION_GENERAL, self.BACKGROUND_COLOR, "#FFFFFF"),
            (self.SECTION_GENERAL, self.TEXT_COLOR, "#000000"),
            (self.SECTION_GENERAL, self.HYPERLINK_COLOR, "#0000FF"),
            (self.SECTION_GENERAL, self.SELECTION_COLOR, "#0000FF"),
            (self.SECTION_GENERAL, self.SELECTION_TEXT_COLOR, "#FFFFFF"),
            (self.SECTION_GENERAL, self.SHADOW_COLOR, "#AAAAAA"),
            (self.SECTION_GENERAL, self.CONTROL_BORDER_COLOR, "#000000"),
            (self.SECTION_GENERAL, self.CONTROL_BORDER_SELECTED_COLOR, "#0000FF"),
            (self.SECTION_GENERAL, self.STATIC_LINE_COLOR, "#AAAAAA"),
            (self.SECTION_GENERAL, self.ROUND_RADIUS, 0),
            (self.SECTION_GENERAL, self.TOOLBAR_ICON_SIZE, 16),
            (self.SECTION_GENERAL, self.BITMAP_BUTTON_PADDING, 4),
            # Tabs
            (self.SECTION_TABS, self.TABS_BACKGROUND_NORMAL_COLOR, "#D4D4CE"),
            (self.SECTION_TABS, self.TABS_BACKGROUND_HOVER_COLOR, "#DDDDDD"),
            (self.SECTION_TABS, self.TABS_BACKGROUND_DOWNED_COLOR, "#AAAAAA"),
            (self.SECTION_TABS, self.TABS_BACKGROUND_DRAGGED_COLOR, "#AAAAAA"),
            (self.SECTION_TABS, self.TABS_BACKGROUND_SELECTED_COLOR, "#F3F3F0"),
            (self.SECTION_TABS, self.TABS_FONT_NORMAL_COLOR, "#000000"),
            (self.SECTION_TABS, self.TABS_FONT_HOVER_COLOR, "#000000"),
            (self.SECTION_TABS, self.TABS_FONT_DOWNED_COLOR, "#000000"),
            (self.SECTION_TABS, self.TABS_FONT_DRAGGED_COLOR, "#000000"),
            (self.SECTION_TABS, self.TABS_FONT_SELECTED_COLOR, "#000000"),
            (self.SECTION_TABS, self.TABS_FONT_SIZE, 0),
            (self.SECTION_TABS, self.TABS_BORDER_COLOR, "#B3B3B3"),
            (self.SECTION_TABS, self.TABS_ICON_SIZE, 16),
            (self.SECTION_TABS, self.TABS_CLOSE_BUTTON_SIZE, 16),
            (self.SECTION_TABS, self.TABS_ADD_BUTTON_SIZE, 20),
            (self.SECTION_TABS, self.TABS_MIN_WIDTH, 150),
            (self.SECTION_TABS, self.TABS_MAX_WIDTH, 450),
            (self.SECTION_TABS, self.TABS_MARGIN_HORIZONTAL, 8),
            (self.SECTION_TABS, self.TABS_MARGIN_VERTICAL, 5),
            (self.SECTION_TABS, self.TABS_SHOW_ICONS, True),
            (self.SECTION_TABS, self.TABS_SHOW_CLOSE_BUTTON, True),
            # Tree
            (self.SECTION_TREE, self.SELECTION_COLOR, "#0000FF"),
            (self.SECTION_TREE, self.SELECTION_TEXT_COLOR, "#FFFFFF"),
            (self.SECTION_TREE, self.HIGHLIGHTING_COLOR, "#E1EFFA"),
            (self.SECTION_TREE, self.HIGHLIGHTING_TEXT_COLOR, "#000000"),
            (self.SECTION_TREE, self.TREE_FONT_SIZE, 0),
            (self.SECTION_TREE, self.TREE_SHOW_NOTE_ICONS, True),
            (self.SECTION_TREE, self.TREE_EXTRA_ICON_BOOKMARK, True),
            (self.SECTION_TREE, self.TREE_EXTRA_ICON_READ_ONLY, True),
            (self.SECTION_TREE, self.TREE_ICON_SIZE, 16),
            # Tags
            (self.SECTION_TAGS, self.TAGS_NORMAL_FONT_COLOR, "#34609D"),
            (self.SECTION_TAGS, self.TAGS_NORMAL_HOVER_BACK_COLOR, "#D6E7FD"),
            (self.SECTION_TAGS, self.TAGS_NORMAL_HOVER_BORDER_COLOR, "#78D8FC"),
            (self.SECTION_TAGS, self.TAGS_NORMAL_HOVER_FONT_COLOR, "#34609D"),
            (self.SECTION_TAGS, self.TAGS_ADD_BUTTON_COLOR, "#577EBF"),
            (self.SECTION_TAGS, self.TAGS_HOVER_ADD_BUTTON_COLOR, "#20518C"),
            (self.SECTION_TAGS, self.TAGS_MARKED_BACK_COLOR, "#FCDE78"),
            (self.SECTION_TAGS, self.TAGS_MARKED_BORDER_COLOR, "#EDB14A"),
            (self.SECTION_TAGS, self.TAGS_MARKED_FONT_COLOR, "#714B0A"),
            (self.SECTION_TAGS, self.TAGS_MARKED_HOVER_BACK_COLOR, "#FFC500"),
            (self.SECTION_TAGS, self.TAGS_MARKED_HOVER_BORDER_COLOR, "#B5931E"),
            (self.SECTION_TAGS, self.TAGS_MARKED_HOVER_FONT_COLOR, "#000000"),
            (self.SECTION_TAGS, self.TAGS_REMOVE_BUTTON_COLOR, "#B5931E"),
            (self.SECTION_TAGS, self.TAGS_HOVER_REMOVE_BUTTON_COLOR, "#8B6D00"),
        ]
        # Calls are deferred via lambdas so that Theme can be tested
        # without creating a wx.App instance.
        self._system_params: list[tuple[str, str, Callable[[], Any]]] = [
            # General
            (
                self.SECTION_GENERAL,
                self.BACKGROUND_COLOR,
                lambda: wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOW).GetAsString(
                    wx.C2S_HTML_SYNTAX
                ),
            ),
            (
                self.SECTION_GENERAL,
                self.TEXT_COLOR,
                lambda: wx.SystemSettings.GetColour(
                    wx.SYS_COLOUR_WINDOWTEXT
                ).GetAsString(wx.C2S_HTML_SYNTAX),
            ),
            (
                self.SECTION_GENERAL,
                self.SELECTION_COLOR,
                lambda: wx.SystemSettings.GetColour(
                    wx.SYS_COLOUR_HIGHLIGHT
                ).GetAsString(wx.C2S_HTML_SYNTAX),
            ),
            (
                self.SECTION_GENERAL,
                self.SELECTION_TEXT_COLOR,
                lambda: wx.SystemSettings.GetColour(
                    wx.SYS_COLOUR_HIGHLIGHTTEXT
                ).GetAsString(wx.C2S_HTML_SYNTAX),
            ),
            # Tree
            (
                self.SECTION_TREE,
                self.SELECTION_TEXT_COLOR,
                lambda: self.getDefaults(
                    self.SECTION_GENERAL, self.SELECTION_TEXT_COLOR
                ),
            ),
            (
                self.SECTION_TREE,
                self.SELECTION_COLOR,
                lambda: self.getDefaults(self.SECTION_GENERAL, self.SELECTION_COLOR),
            ),
        ]
        self._initDefaults()
        self._changed_sections: set[str] = set()

        # Event occurs after theme changing
        # Parameters:
        #    params - instance of the ThemeChangedParams class
        self.onThemeChanged = Event()

    def _initDefaults(self):
        for section, param, default_value in self._default_params:
            self.addParam(section, param, default_value)

    def loadSystemParams(self) -> None:
        for section, param, get_value in self._system_params:
            self.addParam(section, param, get_value())

    def loadFromConfig(
        self, theme_config: ThemeConfig, first_load: bool = True
    ) -> None:
        self._loadGeneralConfig(theme_config, first_load)
        self._loadNotificationConfig(theme_config)
        self._loadThemeConfig(theme_config)

    def _loadNotificationConfig(self, theme_config: ThemeConfig) -> None:
        self.set(
            Theme.SECTION_NOTIFICATION,
            Theme.NOTIFICATION_BACKGROUND_COLOR,
            sanitize_color(theme_config.mainPanesBackgroundColor),
        )

        self.set(
            Theme.SECTION_NOTIFICATION,
            Theme.NOTIFICATION_TEXT_COLOR,
            sanitize_color(theme_config.mainPanesTextColor),
        )

    def _loadGeneralConfig(self, theme_config: ThemeConfig, first_load: bool) -> None:
        self.set(
            Theme.SECTION_GENERAL,
            Theme.BACKGROUND_COLOR,
            sanitize_color(theme_config.mainPanesBackgroundColor),
        )

        self.set(
            Theme.SECTION_GENERAL,
            Theme.TEXT_COLOR,
            sanitize_color(theme_config.mainPanesTextColor),
        )

        if first_load:
            self.set(
                Theme.SECTION_GENERAL,
                Theme.TOOLBAR_ICON_SIZE,
                theme_config.buttonsIconSize.value,
            )

    def _loadThemeConfig(self, theme_config: ThemeConfig) -> None:
        self.set(
            Theme.SECTION_TREE, Theme.TREE_FONT_SIZE, theme_config.treeFontSize.value
        )

        self.set(
            Theme.SECTION_TREE,
            Theme.TREE_SHOW_NOTE_ICONS,
            theme_config.treeShowNoteIcons.value,
        )

        self.set(
            Theme.SECTION_TREE,
            Theme.TREE_EXTRA_ICON_BOOKMARK,
            theme_config.treeExtraIconBookmark.value,
        )

        self.set(
            Theme.SECTION_TREE,
            Theme.TREE_EXTRA_ICON_READ_ONLY,
            theme_config.treeExtraIconReadOnly.value,
        )

        self.set(
            Theme.SECTION_TREE,
            Theme.TREE_ICON_SIZE,
            theme_config.treeIconSize.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_NORMAL_COLOR,
            sanitize_color(theme_config.tabsBackColorNormal),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_HOVER_COLOR,
            sanitize_color(theme_config.tabsBackColorHover),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_DOWNED_COLOR,
            sanitize_color(theme_config.tabsBackColorDowned),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_DRAGGED_COLOR,
            sanitize_color(theme_config.tabsBackColorDragged),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_SELECTED_COLOR,
            sanitize_color(theme_config.tabsBackColorSelected),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_NORMAL_COLOR,
            sanitize_color(theme_config.tabsFontColorNormal),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_HOVER_COLOR,
            sanitize_color(theme_config.tabsFontColorHover),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_DOWNED_COLOR,
            sanitize_color(theme_config.tabsFontColorDowned),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_DRAGGED_COLOR,
            sanitize_color(theme_config.tabsFontColorDragged),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_SELECTED_COLOR,
            sanitize_color(theme_config.tabsFontColorSelected),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_SIZE,
            theme_config.tabsFontSize.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_BORDER_COLOR,
            sanitize_color(theme_config.tabsBorderColor),
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_ICON_SIZE,
            theme_config.tabsIconSize.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_MIN_WIDTH,
            theme_config.tabsMinTabWidth.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_MAX_WIDTH,
            theme_config.tabsMaxTabWidth.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_MARGIN_HORIZONTAL,
            theme_config.tabsMarginHorizontal.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_MARGIN_VERTICAL,
            theme_config.tabsMarginVertical.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_SHOW_ICONS,
            theme_config.tabsShowIcon.value,
        )

        self.set(
            Theme.SECTION_TABS,
            Theme.TABS_SHOW_CLOSE_BUTTON,
            theme_config.tabsShowCloseButton.value,
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_FONT_COLOR,
            sanitize_color(theme_config.tagsNormalFontColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_BACK_COLOR,
            sanitize_color(theme_config.tagsNormalHoverBackColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_BORDER_COLOR,
            sanitize_color(theme_config.tagsNormalHoverBorderColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_FONT_COLOR,
            sanitize_color(theme_config.tagsNormalHoverFontColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_ADD_BUTTON_COLOR,
            sanitize_color(theme_config.tagsAddButtonColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_HOVER_ADD_BUTTON_COLOR,
            sanitize_color(theme_config.tagsHoverAddButtonColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_BACK_COLOR,
            sanitize_color(theme_config.tagsMarkedBackColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_BORDER_COLOR,
            sanitize_color(theme_config.tagsMarkedBorderColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_FONT_COLOR,
            sanitize_color(theme_config.tagsMarkedFontColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_BACK_COLOR,
            sanitize_color(theme_config.tagsMarkedHoverBackColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_BORDER_COLOR,
            sanitize_color(theme_config.tagsMarkedHoverBorderColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_FONT_COLOR,
            sanitize_color(theme_config.tagsMarkedHoverFontColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_REMOVE_BUTTON_COLOR,
            sanitize_color(theme_config.tagsRemoveButtonColor),
        )

        self.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_HOVER_REMOVE_BUTTON_COLOR,
            sanitize_color(theme_config.tagsHoverRemoveButtonColor),
        )

    @property
    def colorBackground(self) -> str:
        return self.get(self.SECTION_GENERAL, self.BACKGROUND_COLOR)

    @property
    def colorBackgroundSelected(self) -> str:
        return self.get(self.SECTION_GENERAL, self.SELECTION_COLOR)

    @property
    def colorText(self) -> str:
        return self.get(self.SECTION_GENERAL, self.TEXT_COLOR)

    @property
    def colorTextSelected(self) -> str:
        return self.get(self.SECTION_GENERAL, self.SELECTION_TEXT_COLOR)

    @property
    def changed(self) -> bool:
        return len(self._changed_sections) != 0

    @property
    def changed_sections(self) -> set[str]:
        return self._changed_sections

    def addParam(self, section: str, param: str, defaultValue: Any) -> None:
        fullName = self._getFullName(section, param)
        self._data[fullName] = (defaultValue, defaultValue)

    def _getFullName(self, section: str, param: str) -> str:
        return f"{section}/{param}"

    def get(self, section: str, param: str) -> Any:
        fullName = self._getFullName(section, param)
        data = self._data[fullName]
        val = data[0]
        default_value = data[1]
        return self._selectVal(val, default_value)

    def _selectVal(self, value, defaultValue):
        return (
            defaultValue if value is None or value == "" or value == "None" else value
        )

    def getDefaults(self, section: str, param: str) -> Any:
        fullName = self._getFullName(section, param)
        return self._data[fullName][1]

    def set(self, section: str, param: str, val: Any) -> None:
        fullName = self._getFullName(section, param)
        default_value = self._data[fullName][1]
        old_val = self.get(section, param)
        if old_val != self._selectVal(val, default_value):
            self._data[fullName] = (val, default_value)
            self._changed_sections.add(section)

    def clear(self):
        self._changed_sections.clear()
        self.onThemeChanged.clear()

    def sendEvent(self):
        if self.changed:
            logger.debug("Theme changed")
            self.onThemeChanged(ThemeChangedParams(self, self._changed_sections.copy()))
            self._changed_sections.clear()


class ThemeChangedParams:
    """
    Parameters for onThemeChanged event
    """

    def __init__(self, theme: Theme, changed_sections: set[str]) -> None:
        self.theme = theme
        self.changed_sections = changed_sections
