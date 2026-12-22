import wx

from outwiker.core.application import Application
from outwiker.gui.defines import TABS_MAX_FONT_SIZE, TABS_MIN_FONT_SIZE
from outwiker.gui.guiconfig import ThemeConfig
from outwiker.gui.preferences.prefpanel import BasePrefPanel


class TabsPanel(BasePrefPanel):
    def __init__(self, parent, application: Application):
        super().__init__(parent)
        self._themeConfig = ThemeConfig(application.config)
        self._icon_sizes = [16, 20, 24, 32, 48]
        self._createGUI()
        self.LoadState()
        self.SetupScrolling()

    def _createGUI(self):
        main_sizer = wx.FlexGridSizer(cols=2)
        main_sizer.AddGrowableCol(0)

        self._minTabWidthCtrl = self._createLabelAndSpin(
            _("Minimum tab width"), 40, 600, main_sizer
        )[1]
        self._maxTabWidthCtrl = self._createLabelAndSpin(
            _("Maximum tab width"), 50, 600, main_sizer
        )[1]

        self._marginHorizontalCtrl = self._createLabelAndSpin(
            _("Horizontal padding"), 0, 24, main_sizer
        )[1]
        self._marginVerticalCtrl = self._createLabelAndSpin(
            _("Vertical padding"), 0, 24, main_sizer
        )[1]

        self._fontSizeComboBox = self._createLabelAndFontSize(
            _("Font size"),
            TABS_MIN_FONT_SIZE,
            TABS_MAX_FONT_SIZE,
            main_sizer,
        )[1]

        self._showIconCheckBox = self._createCheckBox(_("Show note icons"), main_sizer)
        main_sizer.AddStretchSpacer()

        self._iconSizeComboBox = self._createIconSizeGui(
            _("Icon size"), self._icon_sizes, main_sizer
        )[1]

        self._showCloseButtonCheckBox = self._createCheckBox(
            _("Show close buttons"), main_sizer
        )
        main_sizer.AddStretchSpacer()

        self.SetSizer(main_sizer)
        self.Layout()

    def LoadState(self):
        self._minTabWidthCtrl.SetValue(self._themeConfig.tabsMinTabWidth.value)
        self._maxTabWidthCtrl.SetValue(self._themeConfig.tabsMaxTabWidth.value)

        self._marginHorizontalCtrl.SetValue(
            self._themeConfig.tabsMarginHorizontal.value
        )
        self._marginVerticalCtrl.SetValue(self._themeConfig.tabsMarginVertical.value)

        font_size = self._themeConfig.tabsFontSize.value

        if (
            font_size is None
            or font_size < TABS_MIN_FONT_SIZE
            or font_size > TABS_MAX_FONT_SIZE
        ):
            self._fontSizeComboBox.SetSelection(0)
        else:
            index = 1 + font_size - TABS_MIN_FONT_SIZE
            self._fontSizeComboBox.SetSelection(index)

        self._showIconCheckBox.SetValue(self._themeConfig.tabsShowIcon.value)
        self._showCloseButtonCheckBox.SetValue(
            self._themeConfig.tabsShowCloseButton.value
        )

        icon_size = self._themeConfig.tabsIconSize.value
        icon_size_index = 0
        for n, size in enumerate(self._icon_sizes):
            if size == icon_size:
                icon_size_index = n

        self._iconSizeComboBox.SetSelection(icon_size_index)

    def Save(self):
        min_tab_width = self._minTabWidthCtrl.GetValue()
        max_tab_width = self._maxTabWidthCtrl.GetValue()
        min_tab_width = min(min_tab_width, max_tab_width)

        self._themeConfig.tabsMinTabWidth.value = min_tab_width
        self._themeConfig.tabsMaxTabWidth.value = max_tab_width

        self._themeConfig.tabsMarginHorizontal.value = (
            self._marginHorizontalCtrl.GetValue()
        )
        self._themeConfig.tabsMarginVertical.value = self._marginVerticalCtrl.GetValue()

        font_size_index = self._fontSizeComboBox.GetSelection()
        if font_size_index == 0:
            self._themeConfig.tabsFontSize.value = None
        else:
            font_size = font_size_index - 1 + TABS_MIN_FONT_SIZE
            self._themeConfig.tabsFontSize.value = font_size

        self._themeConfig.tabsShowIcon.value = self._showIconCheckBox.GetValue()
        self._themeConfig.tabsShowCloseButton.value = (
            self._showCloseButtonCheckBox.GetValue()
        )

        icon_size = self._icon_sizes[self._iconSizeComboBox.GetSelection()]
        self._themeConfig.tabsIconSize.value = icon_size
