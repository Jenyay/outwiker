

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

    ASK_BEFORE_EXIT_PARAM = "AskBeforeExit"
    ASK_BEFORE_EXIT_DEFAULT = False

    AUTOSAVE_INTERVAL_PARAM = "AutosaveInterval"
    AUTOSAVE_INTERVAL_DEFAULT = 3

    RECENT_WIKI_COUNT_PARAM = "maxcount"
    RECENT_WIKI_COUNT_DEFAULT = 5

    RECENT_ICONS_COUNT_PARAM = "recenticonscount"
    RECENT_ICONS_COUNT_DEFAULT = 30

    RECENT_AUTOOPEN_PARAM = "AutoOpen"
    RECENT_AUTOOPEN_DEFAULT = True

    DATETIME_FORMAT_PARAM = "DateTimeFormat"
    DATETIME_FORMAT_DEFAULT = "%c"

    PAGE_TITLE_TEMPLATE_PARAM = "PageTitleTemplate"
    PAGE_TITLE_TEMPLATE_DEFAULT = ""

    # Последний используемый формат представления даты
    RECENT_DATETIME_FORMAT_PARAM = "RecentDateTimeFormat"

    # Default tab for page(editor / preview / recent used)
    PAGE_TAB_RECENT = 0
    PAGE_TAB_CODE = 1
    PAGE_TAB_RESULT = 2

    PAGE_TAB_PARAM = "PageTab"

    TABLE_COLS_COUNT = "TableColsCount"
    TABLE_COLS_COUNT_DEFAULT = 1

    DEBUG_PARAM = "debug"
    DEBUG_DEFAULT = False

    RECENT_TEXT_COLORS_PARAM = "RecentTextColors"
    RECENT_TEXT_COLORS_DEFAULT = ["#000000", "#FFFFFF", "#ff0000", "#00ff00", "#0000ff", "#8a2be2", "#7fff00", "#d2691e", "#6495ed", "#dc143c", "#00ffff", "#a9a9a9", "#ff8c00", "#ff1493", "#ffd700", "#adff2f", "#ffff00"]

    RECENT_BACKGROUND_COLORS_PARAM = "RecentBackgroundColors"
    RECENT_BACKGROUND_COLORS_DEFAULT = ["#000000", "#FFFFFF", "#ff0000", "#00ff00", "#0000ff", "#8a2be2", "#7fff00", "#d2691e", "#6495ed", "#dc143c", "#00ffff", "#a9a9a9", "#ff8c00", "#ff1493", "#ffd700", "#adff2f", "#ffff00"]

    RECENT_GUI_COLORS_PARAM = "recent_gui_colors"
    RECENT_GUI_COLORS_DEFAULT = ["#000000", "#FFFFFF", "#ff0000", "#00ff00", "#0000ff", "#8a2be2", "#7fff00", "#d2691e", "#6495ed", "#dc143c", "#00ffff", "#a9a9a9", "#ff8c00", "#ff1493", "#ffd700", "#adff2f", "#ffff00"]

    # Toaster delay in milliseconds
    TOASTER_DELAY_PARAM = "ToasterDelay"
    TOASTER_DELAY_DEFAULT = 7000

    # Headers for bookmarks page list in RootPagePanel
    BOOKMARKS_HEADERS_PARAM = "BookmarksHeaders"
    BOOKMARKS_HEADERS_DEFAULT = ""

    def __init__(self, config):
        self.config = config

        # Спрашивать подтверждение выхода?
        self.askBeforeExit = BooleanOption(
            self.config,
            self.GENERAL_SECTION,
            self.ASK_BEFORE_EXIT_PARAM,
            self.ASK_BEFORE_EXIT_DEFAULT,
        )

        # Интервал, через которое происходит автосохранение страницы.
        # Если значение <= 0, значит автосохранение отключено
        self.autosaveInterval = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            self.AUTOSAVE_INTERVAL_PARAM,
            self.AUTOSAVE_INTERVAL_DEFAULT,
        )

        # Количество последних открытых вики
        self.historyLength = IntegerOption(
            self.config,
            self.RECENT_SECTION,
            self.RECENT_WIKI_COUNT_PARAM,
            self.RECENT_WIKI_COUNT_DEFAULT,
        )

        # Recently icons history length
        self.iconsHistoryLength = IntegerOption(
            self.config,
            self.RECENT_SECTION,
            self.RECENT_ICONS_COUNT_PARAM,
            self.RECENT_ICONS_COUNT_DEFAULT,
        )

        # Открывать последнуюю открытую вики при старте?
        self.autoopen = BooleanOption(
            self.config,
            self.RECENT_SECTION,
            self.RECENT_AUTOOPEN_PARAM,
            self.RECENT_AUTOOPEN_DEFAULT,
        )

        # Формат для представления даты и времени модификиции страниц
        self.dateTimeFormat = StringOption(
            self.config,
            self.GENERAL_SECTION,
            self.DATETIME_FORMAT_PARAM,
            self.DATETIME_FORMAT_DEFAULT,
        )

        self.pageTitleTemplate = StringOption(
            self.config,
            self.GENERAL_SECTION,
            self.PAGE_TITLE_TEMPLATE_PARAM,
            self.PAGE_TITLE_TEMPLATE_DEFAULT,
        )

        # Последний используемый формат для представления даты и времени
        # модификиции страниц
        self.recentDateTimeFormat = StringOption(
            self.config,
            self.GENERAL_SECTION,
            self.RECENT_DATETIME_FORMAT_PARAM,
            self.dateTimeFormat.value,
        )

        # Default tab for page(editor / preview / recent used)
        self.pageTab = IntegerOption(
            self.config, self.GENERAL_SECTION, self.PAGE_TAB_PARAM, self.PAGE_TAB_RECENT
        )

        # Default columns count in table dialog
        self.tableColsCount = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            self.TABLE_COLS_COUNT,
            self.TABLE_COLS_COUNT_DEFAULT,
        )

        self.recentTextColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            self.RECENT_TEXT_COLORS_PARAM,
            self.RECENT_TEXT_COLORS_DEFAULT,
            separator=";",
        )

        self.recentBackgroundColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            self.RECENT_BACKGROUND_COLORS_PARAM,
            self.RECENT_BACKGROUND_COLORS_DEFAULT,
            separator=";",
        )

        self.recentGuiColors = ListOption(
            self.config,
            self.GENERAL_SECTION,
            self.RECENT_GUI_COLORS_PARAM,
            self.RECENT_GUI_COLORS_DEFAULT,
            separator=";",
        )

        self.debug = BooleanOption(
            self.config, self.GENERAL_SECTION, self.DEBUG_PARAM, self.DEBUG_DEFAULT
        )

        self.toasterDelay = IntegerOption(
            self.config,
            self.GENERAL_SECTION,
            self.TOASTER_DELAY_PARAM,
            self.TOASTER_DELAY_DEFAULT,
        )

        self.bookmarksHeaders = StringOption(
            self.config,
            self.GENERAL_SECTION,
            self.BOOKMARKS_HEADERS_PARAM,
            self.BOOKMARKS_HEADERS_DEFAULT,
        )


