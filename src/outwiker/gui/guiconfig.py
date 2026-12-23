import warnings

import wx

from outwiker.core.config import (
    BooleanOption,
    IntegerOption,
    ListOption,
    StcStyleOption,
    StringOption,
)
from outwiker.gui.defines import TAGS_CLOUD_MODE_CONTINUOUS
from outwiker.gui.stcstyle import StcStyle


class GuiConfig:
    SECTION = "GUI"

    def __init__(self, config):
        self.config = config
        self._wnd_width_suffix = "width"
        self._wnd_height_suffix = "height"

    def saveWindowSize(self, prefix: str, width: int, height: int):
        width_option, height_option = self._get_options(prefix, 0, 0)
        if width > 0:
            width_option.value = width

        if height > 0:
            height_option.value = height

    def loadWindowSize(
        self, prefix: str, width_default: int, height_default: int
    ) -> tuple[int, int]:
        width_option, height_option = self._get_options(
            prefix, width_default, height_default
        )
        return (width_option.value, height_option.value)

    def _get_options(
        self, prefix: str, width_default: int, height_default: int
    ) -> tuple[IntegerOption, IntegerOption]:
        width_param_name = f"{prefix}_{self._wnd_width_suffix}"
        height_param_name = f"{prefix}_{self._wnd_height_suffix}"

        width_option = IntegerOption(
            self.config, self.SECTION, width_param_name, width_default
        )

        height_option = IntegerOption(
            self.config, self.SECTION, height_param_name, height_default
        )

        return (width_option, height_option)


class GeneralGuiConfig:
    """
    Класс для хранения основных настроек
    """

    GENERAL_SECTION = "General"
    RECENT_SECTION = "RecentWiki"

    AUTOSAVE_INTERVAL_DEFAULT = 3

    RECENT_WIKI_COUNT_DEFAULT = 5

    RECENT_ICONS_COUNT_DEFAULT = 30

    # Default tab for page(editor / preview / recent used)
    PAGE_TAB_RECENT = 0
    PAGE_TAB_CODE = 1
    PAGE_TAB_RESULT = 2

    TABLE_COLS_COUNT = "TableColsCount"

    # Toaster delay in milliseconds
    TOASTER_DELAY_DEFAULT = 7000

    def __init__(self, config):
        self.config = config

        # Спрашивать подтверждение выхода?
        self.askBeforeExit = BooleanOption(
            self.config,
            self.GENERAL_SECTION,
            "AskBeforeExit",
            False,
        )

        # Интервал, через которое происходит автосохранение страницы.
        # Если значение <= 0, значит автосохранение отключено
        self.autosaveInterval = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            "AutosaveInterval",
            self.AUTOSAVE_INTERVAL_DEFAULT,
        )

        # Количество последних открытых вики
        self.historyLength = IntegerOption(
            self.config,
            self.RECENT_SECTION,
            "maxcount",
            self.RECENT_WIKI_COUNT_DEFAULT,
        )

        # Recently icons history length
        self.iconsHistoryLength = IntegerOption(
            self.config,
            self.RECENT_SECTION,
            "recenticonscount",
            self.RECENT_ICONS_COUNT_DEFAULT,
        )

        # Открывать последнуюю открытую вики при старте?
        self.autoopen = BooleanOption(
            self.config,
            self.RECENT_SECTION,
            "AutoOpen",
            True,
        )

        # Формат для представления даты и времени модификиции страниц
        self.dateTimeFormat = StringOption(
            self.config,
            self.GENERAL_SECTION,
            "DateTimeFormat",
            "%c",
        )

        self.pageTitleTemplate = StringOption(
            self.config,
            self.GENERAL_SECTION,
            "PageTitleTemplate",
            "",
        )

        # Последний используемый формат для представления даты и времени
        # модификиции страниц
        self.recentDateTimeFormat = StringOption(
            self.config,
            self.GENERAL_SECTION,
            "RecentDateTimeFormat",
            self.dateTimeFormat.value,
        )

        # Default tab for page(editor / preview / recent used)
        self.pageTab = IntegerOption(
            self.config, self.GENERAL_SECTION, "PageTab", self.PAGE_TAB_RECENT
        )

        # Default columns count in table dialog
        self.tableColsCount = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            self.TABLE_COLS_COUNT,
            1,
        )

        self.recentTextColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            "RecentTextColors",
            [
                "#000000",
                "#FFFFFF",
                "#ff0000",
                "#00ff00",
                "#0000ff",
                "#8a2be2",
                "#7fff00",
                "#d2691e",
                "#6495ed",
                "#dc143c",
                "#00ffff",
                "#a9a9a9",
                "#ff8c00",
                "#ff1493",
                "#ffd700",
                "#adff2f",
                "#ffff00",
            ],
            separator=";",
        )

        self.recentBackgroundColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            "RecentBackgroundColors",
            [
                "#000000",
                "#FFFFFF",
                "#ff0000",
                "#00ff00",
                "#0000ff",
                "#8a2be2",
                "#7fff00",
                "#d2691e",
                "#6495ed",
                "#dc143c",
                "#00ffff",
                "#a9a9a9",
                "#ff8c00",
                "#ff1493",
                "#ffd700",
                "#adff2f",
                "#ffff00",
            ],
            separator=";",
        )

        self.recentGuiColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            "recent_gui_colors",
            [
                "#000000",
                "#FFFFFF",
                "#ff0000",
                "#00ff00",
                "#0000ff",
                "#8a2be2",
                "#7fff00",
                "#d2691e",
                "#6495ed",
                "#dc143c",
                "#00ffff",
                "#a9a9a9",
                "#ff8c00",
                "#ff1493",
                "#ffd700",
                "#adff2f",
                "#ffff00",
            ],
            separator=";",
        )

        self.debug = BooleanOption(self.config, self.GENERAL_SECTION, "debug", False)

        self.toasterDelay = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            "ToasterDelay",
            self.TOASTER_DELAY_DEFAULT,
        )

        self.bookmarksHeaders = StringOption(
            self.config,
            self.GENERAL_SECTION,
            "BookmarksHeaders",
            "",
        )


