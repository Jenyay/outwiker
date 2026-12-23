from outwiker.core.config import (
    BooleanOption,
    IntegerOption,
    StringOption,
)


class WikiConfig:
    """
    Класс, хранящий указатели на настройки, связанные с викиы
    """

    # Секция конфига для параметров, связанных с викистраницей
    WIKI_SECTION = "Wiki"

    # Имя параметра "Показывать ли код HTML?"
    SHOW_HTML_CODE_PARAM = "ShowHtmlCode"

    # Имя параметра для размера превьюшек по умолчанию
    THUMB_SIZE_PARAM = "ThumbSize"

    # Имя параметра, показывающего, надо ли выводить список
    # прикрепленных файлов вместо пустой страницы
    SHOW_ATTACH_BLANK_PARAM = "ShowAttachInsteadBlank"

    # Размер превьюшек по умолчанию
    THUMB_SIZE_DEFAULT = 250

    # Имя параметра "Стиль ссылок по умолчанию"
    LINK_STYLE_PARAM = "DefaultLinkStyle"

    # Стиль ссылок по умолчанию ([[... -> ...]] или [[... | ...]])
    LINK_STYLE_DEFAULT = 0

    COLORIZE_SYNTAX_PARAM = "ColorizeSyntax"
    COLORIZE_SYNTAX_DEFAULT = True

    RECENT_STYLE_NAME_PARAM = "RecentStyleName"
    RECENT_STYLE_NAME_DEFAULT = ""

    def __init__(self, config):
        self.config = config

        # Показывать вкладку с HTML-кодом?
        self.showHtmlCodeOptions = BooleanOption(
            self.config, WikiConfig.WIKI_SECTION, WikiConfig.SHOW_HTML_CODE_PARAM, True
        )

        # Размер превьюшек по умолчанию
        self.thumbSizeOptions = IntegerOption(
            self.config,
            WikiConfig.WIKI_SECTION,
            WikiConfig.THUMB_SIZE_PARAM,
            WikiConfig.THUMB_SIZE_DEFAULT,
        )

        # Показывать список прикрепленных файлов вместо пустой страницы?
        self.showAttachInsteadBlankOptions = BooleanOption(
            self.config,
            WikiConfig.WIKI_SECTION,
            WikiConfig.SHOW_ATTACH_BLANK_PARAM,
            True,
        )

        # Стиль ссылок по умолчанию
        self.linkStyleOptions = IntegerOption(
            self.config,
            WikiConfig.WIKI_SECTION,
            WikiConfig.LINK_STYLE_PARAM,
            WikiConfig.LINK_STYLE_DEFAULT,
        )

        self.colorizeSyntax = BooleanOption(
            self.config,
            self.WIKI_SECTION,
            self.COLORIZE_SYNTAX_PARAM,
            self.COLORIZE_SYNTAX_DEFAULT,
        )

        self.recentStyleName = StringOption(
            self.config,
            self.WIKI_SECTION,
            self.RECENT_STYLE_NAME_PARAM,
            self.RECENT_STYLE_NAME_DEFAULT,
        )
