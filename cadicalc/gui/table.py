from typing import Any, override

from PySide6 import QtCore
from PySide6.QtCore import Qt


class TableModel(QtCore.QAbstractTableModel):
    """Table model to display tabular data and also set the header text"""

    def __init__(self, data, header: list) -> None:  # noqa: ANN001
        # if len(data) != len(headerData):
        #     raise AttributeError("Header has wrong length")

        super(TableModel, self).__init__()
        self._data = data
        self.header = header

    def data(self, index: int, role: int):  # noqa: ANN201
        if role == Qt.DisplayRole:  # type: ignore
            # See below for the nested-list data structure.
            # .row() indexes into the outer list,
            # .column() indexes into the sub-list
            return self._data[index.row()][index.column()]

    def rowCount(self, index: int) -> int:
        # The length of the outer list.
        return len(self._data)

    def columnCount(self, index: int) -> int:
        # The following takes the first sub-list, and returns
        # the length (only works if all rows are an equal length)
        return len(self._data[0])

    @override
    def headerData(
        self, section: int, orientation: int, role: QtCore.Qt = QtCore.Qt.DisplayRole
    ) -> Any:
        if all(
            (
                orientation == QtCore.Qt.Horizontal,  # type: ignore
                role == QtCore.Qt.DisplayRole,  # type: ignore
                self.header is not None,
            )
        ):
            return self.header[section]
        return super().headerData(section, orientation, role)
