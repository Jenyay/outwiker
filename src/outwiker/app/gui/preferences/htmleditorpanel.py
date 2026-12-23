import wx

from outwiker.gui.editorstyleslist import EditorStylesList
from outwiker.gui.guiconfig import ThemeConfig
from outwiker.gui.preferences.prefpanel import BasePrefPanel


class HtmlEditorPanel(BasePrefPanel):
    def __init__(self, parent, application):
        super().__init__(parent)

        self._config = ThemeConfig(application.config)

        self.__createGui()
        self.__layout()
        self.SetupScrolling()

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
        self._stylesList.addStyle(_("Tag"), self._config.htmlTag.value)

        self._stylesList.addStyle(_("Unknown tag"), self._config.htmlTagUnknown.value)

        self._stylesList.addStyle(_("Attribute"), self._config.htmlAttribute.value)

        self._stylesList.addStyle(
            _("Unknown attribute"), self._config.htmlAttributeUnknown.value
        )

        self._stylesList.addStyle(_("Number"), self._config.htmlNumber.value)
        self._stylesList.addStyle(_("String"), self._config.htmlString.value)

        self._stylesList.addStyle(_("Comment"), self._config.htmlComment.value)

    def Save(self):
        self._config.htmlTag.value = self._stylesList.getStyle(0)
        self._config.htmlTagUnknown.value = self._stylesList.getStyle(1)
        self._config.htmlAttribute.value = self._stylesList.getStyle(2)
        self._config.htmlAttributeUnknown.value = self._stylesList.getStyle(3)
        self._config.htmlNumber.value = self._stylesList.getStyle(4)
        self._config.htmlString.value = self._stylesList.getStyle(5)
        self._config.htmlComment.value = self._stylesList.getStyle(6)
