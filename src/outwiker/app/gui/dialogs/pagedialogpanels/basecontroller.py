from abc import ABCMeta

from outwiker.core.tree import BasePage, WikiPage


class BasePageDialogController(metaclass=ABCMeta):
    def __init__(self, application):
        self._application = application

    def setPageProperties(self, page: WikiPage) -> bool:
        """
        Return True if success and False otherwise
        """
        return True

    def initBeforeCreation(self, parentPage: BasePage, currentPage: WikiPage | None):
        """
        Initialize the panel before new page creation
        parentPage - the parent page for new page
        """

    def initBeforeEditing(self, currentPage: WikiPage):
        """
        Initialize the panel before new page editing.
        page - page for editing
        """

    def validateBeforeCreation(self, parentPage) -> bool:
        return True

    def validateBeforeEditing(self, currentPage: WikiPage) -> bool:
        return True

    def saveParams(self):
        pass

    def clear(self):
        pass
