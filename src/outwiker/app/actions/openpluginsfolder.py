
from outwiker.app.services.messages import showError
from outwiker.core.system import getOS, getPluginsDirList
from outwiker.gui.baseaction import BaseAction


class OpenPluginsFolderAction(BaseAction):
    """
    Открыть папку с плагинами
    """

    stringId = "OpenPluginsFolder"

    def __init__(self, application):
        self._application = application

    @property
    def title(self):
        return _("Open plugins folder")

    @property
    def description(self):
        return _("Open folder with plugins")

    def run(self, params):
        # 0 - папка рядом с запускаемым файлом,
        # затем идут другие папки, если они есть
        pluginsDir = getPluginsDirList()[-1]
        try:
            getOS().startFile(pluginsDir)
        except OSError:
            text = _(f"Can't open folder '{pluginsDir}'")
            showError(self._application.mainWindow, text)
