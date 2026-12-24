from collections.abc import Iterable

from outwiker.app.gui.preferences.basestyleeditorpanel import BaseStyleEditorPanel
from outwiker.core.config import StcStyleOption
from outwiker.gui.guiconfig import ThemeConfig


class HtmlEditorPanel(BaseStyleEditorPanel):
    def __init__(self, parent, application):
        super().__init__(parent)
        self._config = ThemeConfig(application.config)
        self._STYLES = [
            (_("Tag"), self._config.htmlTag),
            (_("Unknown tag"), self._config.htmlTagUnknown),
            (_("Attribute"), self._config.htmlAttribute),
            (_("Unknown attribute"), self._config.htmlAttributeUnknown),
            (_("Number"), self._config.htmlNumber),
            (_("String"), self._config.htmlString),
            (_("Comment"), self._config.htmlComment),
        ]

    def _getStyles(self) -> Iterable[tuple[str, StcStyleOption]]:
        return self._STYLES
