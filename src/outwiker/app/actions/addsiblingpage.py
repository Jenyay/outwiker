from outwiker.app.gui.dialogs.pagedialog import createSiblingPage
from outwiker.gui.baseaction import BaseAction


class AddSiblingPageAction(BaseAction):
    """Добавить страницу того же уровня, что и выбранная"""

    stringId = "AddSiblingPage"

    def __init__(self, application):
        self._application = application

    @property
    def title(self):
        return _("Create sibling page…")

    @property
    def description(self):
        return _("Create sibling page")

    def run(self, params):
        createSiblingPage(
            self._application.mainWindow,
            self._application.selectedPage,
            self._application,
        )
