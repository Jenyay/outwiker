
from abc import ABCMeta, abstractmethod
from typing import TextIO


class BaseUpdater(metaclass=ABCMeta):
    @abstractmethod
    def set_version(self, input_text: TextIO,
                    version: list[int],
                    status: str = '') -> str:
        pass

    @abstractmethod
    def add_version(self, input_text: TextIO,
                    version: list[int],
                    status: str = '') -> str:
        pass

    @abstractmethod
    def set_release_date(self, input_text: TextIO, date_str: str) -> str:
        pass
