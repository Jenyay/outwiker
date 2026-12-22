import wx

from outwiker.core.application import Application
from outwiker.core.event import EVENT_PRIORITY_MAX_CORE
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

        theme_config = ThemeConfig(self._application.config)
        self._theme.loadFromConfig(theme_config, first_load=self._first_load)
        self._first_load = False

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
