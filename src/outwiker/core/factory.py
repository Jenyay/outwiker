import os.path
from abc import ABCMeta, abstractmethod

from .exceptions import ReadonlyException
from .pageorder import (
    OrderCalculatorBottom,
    PageOrderCalculator,
)
from .tree import BasePage, WikiPage
from .treetools import getAlternativeTitle


class PageFactory(metaclass=ABCMeta):
    """
    Класс для создания страниц
    """

    def create(
        self,
        parent: BasePage,
        alias: str,
        tags: list[str],
        order_calculator: PageOrderCalculator | None = None,
    ) -> WikiPage:
        """
        Создать страницу. Вызывать этот метод вместо конструктора
        """
        if parent.readonly:
            raise ReadonlyException

        if order_calculator is None:
            order_calculator = OrderCalculatorBottom()

        siblings = [child_page.title for child_page in parent.children]
        title = getAlternativeTitle(alias, siblings)
        path = os.path.join(parent.path, title)

        page = WikiPage(path, title, parent)
        order = order_calculator.get_order(parent, alias)
        parent.addToChildren(page, order)

        try:
            page.initAfterCreating(tags)
        except Exception:
            parent.removeFromChildren(page)
            raise

        if title != alias:
            page.alias = alias

        page.setTypeString(self.getPageTypeString())
        if not page.readonly:
            page.getUid(generate=True)
        return page

    @property
    @abstractmethod
    def title(self) -> str:
        """
        Название страницы, показываемое пользователю
        """
        raise NotImplementedError

    @abstractmethod
    def getPageView(self, parent, application):
        """Метод возвращает контрол,
        который будет отображать и редактировать страницу
        """
        raise NotImplementedError

    @abstractmethod
    def getPageTypeString(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def createPageAdapter(self, page):
        raise NotImplementedError