class PluginsConfig:
    """
    Класс для хранения настроек, связанных с плагинами
    """

    PLUGINS_SECTION = "Plugins"
    DISABLED_PARAM = "Disabled"

    def __init__(self, config):
        self.config = config

        self.disabledPlugins = ListOption(
            self.config,
            PluginsConfig.PLUGINS_SECTION,
            PluginsConfig.DISABLED_PARAM,
            [],
            separator=";",
        )


class TrayConfig:
    """
    Класс для хранения настроек, связанных с иконками в трее
    """

    MINIMIZE_TO_TRAY_PARAM = "MinimizeToTray"
    MINIMIZE_TO_TRAY_DEFAULT = 0

    CLOSE_BUTTON_ACTION_PARAM = "CloseButtonAction"
    CLOSE_BUTTON_ACTION_DEFAULT = 0

    START_ICONIZED_PARAM = "StartIconized"
    START_ICONIZED_DEFAULT = False

    ALWAYS_SHOW_TRAY_ICON_PARAM = "AlwaysShowTrayIcon"
    ALWAYS_SHOW_TRAY_ICON_DEFAULT = False

    MINIMIZE_ON_CLOSE_PARAM = "MinimizeOnClose"
    MINIMIZE_ON_CLOSE_DEFAULT = False

    def __init__(self, config):
        self.config = config

        # Minimize button action
        self.minimizeToTray = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            TrayConfig.MINIMIZE_TO_TRAY_PARAM,
            TrayConfig.MINIMIZE_TO_TRAY_DEFAULT,
        )

        # Close button action
        self.closeButtonAction = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            TrayConfig.CLOSE_BUTTON_ACTION_PARAM,
            TrayConfig.CLOSE_BUTTON_ACTION_DEFAULT,
        )

        # Execute minimized?
        self.startIconized = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            TrayConfig.START_ICONIZED_PARAM,
            TrayConfig.START_ICONIZED_DEFAULT,
        )

        # Всегда показывать иконку в трее?
        self.alwaysShowTrayIcon = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            TrayConfig.ALWAYS_SHOW_TRAY_ICON_PARAM,
            TrayConfig.ALWAYS_SHOW_TRAY_ICON_DEFAULT,
        )

        # Сворачивать окно программы при закрытии главного окна
        self.minimizeOnClose = BooleanOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            TrayConfig.MINIMIZE_ON_CLOSE_PARAM,
            TrayConfig.MINIMIZE_ON_CLOSE_DEFAULT,
        )


