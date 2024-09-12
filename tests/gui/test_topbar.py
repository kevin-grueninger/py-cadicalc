"""Test the Topbar QML component."""

import pytest
from PySide6 import QtCore
from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlApplicationEngine


@pytest.fixture
def topbar(qtbot) -> QtCore.QObject:  # noqa: ANN001
    """Creates a Topbar fixture for testing."""
    engine = QQmlApplicationEngine()
    engine.load(QUrl("Topbar.qml"))
    topbar = engine.rootObjects()[0]

    # TODO set propertie values

    qtbot.addWidget(topbar)
    return topbar


# TODO add tests
