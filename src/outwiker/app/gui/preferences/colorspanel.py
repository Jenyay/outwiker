import wx

from outwiker.core.application import Application
from outwiker.core.config import StringOption
from outwiker.gui.controls.colorcombobox import ColorComboBox
from outwiker.gui.guiconfig import EditorConfig, GeneralGuiConfig, ThemeConfig
from outwiker.gui.preferences.prefpanel import BasePrefPanel


class ColorElement:
    def __init__(self, title: str, config_param: StringOption) -> None:
        self._title = title
        self._config_param = config_param
        self._ctrl: ColorComboBox | None = None

    @property
    def title(self) -> str:
        return self._title

    @property
    def config_param(self) -> StringOption:
        return self._config_param

    @property
    def ctrl(self) -> ColorComboBox | None:
        return self._ctrl

    @ctrl.setter
    def ctrl(self, value: ColorComboBox | None) -> None:
        self._ctrl = value


class ColorsPanel(BasePrefPanel):
    def __init__(self, parent, application: Application):
        super().__init__(parent)
        self._editorGuiConfig = EditorConfig(application.config)
        self._generalGuiConfig = GeneralGuiConfig(application.config)
        self._themeConfig = ThemeConfig(application.config)

        self._color_sections: dict[str, list[ColorElement]] = {}
        self._fillParams()

        self._recentGuiColors = [
            wx.Colour(color_txt)
            for color_txt in self._generalGuiConfig.recentGuiColors.value
            if wx.Colour(color_txt).IsOk()
        ]

        self._createGUI()

        self.LoadState()
        self.SetupScrolling()

    def _fillParams(self):
        self._fillMainWindowParams()
        self._fillEditorParams()
        self._fillTabsParams()
        self._fillTagsParams()

    def _fillMainWindowParams(self):
        self.addColorParam(
            _("Main window"),
            _("Main panels background color"),
            self._themeConfig.mainPanesBackgroundColor,
        )
        self.addColorParam(
            _("Main window"),
            _("Main panels text color"),
            self._themeConfig.mainPanesTextColor,
        )

    def _fillEditorParams(self):
        self.addColorParam(
            _("Editor"), _("Font color"), self._editorGuiConfig.fontColor
        )
        self.addColorParam(
            _("Editor"), _("Background color"), self._editorGuiConfig.backColor
        )
        self.addColorParam(
            _("Editor"),
            _("Font color of the selected text"),
            self._editorGuiConfig.selFontColor,
        )
        self.addColorParam(
            _("Editor"),
            _("Background color of the selected text"),
            self._editorGuiConfig.selBackColor,
        )
        self.addColorParam(
            _("Editor"),
            _("Line number font color"),
            self._editorGuiConfig.lineNumberFontColor,
        )
        self.addColorParam(
            _("Editor"),
            _("Page margin background color"),
            self._editorGuiConfig.marginBackColor,
        )

    def _fillTabsParams(self):
        self.addColorParam(
            _("Tabs"), _("Tab color"), self._themeConfig.tabsBackColorNormal
        )
        self.addColorParam(
            _("Tabs"), _("Font color"), self._themeConfig.tabsFontColorNormal
        )
        self.addColorParam(
            _("Tabs"), _("Border color"), self._themeConfig.tabsBorderColor
        )
        self.addColorParam(
            _("Tabs"),
            _("Selected tab color"),
            self._themeConfig.tabsBackColorSelected,
        )
        self.addColorParam(
            _("Tabs"),
            _("Selected tab font color"),
            self._themeConfig.tabsFontColorSelected,
        )

        self.addColorParam(
            _("Tabs"),
            _("Tab color (hovered)"),
            self._themeConfig.tabsBackColorHover,
        )
        self.addColorParam(
            _("Tabs"),
            _("Font color (hovered)"),
            self._themeConfig.tabsFontColorHover,
        )

        self.addColorParam(
            _("Tabs"),
            _("Tab color (pressed)"),
            self._themeConfig.tabsBackColorDowned,
        )
        self.addColorParam(
            _("Tabs"),
            _("Font color (pressed)"),
            self._themeConfig.tabsFontColorDowned,
        )

        self.addColorParam(
            _("Tabs"),
            _("Tab color (dragged)"),
            self._themeConfig.tabsBackColorDragged,
        )
        self.addColorParam(
            _("Tabs"),
            _("Font color (dragged)"),
            self._themeConfig.tabsFontColorDragged,
        )

    def _fillTagsParams(self):
        self.addColorParam(
            _("Tags"),
            _("Font color"),
            self._themeConfig.tagsNormalFontColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Add button color"),
            self._themeConfig.tagsAddButtonColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Remove button color"),
            self._themeConfig.tagsRemoveButtonColor,
        )

        self.addColorParam(
            _("Tags"),
            _("Selected tag color"),
            self._themeConfig.tagsMarkedBackColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Selected tag font color"),
            self._themeConfig.tagsMarkedFontColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Selected tag border color"),
            self._themeConfig.tagsMarkedBorderColor,
        )

        self.addColorParam(
            _("Tags"),
            _("Tag color (hover)"),
            self._themeConfig.tagsNormalHoverBackColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Font color (hover)"),
            self._themeConfig.tagsNormalHoverFontColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Border color (hover)"),
            self._themeConfig.tagsNormalHoverBorderColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Add button color (hover)"),
            self._themeConfig.tagsHoverAddButtonColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Remove button color (hover)"),
            self._themeConfig.tagsHoverRemoveButtonColor,
        )

        self.addColorParam(
            _("Tags"),
            _("Selected tag color (hover)"),
            self._themeConfig.tagsMarkedHoverBackColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Selected tag font color (hover)"),
            self._themeConfig.tagsMarkedHoverFontColor,
        )
        self.addColorParam(
            _("Tags"),
            _("Selected tag border color (hover)"),
            self._themeConfig.tagsMarkedHoverBorderColor,
        )

    def addColorParam(
        self, section: str, title: str, config_param: StringOption
    ) -> None:
        if section not in self._color_sections:
            self._color_sections[section] = []

        self._color_sections[section].append(ColorElement(title, config_param))

    def _createGUI(self):
        main_sizer = wx.FlexGridSizer(cols=1)
        main_sizer.AddGrowableCol(0)

        self._createSections(main_sizer)

        self.SetSizer(main_sizer)
        self.Layout()

    def _createSections(self, main_sizer):
        for section_title, items in self._color_sections.items():
            sizer = self._createSection(main_sizer, section_title, bold_title=True)[1]
            for color_element in items:
                ctrl = self._createLabelAndColorComboBox(color_element.title, sizer)[1]
                ctrl.AddColors(self._recentGuiColors)
                color_element.ctrl = ctrl

    def LoadState(self):
        for items in self._color_sections.values():
            for color_element in items:
                color_element.ctrl.SetSelectedColor(
                    wx.Colour(color_element.config_param.value)
                )

    def Save(self):
        for items in self._color_sections.values():
            for color_element in items:
                color = color_element.ctrl.GetSelectedColor()
                if color is not None:
                    color_element.config_param.value = color.GetAsString(
                        wx.C2S_HTML_SYNTAX
                    )
                else:
                    color_element.config_param.value = None
