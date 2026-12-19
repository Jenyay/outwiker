from abc import ABCMeta, abstractmethod

from .tree import BasePage


class PageOrderCalculator(metaclass=ABCMeta):
    """Base class for calculating the order of a new page"""

    @abstractmethod
    def get_order(self, parent: BasePage, alias: str) -> int: ...


class OrderCalculatorIndex(PageOrderCalculator):
    """Add a page at a specific index of the siblings"""

    def __init__(self, index: int):
        self._index = index

    def get_order(self, parent: BasePage, alias: str) -> int:
        return self._index


class OrderCalculatorBottom(PageOrderCalculator):
    """Add a page to bottom of the siblings"""

    def get_order(self, parent: BasePage, alias: str) -> int:
        return len(parent.children)


class OrderCalculatorAlphabetically(PageOrderCalculator):
    """Sort a page alias alphabetically"""

    def get_order(self, parent: BasePage, alias: str) -> int:
        order = len(parent.children)
        alias_lower = alias.lower()
        for n, page in enumerate(parent.children):
            if alias_lower < page.display_title.lower():
                order = n
                break

        return order
