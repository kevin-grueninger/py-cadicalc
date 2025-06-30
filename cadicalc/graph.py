"""Module for generating graphs of the patient's data."""

import pyqtgraph as pg
from PySide6.QtCore import QRectF, Slot
from PySide6.QtGui import QPainter
from PySide6.QtQuick import QQuickPaintedItem
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsProxyWidget,
    QGraphicsScene,
    QGraphicsView,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from .translate import translate_by_key


class BarGraph(QWidget):
    """Class for generating bar graphs."""

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        self.plot_widget = pg.PlotWidget()
        self._btn = QPushButton(translate_by_key("k_test_button"))
        layout.addWidget(self.plot_widget)
        layout.addWidget(self._btn)
        self.setLayout(layout)

    @Slot(list, list)  # type: ignore
    def plot(self, x_data, y_data):
        """Plot the given data."""
        self.plot_widget.clear()
        self.plot_widget.plot(x_data, y_data, pen=pg.mkPen(color="b", width=2))


class BarGraphItem(QQuickPaintedItem):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._widget = BarGraph()
        self._proxy = QGraphicsProxyWidget()
        self._proxy.setWidget(self._widget)
        self._scene = QGraphicsScene()
        self._scene.addItem(self._proxy)
        self._view = QGraphicsView(self._scene)
        # self._view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # self._view.setVerticalScrollBarPolicy(arg__1=Qt.ScrollBarAlwaysOff)
        self._view.setFrameShape(QFrame.Shape.NoFrame)

    def boundingRect(self) -> QRectF:
        return QRectF(0, 0, self.width(), self.height())

    def paint(self, painter: QPainter):
        self._view.setGeometry(self.boundingRect().toRect())
        self._view.render(painter)