class PluginsConfig:
    """
    Класс для хранения настроек, связанных с плагинами
    """

    PLUGINS_SECTION = "Plugins"

    def __init__(self, config):
        self.config = config

        self.disabledPlugins = ListOption(
            self.config,
            PluginsConfig.PLUGINS_SECTION,
            "Disabled",
            [],
            separator=";",
        )


class TrayConfig:
    """
    Класс для хранения настроек, связанных с иконками в трее
    """

    def __init__(self, config):
        self.config = config

        # Minimize button action
        self.minimizeToTray = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "MinimizeToTray",
            0,
        )

        # Close button action
        self.closeButtonAction = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "CloseButtonAction",
            0,
        )

        # Execute minimized?
        self.startIconized = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "StartIconized",
            False,
        )

        # Всегда показывать иконку в трее?
        self.alwaysShowTrayIcon = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "AlwaysShowTrayIcon",
            False,
        )

        # Сворачивать окно программы при закрытии главного окна
        self.minimizeOnClose = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "MinimizeOnClose",
            False,
        )


class EditorConfig:
    """
    Класс для хранения настроек редактора
    """

    EDITOR_SECTION = "Editor"

    TAB_WIDTH_DEFAULT = 4

    # Поведение клавиш Home / End.
    HOME_END_OF_LINE = 0
    HOME_END_OF_PARAGRAPH = 1

    def __init__(self, config):
        self.config = config

        # Показывать номера строк в редакторе?
        self.lineNumbers = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "ShowLineNumbers",
            False,
        )

        # Размер табуляции
        self.tabWidth = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "TabWidth",
            EditorConfig.TAB_WIDTH_DEFAULT,
        )

        # Add spaces instead tabs
        self.tabUseSpaces = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "TabUseSpaces",
            False,
        )

        # Размер шрифта
        self.fontSize = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "size",
            10,
        )

        # Начертание шрифта
        self.fontName = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "FaceName",
            "",
        )

        self.fontIsBold = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "bold",
            False,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "italic",
            False,
        )

        # Поведение клавиш Home / End
        self.homeEndKeys = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "HomeEndKeys",
            EditorConfig.HOME_END_OF_LINE,
        )

        self.fontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "FontColor",
            "#000000",
        )

        self.lineNumberFontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "LineNumberFontColor",
            "#000000",
        )

        self.backColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "BackColor",
            "#FFFFFF",
        )

        self.selFontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "SelFontColor",
            "#000000",
        )

        self.selBackColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "SelBackColor",
            "#C0C0C0",
        )

        self.marginBackColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "MarginBackColor",
            "#C4C4C4",
        )

        self.marginWidth = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "MarginWidth",
            0,
        )

        self.spellCheckerDicts = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "dictionaries",
            "en_US, ru_RU, ru_YO, uk_UA",
        )

        self.spellEnabled = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "SpellChecking",
            True,
        )

        self.spellSkipDigits = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            "SpellSkipDigits",
            True,
        )