class EditorConfig:
    """
    Класс для хранения настроек редактора
    """

    EDITOR_SECTION = "Editor"

    SHOW_LINE_NUMBERS_PARAM = "ShowLineNumbers"
    SHOW_LINE_NUMBERS_DEFAULT = False

    TAB_WIDTH_PARAM = "TabWidth"
    TAB_WIDTH_DEFAULT = 4

    TAB_USE_SPACES_PARAM = "TabUseSpaces"
    TAB_USE_SPACES_DEFAULT = False

    FONT_SIZE_PARAM = "size"
    FONT_SIZE_DEFAULT = 10

    FONT_NAME_PARAM = "FaceName"
    FONT_NAME_DEFAULT = ""

    FONT_BOLD_PARAM = "bold"
    FONT_BOLD_DEFAULT = False

    FONT_ITALIC_PARAM = "italic"
    FONT_ITALIC_DEFAULT = False

    # Поведение клавиш Home / End.
    HOME_END_OF_LINE = 0
    HOME_END_OF_PARAGRAPH = 1

    HOME_END_KEYS_PARAM = "HomeEndKeys"
    HOME_END_KEYS_DEFAULT = HOME_END_OF_LINE

    # Main font color
    FONT_COLOR_PARAM = "FontColor"
    FONT_COLOR_DEFAULT = "#000000"

    # Line number font color
    LINE_NUMBER_FONT_COLOR_PARAM = "LineNumberFontColor"
    LINE_NUMBER_FONT_COLOR_DEFAULT = "#000000"

    # Цвет фона
    BACK_COLOR_PARAM = "BackColor"
    BACK_COLOR_DEFAULT = "#FFFFFF"

    # Selected text font color (empty string means the default font color)
    SEL_FONT_COLOR_PARAM = "SelFontColor"
    SEL_FONT_COLOR_DEFAULT = "#000000"

    # Selected text background color
    SEL_BACK_COLOR_PARAM = "SelBackColor"
    SEL_BACK_COLOR_DEFAULT = "#C0C0C0"

    # Margin background color
    MARGIN_BACK_COLOR_PARAM = "MarginBackColor"
    MARGIN_BACK_COLOR_DEFAULT = "#C4C4C4"

    MARGIN_WIDTH_PARAM = "MarginWidth"
    MARGIN_WIDTH_DEFAULT = 0

    # Spell checker
    SPELL_DICTS_PARAM = "dictionaries"
    SPELL_DICT_DEFAULT = "en_US, ru_RU, ru_YO, uk_UA"

    SPELL_ENABLE_PARAM = "SpellChecking"
    SPELL_ENABLE_DEFAULT = True

    SPELL_SKIP_DIGITS_PARAM = "SpellSkipDigits"
    SPELL_SKIP_DIGITS_DEFAULT = True

    def __init__(self, config):
        self.config = config

        # Показывать номера строк в редакторе?
        self.lineNumbers = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SHOW_LINE_NUMBERS_PARAM,
            EditorConfig.SHOW_LINE_NUMBERS_DEFAULT,
        )

        # Размер табуляции
        self.tabWidth = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.TAB_WIDTH_PARAM,
            EditorConfig.TAB_WIDTH_DEFAULT,
        )

        # Add spaces instead tabs
        self.tabUseSpaces = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.TAB_USE_SPACES_PARAM,
            EditorConfig.TAB_USE_SPACES_DEFAULT,
        )

        # Размер шрифта
        self.fontSize = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.FONT_SIZE_PARAM,
            EditorConfig.FONT_SIZE_DEFAULT,
        )

        # Начертание шрифта
        self.fontName = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.FONT_NAME_PARAM,
            EditorConfig.FONT_NAME_DEFAULT,
        )

        self.fontIsBold = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.FONT_BOLD_PARAM,
            EditorConfig.FONT_BOLD_DEFAULT,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.FONT_ITALIC_PARAM,
            EditorConfig.FONT_ITALIC_DEFAULT,
        )

        # Поведение клавиш Home / End
        self.homeEndKeys = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.HOME_END_KEYS_PARAM,
            EditorConfig.HOME_END_KEYS_DEFAULT,
        )

        self.fontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.FONT_COLOR_PARAM,
            EditorConfig.FONT_COLOR_DEFAULT,
        )

        self.lineNumberFontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.LINE_NUMBER_FONT_COLOR_PARAM,
            EditorConfig.LINE_NUMBER_FONT_COLOR_DEFAULT,
        )

        self.backColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.BACK_COLOR_PARAM,
            EditorConfig.BACK_COLOR_DEFAULT,
        )

        self.selFontColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SEL_FONT_COLOR_PARAM,
            EditorConfig.SEL_FONT_COLOR_DEFAULT,
        )

        self.selBackColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SEL_BACK_COLOR_PARAM,
            EditorConfig.SEL_BACK_COLOR_DEFAULT,
        )

        self.marginBackColor = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.MARGIN_BACK_COLOR_PARAM,
            EditorConfig.MARGIN_BACK_COLOR_DEFAULT,
        )

        self.marginWidth = IntegerOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.MARGIN_WIDTH_PARAM,
            EditorConfig.MARGIN_WIDTH_DEFAULT,
        )

        self.spellCheckerDicts = StringOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SPELL_DICTS_PARAM,
            EditorConfig.SPELL_DICT_DEFAULT,
        )

        self.spellEnabled = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SPELL_ENABLE_PARAM,
            EditorConfig.SPELL_ENABLE_DEFAULT,
        )

        self.spellSkipDigits = BooleanOption(
            self.config,
            EditorConfig.EDITOR_SECTION,
            EditorConfig.SPELL_SKIP_DIGITS_PARAM,
            EditorConfig.SPELL_SKIP_DIGITS_DEFAULT,
        )


