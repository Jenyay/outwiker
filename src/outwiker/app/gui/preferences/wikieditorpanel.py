from collections.abc import Iterable

from outwiker.app.gui.preferences.basestyleeditorpanel import BaseStyleEditorPanel
from outwiker.core.config import StcStyleOption
from outwiker.gui.guiconfig import ThemeConfig


class WikiEditorPanel(BaseStyleEditorPanel):
    def __init__(self, parent, application):
        super().__init__(parent)
        self._config = ThemeConfig(application.config)
        self._STYLES = [
            (_("Link"), self._config.wikiLink),
            (_("Heading"), self._config.wikiHeading),
            (_("Command"), self._config.wikiCommand),
            (_("Comment"), self._config.wikiComment),
            (_("Attachments"), self._config.wikiAttachment),
            (_("Thumbnail"), self._config.wikiThumbnail),
        ]

    def _getStyles(self) -> Iterable[tuple[str, StcStyleOption]]:
        return self._STYLES