class HtmlRenderConfig:
    """
    Класс для хранения настроек HTML-рендера
    """

    # Название секции в конфиге для настроек HTML
    HTML_SECTION = "HTML"

    FONT_FACE_NAME_PARAM = "FontFaceName"
    FONT_NAME_DEFAULT = "Verdana"

    FONT_SIZE_PARAM = "FontSize"
    FONT_BOLD_PARAM = "FontBold"
    FONT_ITALIC_PARAM = "FontItalic"

    def __init__(self, config):
        self.config = config

        self.fontSize = IntegerOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_SIZE_PARAM,
            10,
        )

        self.fontName = StringOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_FACE_NAME_PARAM,
            HtmlRenderConfig.FONT_NAME_DEFAULT,
        )

        self.fontIsBold = BooleanOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_BOLD_PARAM,
            False,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_ITALIC_PARAM,
            False,
        )

        self.userStyle = StringOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            "UserStyle",
            "",
        )

        self.HTMLImprover = StringOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            "HtmlImprover",
            "brimprover",
        )


class TextPrintConfig:
    """
    Класс для хранения настроек печати текста
    """

    PRINT_SECTION = "Print"

    def __init__(self, config):
        self.config = config

        # Настройки шрифта
        self.fontName = StringOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "FontFaceName",
            "Arial",
        )

        self.fontSize = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "FontSize",
            10,
        )

        self.fontIsBold = BooleanOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "FontBold",
            False,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "FontItalic",
            False,
        )

        self.paperId = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "PaperId",
            wx.PAPER_A4,
        )

        self.marginTop = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "MarginTop",
            20,
        )

        self.marginBottom = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "MarginBottom",
            20,
        )

        self.marginLeft = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "MarginLeft",
            20,
        )

        self.marginRight = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            "MarginRight",
            20,
        )


class MainWindowConfig:
    """
    Класс для хранения настроек главного окна
    """

    MAIN_WINDOW_SECTION = "MainWindow"

    TITLE_FORMAT_DEFAULT = "{page} - {file} - OutWiker"

    def __init__(self, config):
        self.config = config

        self.titleFormat = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "Title",
            self.TITLE_FORMAT_DEFAULT,
        )

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "width",
            800,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "height",
            680,
        )

        self.xPos = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "xpos",
            0,
        )

        self.yPos = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "ypos",
            0,
        )

        self.fullscreen = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "fullscreen",
            False,
        )

        self.maximized = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "maximized",
            False,
        )

        self.datetimeStatusWidth = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "datetime_status_width",
            250,
        )

        self.statusbar_visible = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "statusbar_visible",
            True,
        )

        self._themeConfig = None

    @property
    def mainPanesBackgroundColor(self):
        """
        Deprecated property. Use ThemeConfig.mainPanesBackgroundColor instead.
        """
        warnings.warn(
            "MainWindowConfig.mainPanesBackgroundColor is deprecated. "
            "Use ThemeConfig.mainPanesBackgroundColor instead.",
            DeprecationWarning,
            stacklevel=2,
        )

        if self._themeConfig is None:
            self._themeConfig = ThemeConfig(self.config)

        return self._themeConfig.mainPanesBackgroundColor


class TreeConfig:
    """
    Класс для хранения настроек панели с деревом
    """

    SECTION = "NotesTree"

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            "Width",
            250,
        )

        self.height = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            "Height",
            250,
        )

        # Параметры панели с деревом
        self.pane = StringOption(
            self.config,
            TreeConfig.SECTION,
            "TreePane",
            "",
        )


class AttachConfig:
    """
    Класс для хранения настроек панели с вложенными файлами
    """

    ACTION_INSERT_LINK = 0
    ACTION_OPEN = 1

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "AttachesWidth",
            250,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "AttachesHeight",
            150,
        )

        self.pane = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "AttachesPane",
            "",
        )

        self.doubleClickAction = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "AttachDoubleClickAction",
            AttachConfig.ACTION_OPEN,
        )

        self.showHiddenDirs = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "ShowHiddenDirs",
            False,
        )


class BookmarksPaneConfig:
    """Options for the bookmarks management pane"""

    def __init__(self, config):
        self.config = config
        self.width = IntegerOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksPaneWidth",
            950,
        )
        self.height = IntegerOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksPaneHeight",
            500,
        )
        self.pane = StringOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksPane",
            "",
        )
        self.headers = StringOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksPaneHeaders",
            "",
        )


class TagsCloudConfig:
    """
    Класс для хранения настроек панели с облагом тегов
    """

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "TagsCloudWidth",
            250,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "TagsCloudHeight",
            170,
        )

        # Параметры панели с деревом
        self.pane = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "TagsCloudPane",
            "",
        )