class HtmlEditorStylesConfig:
    """
    Класс для хранения настроек стилей редактора HTML
    """

    HTML_STYLES_SECTION = "EditorStyles"

    STYLE_TAG_PARAM = "tag"
    STYLE_TAG_DEFAULT = StcStyle.parse("fore:#000080,bold")

    STYLE_TAG_UNKNOWN_PARAM = "tag_unknown"
    STYLE_TAG_UNKNOWN_DEFAULT = StcStyle.parse("fore:#FF0000")

    STYLE_ATTRIBUTE_PARAM = "attribute"
    STYLE_ATTRIBUTE_DEFAULT = StcStyle.parse("fore:#008080")

    STYLE_ATTRIBUTE_UNKNOWN_PARAM = "attribute_unknown"
    STYLE_ATTRIBUTE_UNKNOWN_DEFAULT = StcStyle.parse("fore:#FF0000")

    STYLE_NUMBER_PARAM = "number"
    STYLE_NUMBER_DEFAULT = StcStyle.parse("fore:#000000")

    STYLE_STRING_PARAM = "string"
    STYLE_STRING_DEFAULT = StcStyle.parse("fore:#0000FF")

    STYLE_COMMENT_PARAM = "comment"
    STYLE_COMMENT_DEFAULT = StcStyle.parse("fore:#12B535")

    def __init__(self, config):
        self.config = config

        self.tag = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_TAG_PARAM,
            HtmlEditorStylesConfig.STYLE_TAG_DEFAULT,
        )

        self.tagUnknown = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_TAG_UNKNOWN_PARAM,
            HtmlEditorStylesConfig.STYLE_TAG_UNKNOWN_DEFAULT,
        )

        self.attribute = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_ATTRIBUTE_PARAM,
            HtmlEditorStylesConfig.STYLE_ATTRIBUTE_DEFAULT,
        )

        self.attributeUnknown = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_ATTRIBUTE_UNKNOWN_PARAM,
            HtmlEditorStylesConfig.STYLE_ATTRIBUTE_UNKNOWN_DEFAULT,
        )

        self.number = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_NUMBER_PARAM,
            HtmlEditorStylesConfig.STYLE_NUMBER_DEFAULT,
        )

        self.string = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_STRING_PARAM,
            HtmlEditorStylesConfig.STYLE_STRING_DEFAULT,
        )

        self.comment = StcStyleOption(
            self.config,
            HtmlEditorStylesConfig.HTML_STYLES_SECTION,
            HtmlEditorStylesConfig.STYLE_COMMENT_PARAM,
            HtmlEditorStylesConfig.STYLE_COMMENT_DEFAULT,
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
    FONT_SIZE_DEFAULT = 10

    FONT_BOLD_PARAM = "FontBold"
    FONT_BOLD_DEFAULT = False

    FONT_ITALIC_PARAM = "FontItalic"
    FONT_ITALIC_DEFAULT = False

    USER_STYLE_PARAM = "UserStyle"
    USER_STYLE_DEFAULT = ""

    HTML_IMPROVER_PARAM = "HtmlImprover"
    HTML_IMPROVER_DEFAULT = "brimprover"

    def __init__(self, config):
        self.config = config

        self.fontSize = IntegerOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_SIZE_PARAM,
            HtmlRenderConfig.FONT_SIZE_DEFAULT,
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
            HtmlRenderConfig.FONT_BOLD_DEFAULT,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.FONT_ITALIC_PARAM,
            HtmlRenderConfig.FONT_ITALIC_DEFAULT,
        )

        self.userStyle = StringOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.USER_STYLE_PARAM,
            HtmlRenderConfig.USER_STYLE_DEFAULT,
        )

        self.HTMLImprover = StringOption(
            self.config,
            HtmlRenderConfig.HTML_SECTION,
            HtmlRenderConfig.HTML_IMPROVER_PARAM,
            HtmlRenderConfig.HTML_IMPROVER_DEFAULT,
        )


