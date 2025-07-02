from _typeshed import Incomplete
from PySide6.QtCore import QRectF
from PySide6.QtGui import QPainter
from PySide6.QtQuick import QQuickPaintedItem
from PySide6.QtWidgets import QWidget

from .translate import translate_by_key as translate_by_key

class BarGraph(QWidget):
    """Class for generating bar graphs."""

    plot_widget: Incomplete
    def __init__(self, parent: Incomplete | None = None) -> None: ...
    def plot(self, x_data, y_data) -> None:
        """Plot the given data."""

class BarGraphItem(QQuickPaintedItem):
    def __init__(self, parent: Incomplete | None = None) -> None: ...
    def boundingRect(self) -> QRectF: ...
    def paint(self, painter: QPainter): ...
