import wx

from outwiker.app.gui.dialogs.pagedialog import createChildPage
from outwiker.core.application import Application
from outwiker.gui.guiconfig import GeneralGuiConfig

from .basepagepanel import BasePagePanel
from .controls.pagelist import EVT_PAGE_CLICK, PageList
from .controls.pagelist_columns import ColumnsFactory


class RootPagePanel(BasePagePanel):
    """Page panel for the notes root"""

    def __init__(self, parent, application):
        super().__init__(parent, application)
        self._createGUI()

    def SetupScrolling(self, *args, **kwargs):
        # wxWidgets 3.4.0 changed the scrolled-window best-size calculation to
        # use GetScrollbarSize(), which returns 0 on GTK3 with overlay
        # scrollbars. Panels without an explicit minimum size then get a best
        # size of (-1, -1), and CurrentPagePanel's growable content sizer
        # leaves them at their 1x1 creation size, rendering them empty.
        # Setting any explicit minimum size prevents this collapse; 1x1 is
        # enough.
        self.SetMinSize((1, 1))
        super().SetupScrolling(*args, **kwargs)

    def _createGUI(self):
        self._panels = [
            _NotesTreePathPanel(self, self._application),
            _ButtonsPanel(self, self._application),
            _BookmarksPanel(self, self._application),
        ]

        mainSizer = wx.FlexGridSizer(cols=1)
        mainSizer.AddGrowableCol(0)

        for panel in self._panels:
            mainSizer.Add(panel, flag=wx.EXPAND | wx.ALL, border=4)

        self.SetSizer(mainSizer)
        self.Layout()
        self.SetupScrolling()

    def UpdateView(self, page):
        for panel in self._panels:
            panel.updatePanel()

    def Clear(self):
        for panel in self._panels:
            panel.clear()

    def Print(self):
        pass

    def Save(self):
        pass

    def checkForExternalEditAndSave(self):
        pass


class _ButtonsPanel(wx.Panel):
    """
    Panel with buttons
    """

    def __init__(self, parent, application):
        super().__init__(parent)
        self._application = application
        self._createGUI()

    def updatePanel(self):
        pass

    def clear(self):
        pass

    def _createGUI(self):
        buttonsSizer = wx.BoxSizer(wx.HORIZONTAL)
        self._addNewPageButton = wx.Button(self, label=_("Create new page..."))
        self._addNewPageButton.Bind(wx.EVT_BUTTON, handler=self._onNewPage)

        buttonsSizer.Add(self._addNewPageButton, flag=wx.ALIGN_LEFT | wx.ALL, border=4)

        self.SetSizer(buttonsSizer)

    def _onNewPage(self, event):
        createChildPage(self._application.mainWindow, None, self._application)


class _NotesTreePathPanel(wx.Panel):
    """
    Panel with information about path to current note tree
    """

    def __init__(self, parent, application):
        super().__init__(parent)
        self._application = application
        self._createGUI()

    def updatePanel(self):
        if self._application.wikiroot is not None:
            self._pathTextCtrl.SetValue(self._application.wikiroot.path)

    def clear(self):
        pass

    def _createGUI(self):
        self._pathStaticText = wx.StaticText(
            self, label=_("Path to current note tree"), style=wx.ALIGN_CENTER_HORIZONTAL
        )

        self._pathTextCtrl = wx.TextCtrl(
            self, style=wx.TE_READONLY, value=self._application.wikiroot.path
        )

        pathSizer = wx.FlexGridSizer(cols=2)
        pathSizer.AddGrowableCol(1)
        pathSizer.Add(
            self._pathStaticText, flag=wx.ALIGN_CENTER_VERTICAL | wx.ALL, border=4
        )
        pathSizer.Add(
            self._pathTextCtrl,
            flag=wx.ALIGN_CENTER_VERTICAL | wx.EXPAND | wx.ALL,
            border=4,
        )

        self.SetSizer(pathSizer)


class _BookmarksPanel(wx.Panel):
    """
    Panel with bookmarks list
    """

    def __init__(self, parent, application: Application):
        super().__init__(parent)
        self._application = application
        self._config = GeneralGuiConfig(self._application.config)
        self._createGUI()

    def updatePanel(self):
        self._updateBookmarks()

    def clear(self):
        self._pageList.updateColumnsWidth()
        columns_string = ColumnsFactory.toString(self._pageList.getColumns())
        self._config.bookmarksHeaders.value = columns_string
        wx.SafeYield()

    def _updateBookmarks(self):
        assert self._application.wikiroot is not None

        # wikiroot = self._application.wikiroot
        bookmarks = self._application.bookmarks
        page_list = [
            bookmarks[n] for n in range(len(bookmarks)) if bookmarks[n] is not None
        ]
        self._pageList.setPageList(page_list)

    def _createPageList(self):
        pageList = PageList(self)
        pageList.SetMinSize((-1, 250))

        columnsFactory = ColumnsFactory()
        columns = columnsFactory.createColumnsFromString(
            self._config.bookmarksHeaders.value
        )
        if not columns:
            columns = columnsFactory.createDefaultColumns()

        pageList.setColumns(columns)
        pageList.Bind(EVT_PAGE_CLICK, handler=self._onPageClick)
        return pageList

    def _createGUI(self):
        self._bookmarksLabel = wx.StaticText(self, label=_("Bookmarks"))
        self._pageList = self._createPageList()

        bookmarksSizer = wx.FlexGridSizer(cols=1)
        bookmarksSizer.AddGrowableCol(0)
        bookmarksSizer.AddGrowableRow(1)

        bookmarksSizer.Add(
            self._bookmarksLabel, flag=wx.ALIGN_CENTER_VERTICAL | wx.ALL, border=4
        )

        bookmarksSizer.Add(self._pageList, flag=wx.EXPAND | wx.ALL, border=4)

        self.SetSizer(bookmarksSizer)

    def _onPageClick(self, event):
        self._application.selectedPage = event.page
