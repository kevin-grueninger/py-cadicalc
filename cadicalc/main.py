"""
Main Window Pane using PySide6 with QtQuick
"""

from PySide6.QtCore import QUrl
from PySide6.QtQuick import QQuickView

import cadicalc.resource as resource


class MainPane(QQuickView):
    """
    Main Pane showing following components outlined in the
    """

    def __init__(self) -> None:
        QQuickView.__init__(self)
        self.setSource(QUrl(resource.ResourceManager.instance()["main.qml"]))
        self.show()


if __name__ == "__main__":
    import logging
    import sys

    logging.basicConfig(level=logging.DEBUG)
    logger = logging.getLogger(__name__)

    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    window = MainPane()
    window.show()

    sys.exit(app.exec())