class TextPrintConfig:
    """
    Класс для хранения настроек печати текста
    """

    PRINT_SECTION = "Print"

    FONT_NAME_PARAM = "FontFaceName"
    FONT_NAME_DEFAULT = "Arial"

    FONT_SIZE_PARAM = "FontSize"
    FONT_SIZE_DEFAULT = 10

    FONT_BOLD_PARAM = "FontBold"
    FONT_BOLD_DEFAULT = False

    FONT_ITALIC_PARAM = "FontItalic"
    FONT_ITALIC_DEFAULT = False

    PAPPER_SIZE_PARAM = "PaperId"
    PAPPER_SIZE_DEFAULT = wx.PAPER_A4

    MARGIN_TOP_PARAM = "MarginTop"
    MARGIN_TOP_DEFAULT = 20

    MARGIN_BOTTOM_PARAM = "MarginBottom"
    MARGIN_BOTTOM_DEFAULT = 20

    MARGIN_LEFT_PARAM = "MarginLeft"
    MARGIN_LEFT_DEFAULT = 20

    MARGIN_RIGHT_PARAM = "MarginRight"
    MARGIN_RIGHT_DEFAULT = 20

    def __init__(self, config):
        self.config = config

        # Настройки шрифта
        self.fontName = StringOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.FONT_NAME_PARAM,
            TextPrintConfig.FONT_NAME_DEFAULT,
        )

        self.fontSize = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.FONT_SIZE_PARAM,
            TextPrintConfig.FONT_SIZE_DEFAULT,
        )

        self.fontIsBold = BooleanOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.FONT_BOLD_PARAM,
            TextPrintConfig.FONT_BOLD_DEFAULT,
        )

        self.fontIsItalic = BooleanOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.FONT_ITALIC_PARAM,
            TextPrintConfig.FONT_ITALIC_DEFAULT,
        )

        self.paperId = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.PAPPER_SIZE_PARAM,
            TextPrintConfig.PAPPER_SIZE_DEFAULT,
        )

        self.marginTop = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.MARGIN_TOP_PARAM,
            TextPrintConfig.MARGIN_TOP_DEFAULT,
        )

        self.marginBottom = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.MARGIN_BOTTOM_PARAM,
            TextPrintConfig.MARGIN_BOTTOM_DEFAULT,
        )

        self.marginLeft = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.MARGIN_LEFT_PARAM,
            TextPrintConfig.MARGIN_LEFT_DEFAULT,
        )

        self.marginRight = IntegerOption(
            self.config,
            TextPrintConfig.PRINT_SECTION,
            TextPrintConfig.MARGIN_RIGHT_PARAM,
            TextPrintConfig.MARGIN_RIGHT_DEFAULT,
        )


class MainWindowConfig:
    """
    Класс для хранения настроек главного окна
    """

    MAIN_WINDOW_SECTION = "MainWindow"

    TITLE_FORMAT_PARAM = "Title"
    TITLE_FORMAT_DEFAULT = "{page} - {file} - OutWiker"

    WIDTH_PARAM = "width"
    WIDTH_DEFAULT = 800

    HEIGHT_PARAM = "height"
    HEIGHT_DEFAULT = 680

    XPOS_PARAM = "xpos"
    XPOS_DEFAULT = 0

    YPOS_PARAM = "ypos"
    YPOS_DEFAULT = 0

    FULLSCREEN_PARAM = "fullscreen"
    FULLSCREEN_DEFAULT = False

    MAXIMIZED_PARAM = "maximized"
    MAXIMIZED_DEFAULT = False

    # Размер области в статусной панели для показа даты изменения текущей
    # страницы
    DATETIME_STATUS_WIDTH_PARAM = "datetime_status_width"
    DATETIME_STATUS_WIDTH_DEFAULT = 250

    STATUSBAR_VISIBLE_PARAM = "statusbar_visible"
    STATUSBAR_VISIBLE_DEFAULT = True

    MAIN_PANES_BACKGROUND_COLOR_PARAM = "main_panes_background_color"
    MAIN_PANES_BACKGROUND_COLOR_DEFAULT = ""

    MAIN_PANES_TEXT_COLOR_PARAM = "main_panes_text_color"
    MAIN_PANES_TEXT_COLOR_DEFAULT = ""

    TOOLBAR_ICON_SIZE_PARAM = "ButtonsIconSize"
    TOOLBAR_ICON_SIZE_DEFAULT = 16

    def __init__(self, config):
        self.config = config

        self.titleFormat = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.TITLE_FORMAT_PARAM,
            self.TITLE_FORMAT_DEFAULT,
        )

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        self.xPos = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.XPOS_PARAM,
            self.XPOS_DEFAULT,
        )

        self.yPos = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.YPOS_PARAM,
            self.YPOS_DEFAULT,
        )

        self.fullscreen = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.FULLSCREEN_PARAM,
            self.FULLSCREEN_DEFAULT,
        )

        self.maximized = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.MAXIMIZED_PARAM,
            self.MAXIMIZED_DEFAULT,
        )

        self.datetimeStatusWidth = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.DATETIME_STATUS_WIDTH_PARAM,
            self.DATETIME_STATUS_WIDTH_DEFAULT,
        )

        self.statusbar_visible = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.STATUSBAR_VISIBLE_PARAM,
            self.STATUSBAR_VISIBLE_DEFAULT,
        )

        self.mainPanesBackgroundColor = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.MAIN_PANES_BACKGROUND_COLOR_PARAM,
            self.MAIN_PANES_BACKGROUND_COLOR_DEFAULT,
        )

        self.mainPanesTextColor = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.MAIN_PANES_TEXT_COLOR_PARAM,
            self.MAIN_PANES_TEXT_COLOR_DEFAULT,
        )

        self.buttonsIconSize = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.TOOLBAR_ICON_SIZE_PARAM,
            self.TOOLBAR_ICON_SIZE_DEFAULT,
        )