class BookmarksDialogConfig:
    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksDialogWidth",
            800,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksDialogHeight",
            450,
        )

        self.x = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksDialogX",
            -1,
        )

        self.y = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "BookmarksDialogY",
            -1,
        )


class PageDialogConfig:
    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "PageDialogWidth",
            500,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "PageDialogHeight",
            350,
        )

        self.recentStyle = StringOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "RecentStyle",
            "",
        )

        self.recentCreatedPageType = StringOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "RecentCreatedPageType",
            "wiki",
        )

        self.newPageOrderCalculatorSibling = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "PageOrderCalculatorSibling",
            1,
        )

        self.newPageOrderCalculatorChild = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "PageOrderCalculatorChild",
            1,
        )

        self.PageTitleColors = ListOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            "PageTitleColors",
            [
                "#FF0000",
                "#800080",
                "#FFA500",
                "#FFD700",
                "#5733FF",
                "#A133FF",
                "#FF5733",
                "#40E0D0",
                "#003366",
                "#006400",
                "#8B0000",
                "#4B0082",
                "#654321",
            ],
            separator=";",
        )


class PrefDialogConfig:
    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "PrefDialogWidth",
            800,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "PrefDialogHeight",
            500,
        )

        self.treeWidth = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            "PrefDialogTreeWidth",
            300,
        )


class TagsConfig:
    """
    Options for tags and tag cloud
    """

    SECTION = "Tags"

    def __init__(self, config):
        self.config = config

        self.popupHeaders = StringOption(
            self.config,
            self.SECTION,
            "PopupHeaders",
            "",
        )

        self.popupWidth = IntegerOption(
            self.config,
            self.SECTION,
            "TagsPopupWidth",
            825,
        )

        self.popupHeight = IntegerOption(
            self.config,
            self.SECTION,
            "TagsPopupHeight",
            200,
        )

        self.minFontSize = IntegerOption(
            self.config,
            self.SECTION,
            "MinFontSize",
            8,
        )

        self.maxFontSize = IntegerOption(
            self.config,
            self.SECTION,
            "MaxFontSize",
            16,
        )

        self.tagsCloudMode = StringOption(
            self.config,
            self.SECTION,
            "TagsCloudMode",
            TAGS_CLOUD_MODE_CONTINUOUS,
        )

        self.enableTooltips = BooleanOption(
            self.config,
            self.SECTION,
            "EnableTooltips",
            True,
        )


