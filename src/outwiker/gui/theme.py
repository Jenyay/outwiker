import logging
from collections.abc import Callable
from typing import Any, ClassVar

import wx

from outwiker.core.event import Event
from outwiker.gui.colors import sanitize_color
from outwiker.gui.guiconfig import ThemeConfig

logger = logging.getLogger("outwiker.gui.theme")


class Theme:
    # Sections
    SECTION_GENERAL = "General"
    SECTION_TREE = "Tree"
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

    # loadFromConfig mappings: colors that require sanitize_color.
    # Each entry: (section, param, ThemeConfig attribute name).
    _COLOR_PARAMS: ClassVar[list[tuple[str, str, str]]] = [
        # General
        (SECTION_GENERAL, BACKGROUND_COLOR, "mainPanesBackgroundColor"),
        (SECTION_GENERAL, TEXT_COLOR, "mainPanesTextColor"),
        # Notification
        (
            SECTION_NOTIFICATION,
            NOTIFICATION_BACKGROUND_COLOR,
            "mainPanesBackgroundColor",
        ),
        (SECTION_NOTIFICATION, NOTIFICATION_TEXT_COLOR, "mainPanesTextColor"),
        # Tabs - background colors
        (SECTION_TABS, TABS_BACKGROUND_NORMAL_COLOR, "tabsBackColorNormal"),
        (SECTION_TABS, TABS_BACKGROUND_HOVER_COLOR, "tabsBackColorHover"),
        (SECTION_TABS, TABS_BACKGROUND_DOWNED_COLOR, "tabsBackColorDowned"),
        (SECTION_TABS, TABS_BACKGROUND_DRAGGED_COLOR, "tabsBackColorDragged"),
        (SECTION_TABS, TABS_BACKGROUND_SELECTED_COLOR, "tabsBackColorSelected"),
        # Tabs - font colors
        (SECTION_TABS, TABS_FONT_NORMAL_COLOR, "tabsFontColorNormal"),
        (SECTION_TABS, TABS_FONT_HOVER_COLOR, "tabsFontColorHover"),
        (SECTION_TABS, TABS_FONT_DOWNED_COLOR, "tabsFontColorDowned"),
        (SECTION_TABS, TABS_FONT_DRAGGED_COLOR, "tabsFontColorDragged"),
        (SECTION_TABS, TABS_FONT_SELECTED_COLOR, "tabsFontColorSelected"),
        # Tabs - border color
        (SECTION_TABS, TABS_BORDER_COLOR, "tabsBorderColor"),
        # Tags
        (SECTION_TAGS, TAGS_NORMAL_FONT_COLOR, "tagsNormalFontColor"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_BACK_COLOR, "tagsNormalHoverBackColor"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_BORDER_COLOR, "tagsNormalHoverBorderColor"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_FONT_COLOR, "tagsNormalHoverFontColor"),
        (SECTION_TAGS, TAGS_ADD_BUTTON_COLOR, "tagsAddButtonColor"),
        (SECTION_TAGS, TAGS_HOVER_ADD_BUTTON_COLOR, "tagsHoverAddButtonColor"),
        (SECTION_TAGS, TAGS_MARKED_BACK_COLOR, "tagsMarkedBackColor"),
        (SECTION_TAGS, TAGS_MARKED_BORDER_COLOR, "tagsMarkedBorderColor"),
        (SECTION_TAGS, TAGS_MARKED_FONT_COLOR, "tagsMarkedFontColor"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_BACK_COLOR, "tagsMarkedHoverBackColor"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_BORDER_COLOR, "tagsMarkedHoverBorderColor"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_FONT_COLOR, "tagsMarkedHoverFontColor"),
        (SECTION_TAGS, TAGS_REMOVE_BUTTON_COLOR, "tagsRemoveButtonColor"),
        (SECTION_TAGS, TAGS_HOVER_REMOVE_BUTTON_COLOR, "tagsHoverRemoveButtonColor"),
    ]

    # loadFromConfig mappings: other parameters (no sanitize_color).
    # Each entry: (section, param, ThemeConfig attribute name).
    _OTHER_PARAMS: ClassVar[list[tuple[str, str, str]]] = [
        # Tree
        (SECTION_TREE, TREE_FONT_SIZE, "treeFontSize"),
        (SECTION_TREE, TREE_SHOW_NOTE_ICONS, "treeShowNoteIcons"),
        (SECTION_TREE, TREE_EXTRA_ICON_BOOKMARK, "treeExtraIconBookmark"),
        (SECTION_TREE, TREE_EXTRA_ICON_READ_ONLY, "treeExtraIconReadOnly"),
        (SECTION_TREE, TREE_ICON_SIZE, "treeIconSize"),
        # Tabs
        (SECTION_TABS, TABS_FONT_SIZE, "tabsFontSize"),
        (SECTION_TABS, TABS_ICON_SIZE, "tabsIconSize"),
        (SECTION_TABS, TABS_MIN_WIDTH, "tabsMinTabWidth"),
        (SECTION_TABS, TABS_MAX_WIDTH, "tabsMaxTabWidth"),
        (SECTION_TABS, TABS_MARGIN_HORIZONTAL, "tabsMarginHorizontal"),
        (SECTION_TABS, TABS_MARGIN_VERTICAL, "tabsMarginVertical"),
        (SECTION_TABS, TABS_SHOW_ICONS, "tabsShowIcon"),
        (SECTION_TABS, TABS_SHOW_CLOSE_BUTTON, "tabsShowCloseButton"),
    ]

    # Default parameter values. Each entry: (section, param, default value).
    _DEFAULT_PARAMS: ClassVar[list[tuple[str, str, Any]]] = [
        # Notification
        (SECTION_NOTIFICATION, NOTIFICATION_BACKGROUND_COLOR, "#FFFFFF"),
        (SECTION_NOTIFICATION, NOTIFICATION_TEXT_COLOR, "#000000"),
        (
            SECTION_NOTIFICATION,
            NOTIFICATION_ERROR_CAPTION_BACKGROUND_COLOR,
            "#C80003",
        ),
        (
            SECTION_NOTIFICATION,
            NOTIFICATION_ERROR_CAPTION_TEXT_COLOR,
            "#E3E3E3",
        ),
        (
            SECTION_NOTIFICATION,
            NOTIFICATION_INFO_CAPTION_BACKGROUND_COLOR,
            "#1989FF",
        ),
        (
            SECTION_NOTIFICATION,
            NOTIFICATION_INFO_CAPTION_TEXT_COLOR,
            "#E3E3E3",
        ),
        # General
        (SECTION_GENERAL, BACKGROUND_COLOR, "#FFFFFF"),
        (SECTION_GENERAL, TEXT_COLOR, "#000000"),
        (SECTION_GENERAL, HYPERLINK_COLOR, "#0000FF"),
        (SECTION_GENERAL, SELECTION_COLOR, "#0000FF"),
        (SECTION_GENERAL, SELECTION_TEXT_COLOR, "#FFFFFF"),
        (SECTION_GENERAL, SHADOW_COLOR, "#AAAAAA"),
        (SECTION_GENERAL, CONTROL_BORDER_COLOR, "#000000"),
        (SECTION_GENERAL, CONTROL_BORDER_SELECTED_COLOR, "#0000FF"),
        (SECTION_GENERAL, STATIC_LINE_COLOR, "#AAAAAA"),
        (SECTION_GENERAL, ROUND_RADIUS, 0),
        (SECTION_GENERAL, TOOLBAR_ICON_SIZE, 16),
        (SECTION_GENERAL, BITMAP_BUTTON_PADDING, 4),
        # Tabs
        (SECTION_TABS, TABS_BACKGROUND_NORMAL_COLOR, "#D4D4CE"),
        (SECTION_TABS, TABS_BACKGROUND_HOVER_COLOR, "#DDDDDD"),
        (SECTION_TABS, TABS_BACKGROUND_DOWNED_COLOR, "#AAAAAA"),
        (SECTION_TABS, TABS_BACKGROUND_DRAGGED_COLOR, "#AAAAAA"),
        (SECTION_TABS, TABS_BACKGROUND_SELECTED_COLOR, "#F3F3F0"),
        (SECTION_TABS, TABS_FONT_NORMAL_COLOR, "#000000"),
        (SECTION_TABS, TABS_FONT_HOVER_COLOR, "#000000"),
        (SECTION_TABS, TABS_FONT_DOWNED_COLOR, "#000000"),
        (SECTION_TABS, TABS_FONT_DRAGGED_COLOR, "#000000"),
        (SECTION_TABS, TABS_FONT_SELECTED_COLOR, "#000000"),
        (SECTION_TABS, TABS_FONT_SIZE, 0),
        (SECTION_TABS, TABS_BORDER_COLOR, "#B3B3B3"),
        (SECTION_TABS, TABS_ICON_SIZE, 16),
        (SECTION_TABS, TABS_CLOSE_BUTTON_SIZE, 16),
        (SECTION_TABS, TABS_ADD_BUTTON_SIZE, 20),
        (SECTION_TABS, TABS_MIN_WIDTH, 150),
        (SECTION_TABS, TABS_MAX_WIDTH, 450),
        (SECTION_TABS, TABS_MARGIN_HORIZONTAL, 8),
        (SECTION_TABS, TABS_MARGIN_VERTICAL, 5),
        (SECTION_TABS, TABS_SHOW_ICONS, True),
        (SECTION_TABS, TABS_SHOW_CLOSE_BUTTON, True),
        # Tree
        (SECTION_TREE, SELECTION_COLOR, "#0000FF"),
        (SECTION_TREE, SELECTION_TEXT_COLOR, "#FFFFFF"),
        (SECTION_TREE, HIGHLIGHTING_COLOR, "#E1EFFA"),
        (SECTION_TREE, TREE_FONT_SIZE, 0),
        (SECTION_TREE, TREE_SHOW_NOTE_ICONS, True),
        (SECTION_TREE, TREE_EXTRA_ICON_BOOKMARK, True),
        (SECTION_TREE, TREE_EXTRA_ICON_READ_ONLY, True),
        (SECTION_TREE, TREE_ICON_SIZE, 16),
        # Tags
        (SECTION_TAGS, TAGS_NORMAL_FONT_COLOR, "#34609D"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_BACK_COLOR, "#D6E7FD"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_BORDER_COLOR, "#78D8FC"),
        (SECTION_TAGS, TAGS_NORMAL_HOVER_FONT_COLOR, "#34609D"),
        (SECTION_TAGS, TAGS_ADD_BUTTON_COLOR, "#577EBF"),
        (SECTION_TAGS, TAGS_HOVER_ADD_BUTTON_COLOR, "#20518C"),
        (SECTION_TAGS, TAGS_MARKED_BACK_COLOR, "#FCDE78"),
        (SECTION_TAGS, TAGS_MARKED_BORDER_COLOR, "#EDB14A"),
        (SECTION_TAGS, TAGS_MARKED_FONT_COLOR, "#714B0A"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_BACK_COLOR, "#FFC500"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_BORDER_COLOR, "#B5931E"),
        (SECTION_TAGS, TAGS_MARKED_HOVER_FONT_COLOR, "#000000"),
        (SECTION_TAGS, TAGS_REMOVE_BUTTON_COLOR, "#B5931E"),
        (SECTION_TAGS, TAGS_HOVER_REMOVE_BUTTON_COLOR, "#8B6D00"),
    ]

    def __init__(self):
        self._data: dict[str, tuple[Any, Any]] = {}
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
        for section, param, default_value in self._DEFAULT_PARAMS:
            self.addParam(section, param, default_value)

    def loadSystemParams(self) -> None:
        for section, param, get_value in self._system_params:
            self.addParam(section, param, get_value())

    def loadFromConfig(
        self, theme_config: ThemeConfig, first_load: bool = True
    ) -> None:
        for section, param, attr in self._COLOR_PARAMS:
            self.set(section, param, sanitize_color(getattr(theme_config, attr)))

        for section, param, attr in self._OTHER_PARAMS:
            self.set(section, param, getattr(theme_config, attr).value)

        # Toolbar icon size is set only on the first load, so that reloading
        # the config does not overwrite a value changed at runtime
        if first_load:
            self.set(
                self.SECTION_GENERAL,
                self.TOOLBAR_ICON_SIZE,
                theme_config.buttonsIconSize.value,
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
