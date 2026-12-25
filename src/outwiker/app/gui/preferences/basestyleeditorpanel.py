from abc import abstractmethod
from collections.abc import Iterable

import wx

from outwiker.core.config import StcStyleOption
from outwiker.gui.editorstyleslist import EditorStylesList
from outwiker.gui.preferences.prefpanel import BasePrefPanel


class BaseStyleEditorPanel(BasePrefPanel):
    def __init__(self, parent):
        super().__init__(parent)

        self.__createGui()
        self.__layout()
        self.SetupScrolling()

    @abstractmethod
    def _getStyles(self) -> Iterable[tuple[str, StcStyleOption]]: ...

    def __createGui(self):
        self._stylesList = EditorStylesList(self)

    def __layout(self):
        mainSizer = wx.FlexGridSizer(cols=1)
        mainSizer.AddGrowableCol(0)
        mainSizer.AddGrowableRow(0)

        mainSizer.Add(self._stylesList, flag=wx.ALL | wx.EXPAND, border=2)

        self.SetSizer(mainSizer)
        self.Layout()

    def LoadState(self):
        styles = self._getStyles()
        colors_set: set[wx.Colour] = set()
        for _title, option in styles:
            style = option.value
            if style.fore is not None:
                colors_set.add(style.fore)

            if style.back is not None:
                colors_set.add(style.back)

        colors_list = [wx.Colour(color) for color in colors_set]
        self._stylesList.addColors(colors_list)

        for title, option in styles:
            self._stylesList.addStyle(title, option.value)

    def Save(self):
        for n, (_title, option) in enumerate(self._getStyles()):
            option.value = self._stylesList.getStyle(n)