class ThemeConfig:
    MAIN_WINDOW_SECTION = MainWindowConfig.MAIN_WINDOW_SECTION
    TREE_SECTION = TreeConfig.SECTION
    TABS_SECTION = "Tabs"
    TAGS_SECTION = TagsConfig.SECTION
    WIKI_EDITOR_SECTION = "WikiEditor"
    HTML_EDITOR_SECTION = "HtmlEditor"

    def __init__(self, config):
        self.config = config

        self.mainPanesBackgroundColor = StringOption(
            self.config,
            self.MAIN_WINDOW_SECTION,
            "main_panes_background_color",
            "",
        )

        self.mainPanesTextColor = StringOption(
            self.config,
            self.MAIN_WINDOW_SECTION,
            "main_panes_text_color",
            "",
        )

        self.buttonsIconSize = IntegerOption(
            self.config,
            self.MAIN_WINDOW_SECTION,
            "ButtonsIconSize",
            16,
        )

        self.treeFontSize = IntegerOption(
            self.config,
            self.TREE_SECTION,
            "FontSize",
            None,
        )

        self.treeShowNoteIcons = BooleanOption(
            self.config,
            self.TREE_SECTION,
            "ShowNoteIcons",
            True,
        )

        self.treeExtraIconBookmark = BooleanOption(
            self.config,
            self.TREE_SECTION,
            "ExtraIconBookmark",
            True,
        )

        self.treeExtraIconReadOnly = BooleanOption(
            self.config,
            self.TREE_SECTION,
            "ExtraIconReadOnly",
            True,
        )

        self.treeIconSize = IntegerOption(
            self.config,
            self.TREE_SECTION,
            "IconSize",
            16,
        )

        self.tabsMinTabWidth = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "MinTabWidth",
            150,
        )

        self.tabsMaxTabWidth = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "MaxTabWidth",
            450,
        )

        self.tabsMarginHorizontal = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "MarginHorizontal",
            8,
        )

        self.tabsMarginVertical = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "MarginVertical",
            5,
        )

        self.tabsIconSize = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "IconSize",
            16,
        )

        self.tabsBackColorNormal = StringOption(
            self.config,
            self.TABS_SECTION,
            "BackColorNormal",
            "",
        )

        self.tabsBackColorHover = StringOption(
            self.config,
            self.TABS_SECTION,
            "BackColorHover",
            "",
        )

        self.tabsBackColorDowned = StringOption(
            self.config,
            self.TABS_SECTION,
            "BackColorDowned",
            "",
        )

        self.tabsBackColorDragged = StringOption(
            self.config,
            self.TABS_SECTION,
            "BackColorDragged",
            "",
        )

        self.tabsBackColorSelected = StringOption(
            self.config,
            self.TABS_SECTION,
            "BackColorSelected",
            "",
        )

        self.tabsFontColorNormal = StringOption(
            self.config,
            self.TABS_SECTION,
            "FontColorNormal",
            "",
        )

        self.tabsFontColorHover = StringOption(
            self.config,
            self.TABS_SECTION,
            "FontColorHover",
            "",
        )

        self.tabsFontColorDowned = StringOption(
            self.config,
            self.TABS_SECTION,
            "FontColorDowned",
            "",
        )

        self.tabsFontColorDragged = StringOption(
            self.config,
            self.TABS_SECTION,
            "FontColorDragged",
            "",
        )

        self.tabsFontColorSelected = StringOption(
            self.config,
            self.TABS_SECTION,
            "FontColorSelected",
            "",
        )

        self.tabsFontSize = IntegerOption(
            self.config,
            self.TABS_SECTION,
            "FontSize",
            0,
        )

        self.tabsBorderColor = StringOption(
            self.config,
            self.TABS_SECTION,
            "BorderColor",
            "",
        )

        self.tabsShowIcon = BooleanOption(
            self.config, self.TABS_SECTION, "showIcon", True
        )

        self.tabsShowCloseButton = BooleanOption(
            self.config, self.TABS_SECTION, "showCloseButton", True
        )

        self.tagsNormalFontColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "NormalFontColor",
            "",
        )

        self.tagsNormalHoverBackColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "NormalHoverBackColor",
            "",
        )

        self.tagsNormalHoverBorderColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "NormalHoverBorderColor",
            "",
        )

        self.tagsNormalHoverFontColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "NormalHoverFontColor",
            "",
        )

        self.tagsAddButtonColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "AddButtonColor",
            "",
        )

        self.tagsHoverAddButtonColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "HoverAddButtonColor",
            "",
        )

        self.tagsMarkedBackColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedBackColor",
            "",
        )

        self.tagsMarkedBorderColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedBorderColor",
            "",
        )

        self.tagsMarkedFontColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedFontColor",
            "",
        )

        self.tagsMarkedHoverBackColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedHoverBackColor",
            "",
        )

        self.tagsMarkedHoverBorderColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedHoverBorderColor",
            "",
        )

        self.tagsMarkedHoverFontColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "MarkedHoverFontColor",
            "",
        )

        self.tagsRemoveButtonColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "RemoveButtonColor",
            "",
        )

        self.tagsHoverRemoveButtonColor = StringOption(
            self.config,
            self.TAGS_SECTION,
            "HoverRemoveButtonColor",
            "",
        )

        # Wiki editor styles
        self.wikiLink = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "link",
            StcStyle.parse("fore:#0000FF,underline"),
        )

        self.wikiHeading = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "heading",
            StcStyle.parse("bold"),
        )

        self.wikiCommand = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "command",
            StcStyle.parse("fore:#6A686B"),
        )

        self.wikiComment = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "comment",
            StcStyle.parse("fore:#12B535"),
        )

        self.wikiAttachment = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "attachment",
            StcStyle.parse("fore:#5b81c9,underline"),
        )

        self.wikiThumbnail = StcStyleOption(
            self.config,
            self.WIKI_EDITOR_SECTION,
            "thumbnail",
            StcStyle.parse("fore:#5b81c9,underline"),
        )

        # HTML editor styles
        self.htmlTag = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "tag",
            StcStyle.parse("fore:#000080,bold"),
        )

        self.htmlTagUnknown = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "tag_unknown",
            StcStyle.parse("fore:#FF0000"),
        )

        self.htmlAttribute = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "attribute",
            StcStyle.parse("fore:#008080"),
        )

        self.htmlAttributeUnknown = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "attribute_unknown",
            StcStyle.parse("fore:#FF0000"),
        )

        self.htmlNumber = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "number",
            StcStyle.parse("fore:#000000"),
        )

        self.htmlString = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "string",
            StcStyle.parse("fore:#0000FF"),
        )

        self.htmlComment = StcStyleOption(
            self.config,
            self.HTML_EDITOR_SECTION,
            "comment",
            StcStyle.parse("fore:#12B535"),
        )
