import wx

from outwiker.gui.defines import NOTES_TREE_MAX_FONT_SIZE, NOTES_TREE_MIN_FONT_SIZE
from outwiker.gui.guiconfig import ThemeConfig
from outwiker.gui.preferences.configelements import BooleanElement
from outwiker.gui.preferences.prefpanel import BasePrefPanel


class NotesTreePanel(BasePrefPanel):
    def __init__(self, parent, application):
        super().__init__(parent)
        self._config = ThemeConfig(application.config)
        self._icon_sizes = [16, 20, 24, 32, 48]
        self._createGUI()

        self.LoadState()
        self.SetupScrolling()

    def _createGUI(self):
        main_sizer = wx.FlexGridSizer(cols=1)
        main_sizer.AddGrowableCol(0)

        sizer = wx.FlexGridSizer(cols=2)
        sizer.AddGrowableCol(1)
        self._fontSizeComboBox = self._createLabelAndFontSize(
            _("Font size"),
            NOTES_TREE_MIN_FONT_SIZE,
            NOTES_TREE_MAX_FONT_SIZE,
            sizer,
        )[1]

        self._iconSizeComboBox = self._createIconSizeGui(
            _("Icon size"), self._icon_sizes, sizer
        )[1]
        self._showNoteIconsCheckBox = self._createCheckBox(_("Show note icons"), sizer)
        sizer.AddStretchSpacer()

        main_sizer.Add(sizer, flag=wx.EXPAND)

        self._createExtraIconsGUI(main_sizer)
        self.SetSizer(main_sizer)

    def _createExtraIconsGUI(self, main_sizer):
        sizer = self._createSection(main_sizer, _("Extra icons"), cols=1)[1]
        self._extraIconBookmarksCheckBox = self._createCheckBox(
            _("Show bookmark icon"), sizer
        )
        self._extraIconReadonlyCheckBox = self._createCheckBox(
            _("Show read-only icon"), sizer
        )

    def LoadState(self):
        """
        Load state from config
        """
        font_size = self._config.treeFontSize.value

        if (
            font_size is None
            or font_size < NOTES_TREE_MIN_FONT_SIZE
            or font_size > NOTES_TREE_MAX_FONT_SIZE
        ):
            self._fontSizeComboBox.SetSelection(0)
        else:
            index = 1 + font_size - NOTES_TREE_MIN_FONT_SIZE
            self._fontSizeComboBox.SetSelection(index)

        self.extraIconBookmark = BooleanElement(
            self._config.treeExtraIconBookmark, self._extraIconBookmarksCheckBox
        )
        self.readOnlyIcon = BooleanElement(
            self._config.treeExtraIconReadOnly, self._extraIconReadonlyCheckBox
        )
        self.showNoteIcons = BooleanElement(
            self._config.treeShowNoteIcons, self._showNoteIconsCheckBox
        )

        icon_size = self._config.treeIconSize.value
        icon_size_index = 0
        for n, size in enumerate(self._icon_sizes):
            if size == icon_size:
                icon_size_index = n

        self._iconSizeComboBox.SetSelection(icon_size_index)

    def Save(self):
        """
        Save state to config
        """
        font_size_index = self._fontSizeComboBox.GetSelection()
        if font_size_index == 0:
            self._config.treeFontSize.value = None
        else:
            font_size = font_size_index - 1 + NOTES_TREE_MIN_FONT_SIZE
            self._config.treeFontSize.value = font_size

        self.extraIconBookmark.save()
        self.readOnlyIcon.save()
        self.showNoteIcons.save()

        icon_size = self._icon_sizes[self._iconSizeComboBox.GetSelection()]
        self._config.treeIconSize.value = icon_size
