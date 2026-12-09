
import wx

from outwiker.core.text import dictToStr
from outwiker.gui.guiconfig import GeneralGuiConfig


class BaseTableDialogController:
    def __init__(self, dialog, suffix, config):
        """
        suffix - suffix for future table ('', '2', '3', etc)
        """
        self._dialog = dialog
        self._config = GeneralGuiConfig(config)
        self._suffix = suffix

    def _getCells(self):
        cell = f"\n(:cell{self._suffix}:)"
        cells = "".join([cell] * self._dialog.colsCount)
        return cells

    def _getHCells(self):
        cell = f"\n(:hcell{self._suffix}:)"
        cells = "".join([cell] * self._dialog.colsCount)
        return cells

    def _getRows(self):
        cells = self._getCells()
        row = f"\n(:row{self._suffix}:)" + cells

        if self._dialog.headerCells:
            hcells = self._getHCells()
            hrow = f"\n(:row{self._suffix}:)" + hcells
            body = "".join([hrow] + [row] * (self._dialog.rowsCount - 1))
        else:
            body = "".join([row] * self._dialog.rowsCount)

        return body


class TableDialogController(BaseTableDialogController):
    def __init__(self, dialog, suffix, config):
        """
        suffix - suffix for future table ('', '2', '3', etc)
        """
        super().__init__(dialog, suffix, config)

        self._dialog.colsCount = self._config.tableColsCount.value

    def showDialog(self):
        result = self._dialog.ShowModal()
        if result == wx.ID_OK:
            self._config.tableColsCount.value = self._dialog.colsCount

        return result

    def getResult(self):
        """
        Return wiki notation string with (:table:)...(:tableend:) commands
        """
        params = dictToStr(self._getTableParams())

        if params:
            params = " " + params

        begin = f"(:table{self._suffix}{params}:)"
        body = self._getRows()
        end = f"\n(:table{self._suffix}end:)"

        result = "".join([begin, body, end])
        return result

    def _getTableParams(self):
        """
        Return dictionary, where key - parameter name, value - parameter value
        """
        params = {}
        if self._dialog.borderWidth != 0:
            params["border"] = str(self._dialog.borderWidth)

        return params


class TableRowsDialogController(BaseTableDialogController):
    def __init__(self, dialog, suffix, config):
        """
        suffix - suffix for future table ('', '2', '3', etc)
        """
        super().__init__(dialog, suffix, config)
        self._dialog.colsCount = self._config.tableColsCount.value

    def showDialog(self):
        result = self._dialog.ShowModal()
        if result == wx.ID_OK:
            self._config.tableColsCount.value = self._dialog.colsCount

        return result

    def getResult(self):
        """
        Return wiki notation string with (:row:)(:cell:)(:cell:)... commands
        """
        body = self._getRows().strip()
        return body
