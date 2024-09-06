import logging
import sys
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickView

from cadicalc.resource import ResourceManager

if __name__ == "__main__":

    logging.basicConfig(level=logging.DEBUG)

    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    # set logger format
    formatter = logging.Formatter("[%(asctime)s][%(levelname)s] %(message)s")
    for handler in logger.handlers:
        handler.setFormatter(formatter)

    app = QGuiApplication(sys.argv)
    engine = QQmlApplicationEngine()

    topbar_import = ResourceManager.instance()["gui/topbar"]
    engine.addImportPath(topbar_import)
    engine.load(ResourceManager.instance()["gui/main"])
    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())