class TreeConfig:
    """
    Класс для хранения настроек панели с деревом
    """

    SECTION = "NotesTree"

    WIDTH_PARAM = "Width"
    WIDTH_DEFAULT = 250

    HEIGHT_PARAM = "Height"
    HEIGHT_DEFAULT = 250

    PANE_OPTIONS_PARAM = "TreePane"
    PANE_OPTIONS_DEFAULT = ""

    FONT_SIZE_PARAM = "FontSize"
    FONT_SIZE_DEFAULT = None

    SHOW_NOTE_ICONS_PARAM = "ShowNoteIcons"
    SHOW_NOTE_ICONS_DEFAULT = True

    ICON_SIZE_PARAM = "IconSize"
    ICON_SIZE_DEFAULT = 16

    # Extra icons
    EXTRA_ICON_BOOKMARK_PARAM = "ExtraIconBookmark"
    EXTRA_ICON_BOOKMARK_DEFAULT = True

    EXTRA_ICON_READ_ONLY_PARAM = "ExtraIconReadOnly"
    EXTRA_ICON_READ_ONLY_DEFAULT = True

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            TreeConfig.WIDTH_PARAM,
            TreeConfig.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            TreeConfig.HEIGHT_PARAM,
            TreeConfig.HEIGHT_DEFAULT,
        )

        # Параметры панели с деревом
        self.pane = StringOption(
            self.config,
            TreeConfig.SECTION,
            TreeConfig.PANE_OPTIONS_PARAM,
            TreeConfig.PANE_OPTIONS_DEFAULT,
        )

        self.fontSize = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            TreeConfig.FONT_SIZE_PARAM,
            TreeConfig.FONT_SIZE_DEFAULT,
        )

        self.showNoteIcons = BooleanOption(
            self.config,
            TreeConfig.SECTION,
            self.SHOW_NOTE_ICONS_PARAM,
            self.SHOW_NOTE_ICONS_DEFAULT,
        )

        # Extra icons
        self.extraIconBookmark = BooleanOption(
            self.config,
            TreeConfig.SECTION,
            self.EXTRA_ICON_BOOKMARK_PARAM,
            self.EXTRA_ICON_BOOKMARK_DEFAULT,
        )

        self.extraIconReadOnly = BooleanOption(
            self.config,
            TreeConfig.SECTION,
            self.EXTRA_ICON_READ_ONLY_PARAM,
            self.EXTRA_ICON_READ_ONLY_DEFAULT,
        )

        self.iconSize = IntegerOption(
            self.config,
            TreeConfig.SECTION,
            self.ICON_SIZE_PARAM,
            self.ICON_SIZE_DEFAULT,
        )


class AttachConfig:
    """
    Класс для хранения настроек панели с вложенными файлами
    """

    WIDTH_PARAM = "AttachesWidth"
    WIDTH_DEFAULT = 250

    HEIGHT_PARAM = "AttachesHeight"
    HEIGHT_DEFAULT = 150

    PANE_OPTIONS_PARAM = "AttachesPane"
    PANE_OPTIONS_DEFAULT = ""

    ACTION_INSERT_LINK = 0
    ACTION_OPEN = 1

    DOUBLE_CLICK_ACTION_PARAM = "AttachDoubleClickAction"
    DOUBLE_CLICK_ACTION_DEFAULT = ACTION_OPEN

    SHOW_HIDDEN_DIRS_PARAM = "ShowHiddenDirs"
    SHOW_HIDDEN_DIRS_DEFAULT = False

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        self.pane = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.PANE_OPTIONS_PARAM,
            self.PANE_OPTIONS_DEFAULT,
        )

        self.doubleClickAction = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.DOUBLE_CLICK_ACTION_PARAM,
            self.DOUBLE_CLICK_ACTION_DEFAULT,
        )

        self.showHiddenDirs = BooleanOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.SHOW_HIDDEN_DIRS_PARAM,
            self.SHOW_HIDDEN_DIRS_DEFAULT,
        )


class BookmarksPaneConfig:
    """Options for the bookmarks management pane"""

    WIDTH_PARAM = "BookmarksPaneWidth"
    WIDTH_DEFAULT = 950

    HEIGHT_PARAM = "BookmarksPaneHeight"
    HEIGHT_DEFAULT = 500

    PANE_OPTIONS_PARAM = "BookmarksPane"
    PANE_OPTIONS_DEFAULT = ""

    HEADERS_PARAM = "BookmarksPaneHeaders"
    HEADERS_DEFAULT = ""

    def __init__(self, config):
        self.config = config
        self.width = IntegerOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )
        self.height = IntegerOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )
        self.pane = StringOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.PANE_OPTIONS_PARAM,
            self.PANE_OPTIONS_DEFAULT,
        )
        self.headers = StringOption(
            config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEADERS_PARAM,
            self.HEADERS_DEFAULT,
        )


class TagsCloudConfig:
    """
    Класс для хранения настроек панели с облагом тегов
    """

    WIDTH_PARAM = "TagsCloudWidth"
    WIDTH_DEFAULT = 250

    HEIGHT_PARAM = "TagsCloudHeight"
    HEIGHT_DEFAULT = 170

    PANE_OPTIONS_PARAM = "TagsCloudPane"
    PANE_OPTIONS_DEFAULT = ""

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        # Параметры панели с деревом
        self.pane = StringOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.PANE_OPTIONS_PARAM,
            self.PANE_OPTIONS_DEFAULT,
        )


