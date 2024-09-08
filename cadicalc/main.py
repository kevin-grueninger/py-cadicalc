import logging
import sys
from typing import Never

from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from cadicalc.config import Config
from cadicalc.gui.gui import TopbarBridge
from cadicalc.resource import ResourceManager


def run_cadicalc(config: Config) -> Never:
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

    engine.rootContext().setContextProperty(
        "topbarBridge", TopbarBridge(engine.rootObjects()[0])
    )
    if not engine.rootObjects():
        sys.exit(-1)
    sys.exit(app.exec())


if __name__ == "__main__":
    config = Config()
    run_cadicalc(config)
