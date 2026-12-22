import wx

from outwiker.core.application import Application
from outwiker.core.event import EVENT_PRIORITY_MAX_CORE
from outwiker.gui.colors import sanitize_color
from outwiker.gui.guiconfig import ThemeConfig
from outwiker.gui.theme import Theme


class ThemeController:
    def __init__(self, application: Application) -> None:
        self._application = application
        self._theme: Theme | None = None
        self._first_load = True
        self._application.onPreferencesDialogClose.bind(
            self._onPreferences, EVENT_PRIORITY_MAX_CORE
        )

    def setTheme(self, theme: Theme):
        self.clear()
        self._theme = theme

    def loadFromConfig(self):
        if self._theme is None:
            return

        themeConfig = ThemeConfig(self._application.config)
        self._loadGeneralConfig(themeConfig)
        self._loadNotificationConfig(themeConfig)
        self._loadThemeConfig(themeConfig)

        self._first_load = False

    def _loadNotificationConfig(self, themeConfig: ThemeConfig):
        assert self._theme is not None

        self._theme.set(
            Theme.SECTION_NOTIFICATION,
            Theme.NOTIFICATION_BACKGROUND_COLOR,
            sanitize_color(themeConfig.mainPanesBackgroundColor),
        )

        self._theme.set(
            Theme.SECTION_NOTIFICATION,
            Theme.NOTIFICATION_TEXT_COLOR,
            sanitize_color(themeConfig.mainPanesTextColor),
        )

    def _loadGeneralConfig(self, themeConfig: ThemeConfig):
        assert self._theme is not None

        self._theme.set(
            Theme.SECTION_GENERAL,
            Theme.BACKGROUND_COLOR,
            sanitize_color(themeConfig.mainPanesBackgroundColor),
        )

        self._theme.set(
            Theme.SECTION_GENERAL,
            Theme.TEXT_COLOR,
            sanitize_color(themeConfig.mainPanesTextColor),
        )

        if self._first_load:
            self._theme.set(
                Theme.SECTION_GENERAL,
                Theme.TOOLBAR_ICON_SIZE,
                themeConfig.buttonsIconSize.value,
            )

    def _loadThemeConfig(self, themeConfig: ThemeConfig):
        assert self._theme is not None

        self._theme.set(
            Theme.SECTION_TREE, Theme.TREE_FONT_SIZE, themeConfig.treeFontSize.value
        )

        self._theme.set(
            Theme.SECTION_TREE,
            Theme.TREE_SHOW_NOTE_ICONS,
            themeConfig.treeShowNoteIcons.value,
        )

        self._theme.set(
            Theme.SECTION_TREE,
            Theme.TREE_EXTRA_ICON_BOOKMARK,
            themeConfig.treeExtraIconBookmark.value,
        )

        self._theme.set(
            Theme.SECTION_TREE,
            Theme.TREE_EXTRA_ICON_READ_ONLY,
            themeConfig.treeExtraIconReadOnly.value,
        )

        self._theme.set(
            Theme.SECTION_TREE,
            Theme.TREE_ICON_SIZE,
            themeConfig.treeIconSize.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_NORMAL_COLOR,
            sanitize_color(themeConfig.tabsBackColorNormal),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_HOVER_COLOR,
            sanitize_color(themeConfig.tabsBackColorHover),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_DOWNED_COLOR,
            sanitize_color(themeConfig.tabsBackColorDowned),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_DRAGGED_COLOR,
            sanitize_color(themeConfig.tabsBackColorDragged),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BACKGROUND_SELECTED_COLOR,
            sanitize_color(themeConfig.tabsBackColorSelected),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_NORMAL_COLOR,
            sanitize_color(themeConfig.tabsFontColorNormal),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_HOVER_COLOR,
            sanitize_color(themeConfig.tabsFontColorHover),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_DOWNED_COLOR,
            sanitize_color(themeConfig.tabsFontColorDowned),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_DRAGGED_COLOR,
            sanitize_color(themeConfig.tabsFontColorDragged),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_SELECTED_COLOR,
            sanitize_color(themeConfig.tabsFontColorSelected),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_FONT_SIZE,
            themeConfig.tabsFontSize.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_BORDER_COLOR,
            sanitize_color(themeConfig.tabsBorderColor),
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_ICON_SIZE,
            themeConfig.tabsIconSize.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_MIN_WIDTH,
            themeConfig.tabsMinTabWidth.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_MAX_WIDTH,
            themeConfig.tabsMaxTabWidth.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_MARGIN_HORIZONTAL,
            themeConfig.tabsMarginHorizontal.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_MARGIN_VERTICAL,
            themeConfig.tabsMarginVertical.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_SHOW_ICONS,
            themeConfig.tabsShowIcon.value,
        )

        self._theme.set(
            Theme.SECTION_TABS,
            Theme.TABS_SHOW_CLOSE_BUTTON,
            themeConfig.tabsShowCloseButton.value,
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_FONT_COLOR,
            sanitize_color(themeConfig.tagsNormalFontColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_BACK_COLOR,
            sanitize_color(themeConfig.tagsNormalHoverBackColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_BORDER_COLOR,
            sanitize_color(themeConfig.tagsNormalHoverBorderColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_NORMAL_HOVER_FONT_COLOR,
            sanitize_color(themeConfig.tagsNormalHoverFontColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_ADD_BUTTON_COLOR,
            sanitize_color(themeConfig.tagsAddButtonColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_HOVER_ADD_BUTTON_COLOR,
            sanitize_color(themeConfig.tagsHoverAddButtonColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_BACK_COLOR,
            sanitize_color(themeConfig.tagsMarkedBackColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_BORDER_COLOR,
            sanitize_color(themeConfig.tagsMarkedBorderColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_FONT_COLOR,
            sanitize_color(themeConfig.tagsMarkedFontColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_BACK_COLOR,
            sanitize_color(themeConfig.tagsMarkedHoverBackColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_BORDER_COLOR,
            sanitize_color(themeConfig.tagsMarkedHoverBorderColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_MARKED_HOVER_FONT_COLOR,
            sanitize_color(themeConfig.tagsMarkedHoverFontColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_REMOVE_BUTTON_COLOR,
            sanitize_color(themeConfig.tagsRemoveButtonColor),
        )

        self._theme.set(
            Theme.SECTION_TAGS,
            Theme.TAGS_HOVER_REMOVE_BUTTON_COLOR,
            sanitize_color(themeConfig.tagsHoverRemoveButtonColor),
        )

    def loadSystemParams(self):
        if self._theme is None:
            return

        # General
        self._theme.addParam(
            Theme.SECTION_GENERAL,
            Theme.BACKGROUND_COLOR,
            wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOW).GetAsString(
                wx.C2S_HTML_SYNTAX
            ),
        )

        self._theme.addParam(
            Theme.SECTION_GENERAL,
            Theme.TEXT_COLOR,
            wx.SystemSettings.GetColour(wx.SYS_COLOUR_WINDOWTEXT).GetAsString(
                wx.C2S_HTML_SYNTAX
            ),
        )

        self._theme.addParam(
            Theme.SECTION_GENERAL,
            Theme.SELECTION_COLOR,
            wx.SystemSettings.GetColour(wx.SYS_COLOUR_HIGHLIGHT).GetAsString(
                wx.C2S_HTML_SYNTAX
            ),
        )

        self._theme.addParam(
            Theme.SECTION_GENERAL,
            Theme.SELECTION_TEXT_COLOR,
            wx.SystemSettings.GetColour(wx.SYS_COLOUR_HIGHLIGHTTEXT).GetAsString(
                wx.C2S_HTML_SYNTAX
            ),
        )

        # Tree
        self._theme.addParam(
            Theme.SECTION_TREE,
            Theme.SELECTION_TEXT_COLOR,
            self._theme.getDefaults(Theme.SECTION_GENERAL, Theme.SELECTION_TEXT_COLOR),
        )

        self._theme.addParam(
            Theme.SECTION_TREE,
            Theme.SELECTION_COLOR,
            self._theme.getDefaults(Theme.SECTION_GENERAL, Theme.SELECTION_COLOR),
        )

    def loadParams(self):
        if self._theme is not None:
            self.loadSystemParams()
            self.loadFromConfig()
            self._theme.sendEvent()

    def clear(self):
        if self._theme is not None:
            self._theme.clear()
            self._theme = None

    def _onPreferences(self, dialog):
        if self._theme is not None:
            self.loadFromConfig()
            self._theme.sendEvent()