class BookmarksDialogConfig:
    WIDTH_PARAM = "BookmarksDialogWidth"
    WIDTH_DEFAULT = 800

    HEIGHT_PARAM = "BookmarksDialogHeight"
    HEIGHT_DEFAULT = 450

    X_PARAM = "BookmarksDialogX"
    X_DEFAULT = -1

    Y_PARAM = "BookmarksDialogY"
    Y_DEFAULT = -1

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        self.x = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.X_PARAM,
            self.X_DEFAULT,
        )

        self.y = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.Y_PARAM,
            self.Y_DEFAULT,
        )


class PageDialogConfig:
    WIDTH_PARAM = "PageDialogWidth"
    WIDTH_DEFAULT = 500

    HEIGHT_PARAM = "PageDialogHeight"
    HEIGHT_DEFAULT = 350

    # Последний используемый стиль
    RECENT_STYLE_PARAM = "RecentStyle"
    RECENT_STYLE_DEFAULT = ""

    RECENT_CREATED_PAGE_TYPE_PARAM = "RecentCreatedPageType"
    RECENT_CREATED_PAGE_TYPE_DEFAULT = "wiki"

    NEW_PAGE_ORDER_CALCULATOR_SIBLING_PARAM = "PageOrderCalculatorSibling"
    NEW_PAGE_ORDER_CALCULATOR_SIBLING_DEFAULT = 1

    NEW_PAGE_ORDER_CALCULATOR_CHILD_PARAM = "PageOrderCalculatorChild"
    NEW_PAGE_ORDER_CALCULATOR_CHILD_DEFAULT = 1

    PAGE_TITLE_COLORS_PARAM = "PageTitleColors"
    PAGE_TITLE_COLORS_DEFAULT = ["#FF0000", "#800080", "#FFA500", "#FFD700", "#5733FF", "#A133FF", "#FF5733", "#40E0D0", "#003366", "#006400", "#8B0000", "#4B0082", "#654321"]

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        self.recentStyle = StringOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            self.RECENT_STYLE_PARAM,
            self.RECENT_STYLE_DEFAULT,
        )

        self.recentCreatedPageType = StringOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            self.RECENT_CREATED_PAGE_TYPE_PARAM,
            self.RECENT_CREATED_PAGE_TYPE_DEFAULT,
        )

        self.newPageOrderCalculatorSibling = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            self.NEW_PAGE_ORDER_CALCULATOR_SIBLING_PARAM,
            self.NEW_PAGE_ORDER_CALCULATOR_SIBLING_DEFAULT,
        )

        self.newPageOrderCalculatorChild = IntegerOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            self.NEW_PAGE_ORDER_CALCULATOR_CHILD_PARAM,
            self.NEW_PAGE_ORDER_CALCULATOR_CHILD_DEFAULT,
        )

        self.PageTitleColors = ListOption(
            self.config,
            GeneralGuiConfig.GENERAL_SECTION,
            self.PAGE_TITLE_COLORS_PARAM,
            self.PAGE_TITLE_COLORS_DEFAULT,
            separator=";",
        )


class PrefDialogConfig:
    WIDTH_PARAM = "PrefDialogWidth"
    WIDTH_DEFAULT = 800

    HEIGHT_PARAM = "PrefDialogHeight"
    HEIGHT_DEFAULT = 500

    TREE_WIDTH_PARAM = "PrefDialogTreeWidth"
    TREE_WIDTH_DEFAULT = 300

    def __init__(self, config):
        self.config = config

        self.width = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.WIDTH_PARAM,
            self.WIDTH_DEFAULT,
        )

        self.height = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.HEIGHT_PARAM,
            self.HEIGHT_DEFAULT,
        )

        self.treeWidth = IntegerOption(
            self.config,
            MainWindowConfig.MAIN_WINDOW_SECTION,
            self.TREE_WIDTH_PARAM,
            self.TREE_WIDTH_DEFAULT,
        )


