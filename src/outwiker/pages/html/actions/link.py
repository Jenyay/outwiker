
import wx

from outwiker.gui.dialogs.linkdialog import LinkDialog
from outwiker.pages.html.htmllinkdialogcontroller import HtmlLinkDialogController


# TODO: Move to other module
def insertLink(application):
    assert application.mainWindow is not None
    assert application.mainWindow.pagePanel is not None

    codeEditor = application.mainWindow.pagePanel.pageView.codeEditor

    with LinkDialog(application.mainWindow) as dlg:
        linkController = HtmlLinkDialogController(
            application.selectedPage, dlg, codeEditor.GetSelectedText()
        )

        if linkController.showDialog() == wx.ID_OK:
            codeEditor.replaceText(linkController.linkResult)
