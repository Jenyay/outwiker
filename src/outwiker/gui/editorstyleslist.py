import wx

from outwiker.gui.controls.colorcombobox import ColorComboBox, EVT_CCB_COLOR_SELECTED
from outwiker.gui.stcstyle import StcStyle


class EditorStylesList(wx.Panel):
    """
    Control class for editing editor styles
    (font color, background color, bold, etc.)
    """

    def __init__(self, parent):
        super().__init__(parent)

        self.__createGui()
        self.__layout()
        self.__bind()

        self._styles = []

    def __createGui(self):
        self._stylesList = wx.ListBox(self, style=wx.LB_SINGLE)
        self._stylesList.SetMinSize((150, -1))

        self._fontBox = wx.StaticBox(self, label=_("Font"))
        self._colorPicker = ColorComboBox(self._fontBox)
        self._bold = wx.CheckBox(self._fontBox, label=_("Bold"))
        self._italic = wx.CheckBox(self._fontBox, label=_("Italic"))
        self._underline = wx.CheckBox(self._fontBox, label=_("Underline"))

        self._backgroundBox = wx.StaticBox(self, label=_("Background"))
        self._backColorPicker = ColorComboBox(self._backgroundBox)

    def __layout(self):
        fontBoxSizer = wx.StaticBoxSizer(self._fontBox, wx.VERTICAL)
        fontBoxSizer.Add(self._colorPicker, flag=wx.ALL | wx.EXPAND, border=2)
        fontBoxSizer.Add(self._bold, flag=wx.ALL, border=2)
        fontBoxSizer.Add(self._italic, flag=wx.ALL, border=2)
        fontBoxSizer.Add(self._underline, flag=wx.ALL, border=2)

        backgroundBoxSizer = wx.StaticBoxSizer(self._backgroundBox, wx.VERTICAL)
        backgroundBoxSizer.Add(self._backColorPicker, flag=wx.ALL | wx.EXPAND, border=2)

        stylesBoxSizer = wx.BoxSizer(wx.VERTICAL)
        stylesBoxSizer.Add(fontBoxSizer, flag=wx.EXPAND | wx.ALL, border=2)
        stylesBoxSizer.Add(backgroundBoxSizer, flag=wx.EXPAND | wx.ALL, border=2)

        mainSizer = wx.FlexGridSizer(cols=2)
        mainSizer.AddGrowableRow(0)
        mainSizer.AddGrowableCol(0)
        mainSizer.AddGrowableCol(1)

        mainSizer.Add(self._stylesList, flag=wx.EXPAND | wx.ALL, border=2)
        mainSizer.Add(stylesBoxSizer, flag=wx.EXPAND | wx.ALL, border=2)

        self.SetSizer(mainSizer)
        self.Layout()

    def __bind(self):
        self._stylesList.Bind(wx.EVT_LISTBOX, handler=self._onStyleSelect)
        self._colorPicker.Bind(EVT_CCB_COLOR_SELECTED, handler=self._onStyleChanged)
        self._bold.Bind(wx.EVT_CHECKBOX, handler=self._onStyleChanged)
        self._italic.Bind(wx.EVT_CHECKBOX, handler=self._onStyleChanged)
        self._underline.Bind(wx.EVT_CHECKBOX, handler=self._onStyleChanged)
        self._backColorPicker.Bind(EVT_CCB_COLOR_SELECTED, handler=self._onStyleChanged)

    def _onStyleSelect(self, _event):
        self._updateSelection()

    def _onStyleChanged(self, _event):
        index = self._stylesList.GetSelection()

        if index >= 0:
            fore_color = self._colorPicker.GetSelectedColor()
            back_color = self._backColorPicker.GetSelectedColor()

            self._styles[index].fore = fore_color.GetAsString(wx.C2S_HTML_SYNTAX) if fore_color is not None else None
            self._styles[index].back = back_color.GetAsString(wx.C2S_HTML_SYNTAX) if back_color is not None else None

            self._styles[index].bold = self._bold.IsChecked()
            self._styles[index].italic = self._italic.IsChecked()
            self._styles[index].underline = self._underline.IsChecked()

    def _updateSelection(self):
        index = self._stylesList.GetSelection()

        if index >= 0:
            self._colorPicker.SetSelectedColor(self._styles[index].fore)
            self._backColorPicker.SetSelectedColor(self._styles[index].back)
            self._bold.SetValue(self._styles[index].bold)
            self._italic.SetValue(self._styles[index].italic)
            self._underline.SetValue(self._styles[index].underline)

    def addStyle(self, title: str, style: StcStyle):
        """
        Add a style to the list
        title - style title
        style - instance of the StcStyle class
        """
        self._stylesList.Append(title)
        self._styles.append(style)

        if len(self._styles) == 1:
            self._stylesList.SetSelection(0)
            self._updateSelection()

    def getStyle(self, index: int) -> StcStyle:
        """
        Returns the StcStyle instance by its index
        """
        assert index >= 0
        assert index < len(self._styles)

        return self._styles[index]

    def addColors(self, colors: list[wx.Colour]):
        self._colorPicker.AddColors(colors)
        self._backColorPicker.AddColors(colors)