class TagsConfig:
    """
    Options for tags and tag cloud
    """

    SECTION = "Tags"

    POPUP_HEADERS_PARAM = "PopupHeaders"
    POPUP_HEADERS_DEFAULT = ""

    POPUP_WIDTH_PARAM = "TagsPopupWidth"
    POPUP_WIDTH_DEFAULT = 825

    POPUP_HEIGHT_PARAM = "TagsPopupHeight"
    POPUP_HEIGHT_DEFAULT = 200

    MIN_FONT_SIZE_PARAM = "MinFontSize"
    MIN_FONT_SIZE_DEFAULT = 8

    MAX_FONT_SIZE_PARAM = "MaxFontSize"
    MAX_FONT_SIZE_DEFAULT = 16

    TAGS_CLOUD_MODE_PARAM = "TagsCloudMode"
    TAGS_CLOUD_MODE_DEFAULT = TAGS_CLOUD_MODE_CONTINUOUS

    ENABLE_TOOLTIPS_PARAM = "EnableTooltips"
    ENABLE_TOOLTIPS_DEFAULT = True

    def __init__(self, config):
        self.config = config

        self.popupHeaders = StringOption(
            self.config,
            self.SECTION,
            self.POPUP_HEADERS_PARAM,
            self.POPUP_HEADERS_DEFAULT,
        )

        self.popupWidth = IntegerOption(
            self.config,
            self.SECTION,
            self.POPUP_WIDTH_PARAM,
            self.POPUP_WIDTH_DEFAULT,
        )

        self.popupHeight = IntegerOption(
            self.config,
            self.SECTION,
            self.POPUP_HEIGHT_PARAM,
            self.POPUP_HEIGHT_DEFAULT,
        )

        self.minFontSize = IntegerOption(
            self.config,
            self.SECTION,
            self.MIN_FONT_SIZE_PARAM,
            self.MIN_FONT_SIZE_DEFAULT,
        )

        self.maxFontSize = IntegerOption(
            self.config,
            self.SECTION,
            self.MAX_FONT_SIZE_PARAM,
            self.MAX_FONT_SIZE_DEFAULT,
        )

        self.tagsCloudMode = StringOption(
            self.config,
            self.SECTION,
            self.TAGS_CLOUD_MODE_PARAM,
            self.TAGS_CLOUD_MODE_DEFAULT,
        )

        self.enableTooltips = BooleanOption(
            self.config,
            self.SECTION,
            self.ENABLE_TOOLTIPS_PARAM,
            self.ENABLE_TOOLTIPS_DEFAULT,
        )

        self.normalFontColor = StringOption(
            self.config,
            self.SECTION,
            "NormalFontColor",
            "",
        )

        self.normalHoverBackColor = StringOption(
            self.config,
            self.SECTION,
            "NormalHoverBackColor",
            "",
        )

        self.normalHoverBorderColor = StringOption(
            self.config,
            self.SECTION,
            "NormalHoverBorderColor",
            "",
        )

        self.normalHoverFontColor = StringOption(
            self.config,
            self.SECTION,
            "NormalHoverFontColor",
            "",
        )

        self.addButtonColor = StringOption(
            self.config,
            self.SECTION,
            "AddButtonColor",
            "",
        )

        self.hoverAddButtonColor = StringOption(
            self.config,
            self.SECTION,
            "HoverAddButtonColor",
            "",
        )

        self.markedBackColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedBackColor",
            "",
        )

        self.markedBorderColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedBorderColor",
            "",
        )

        self.markedFontColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedFontColor",
            "",
        )

        self.markedHoverBackColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedHoverBackColor",
            "",
        )

        self.markedHoverBorderColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedHoverBorderColor",
            "",
        )

        self.markedHoverFontColor = StringOption(
            self.config,
            self.SECTION,
            "MarkedHoverFontColor",
            "",
        )

        self.removeButtonColor = StringOption(
            self.config,
            self.SECTION,
            "RemoveButtonColor",
            "",
        )

        self.hoverRemoveButtonColor = StringOption(
            self.config,
            self.SECTION,
            "HoverRemoveButtonColor",
            "",
        )


class TabsConfig:
    SECTION = "Tabs"

    def __init__(self, config):
        self.config = config

        self.minTabWidth = IntegerOption(
            self.config,
            self.SECTION,
            "MinTabWidth",
            150,
        )

        self.maxTabWidth = IntegerOption(
            self.config,
            self.SECTION,
            "MaxTabWidth",
            450,
        )

        self.marginHorizontal = IntegerOption(
            self.config,
            self.SECTION,
            "MarginHorizontal",
            8,
        )

        self.marginVertical = IntegerOption(
            self.config,
            self.SECTION,
            "MarginVertical",
            5,
        )

        self.iconSize = IntegerOption(
            self.config,
            self.SECTION,
            "IconSize",
            16,
        )

        self.backColorNormal = StringOption(
            self.config,
            self.SECTION,
            "BackColorNormal",
            "",
        )

        self.backColorHover = StringOption(
            self.config,
            self.SECTION,
            "BackColorHover",
            "",
        )

        self.backColorDowned = StringOption(
            self.config,
            self.SECTION,
            "BackColorDowned",
            "",
        )

        self.backColorDragged = StringOption(
            self.config,
            self.SECTION,
            "BackColorDragged",
            "",
        )

        self.backColorSelected = StringOption(
            self.config,
            self.SECTION,
            "BackColorSelected",
            "",
        )

        self.fontColorNormal = StringOption(
            self.config,
            self.SECTION,
            "FontColorNormal",
            "",
        )

        self.fontColorHover = StringOption(
            self.config,
            self.SECTION,
            "FontColorHover",
            "",
        )

        self.fontColorDowned = StringOption(
            self.config,
            self.SECTION,
            "FontColorDowned",
            "",
        )

        self.fontColorDragged = StringOption(
            self.config,
            self.SECTION,
            "FontColorDragged",
            "",
        )

        self.fontColorSelected = StringOption(
            self.config,
            self.SECTION,
            "FontColorSelected",
            "",
        )

        self.fontSize = IntegerOption(
            self.config,
            self.SECTION,
            "FontSize",
            0,
        )

        self.borderColor = StringOption(
            self.config,
            self.SECTION,
            "BorderColor",
            "",
        )

        self.showIcon = BooleanOption(self.config, self.SECTION, "showIcon", True)

        self.showCloseButton = BooleanOption(
            self.config, self.SECTION, "showCloseButton", True
        )
