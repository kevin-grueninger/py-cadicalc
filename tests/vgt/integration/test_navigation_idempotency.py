"""Navigation idempotency and consistency tests.

This module tests fundamental laws of navigation behavior:
- Idempotency: Multiple operations have same effect as single operation
- Route Independence: Different paths to same destination yield same state
- State Consistency: Application state remains consistent across navigation
- Determinism: Same operations always produce same results
"""

from typing import Any

import pytest
from PySide6.QtCore import QObject, Qt
from PySide6.QtQuick import QQuickItem
from pytestqt.qtbot import QtBot

from cadicalc.app import App
from cadicalc.gui import models
from tests.vgt.fixtures import load_patient, vgt_app, vgt_capture_logs, vgt_config  # noqa: F401


@pytest.mark.gui
class TestNavigationIdempotency:
    """Test navigation idempotency laws."""

    def test_repeated_navigation_idempotency(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that repeated navigation to same view is idempotent."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        # Load patient for consistent state
        load_patient(vgt_app)

        # Get navigation elements
        patient_loader = root.findChild(
            QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
        )
        clinical_data_button = root.findChild(
            QObject, "clinicalDataButton", Qt.FindChildOption.FindChildrenRecursively
        )
        table_model = vgt_app.bridge("tableModel")

        # Helper function to get source as string
        def get_source_string(loader):
            source = loader.property("source")
            return str(source) if source is not None else ""

        # Reset to clean state
        patient_loader.setProperty("source", "PatientInfo.qml")
        qtbot.wait(100)

        # First navigation to clinical data
        clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
        qtbot.waitUntil(lambda: "Table.qml" in get_source_string(patient_loader), timeout=300)

        # Capture state after first navigation
        first_source = get_source_string(patient_loader)
        first_has_data = table_model.hasData()
        first_row_count = table_model.rowCount()

        # Second navigation to clinical data (should be idempotent)
        clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
        qtbot.wait(200)

        # Verify idempotency - state should be identical
        second_source = get_source_string(patient_loader)
        second_has_data = table_model.hasData()
        second_row_count = table_model.rowCount()

        assert first_source == second_source, "Navigation source should be idempotent"
        assert first_has_data == second_has_data, "Data loading should be idempotent"
        assert first_row_count == second_row_count, "Row count should be idempotent"

        # Third navigation (stress test)
        clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
        qtbot.wait(100)

        # Verify still idempotent
        assert get_source_string(patient_loader) == first_source
        assert table_model.hasData() == first_has_data
        assert table_model.rowCount() == first_row_count

    def test_route_independence_same_destination(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that different routes to same destination yield identical state."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        load_patient(vgt_app)

        # Get navigation elements
        patient_loader = root.findChild(
            QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
        )
        patient_info_button = root.findChild(
            QObject, "patientInfoButton", Qt.FindChildOption.FindChildrenRecursively
        )
        clinical_data_button = root.findChild(
            QObject, "clinicalDataButton", Qt.FindChildOption.FindChildrenRecursively
        )
        table_model = vgt_app.bridge("tableModel")

        # Helper function to get source as string
        def get_source_string(loader):
            source = loader.property("source")
            return str(source) if source is not None else ""

        # Route A: Direct navigation to clinical data
        patient_loader.setProperty("source", "PatientInfo.qml")
        qtbot.wait(100)

        clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
        qtbot.waitUntil(lambda: "Table.qml" in get_source_string(patient_loader), timeout=300)

        # Capture state from Route A
        route_a_source = get_source_string(patient_loader)
        route_a_has_data = table_model.hasData()
        route_a_row_count = table_model.rowCount()

        # Route B: Multi-step navigation (PatientInfo → Clinical Data)
        patient_info_button.metaObject().invokeMethod(patient_info_button, "clicked")
        qtbot.waitUntil(lambda: "PatientInfo.qml" in get_source_string(patient_loader), timeout=300)

        clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
        qtbot.waitUntil(lambda: "Table.qml" in get_source_string(patient_loader), timeout=300)

        # Capture state from Route B
        route_b_source = get_source_string(patient_loader)
        route_b_has_data = table_model.hasData()
        route_b_row_count = table_model.rowCount()

        # Verify route independence - both routes should yield identical state
        assert route_a_source == route_b_source, "Different routes should yield same source"
        assert route_a_has_data == route_b_has_data, "Different routes should yield same data state"
        assert (
            route_a_row_count == route_b_row_count
        ), "Different routes should yield same row count"

    def test_rapid_navigation_stability(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that rapid repeated navigation clicks don't cause race conditions."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        load_patient(vgt_app)

        # Get navigation elements
        patient_loader = root.findChild(
            QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
        )
        clinical_data_button = root.findChild(
            QObject, "clinicalDataButton", Qt.FindChildOption.FindChildrenRecursively
        )
        table_model = vgt_app.bridge("tableModel")

        # Helper function to get source as string
        def get_source_string(loader):
            source = loader.property("source")
            return str(source) if source is not None else ""

        # Reset to clean state
        patient_loader.setProperty("source", "PatientInfo.qml")
        qtbot.wait(100)

        # Rapid-fire navigation clicks (stress test)
        for _ in range(10):
            clinical_data_button.metaObject().invokeMethod(clinical_data_button, "clicked")
            qtbot.wait(10)  # Very short delay

        # Wait until the table model has data rows
        qtbot.waitUntil(lambda: table_model.rowCount() > 0, timeout=300)

        # Verify final navigation succeeded
        final_source = get_source_string(patient_loader)
        assert "Table.qml" in final_source, "Should end up on Table.qml despite rapid clicks"
        # Explicitly load clinical data into the model
        table_model.load_resource("data/clinical_data")
        qtbot.waitUntil(lambda: table_model.rowCount() > 0, timeout=300)
        # Verify model has data
        assert table_model.hasData(), "Should have data despite rapid clicks"
        assert table_model.rowCount() > 0, "Should have rows despite rapid clicks"

    def test_resource_loading_idempotency(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that resource loading is idempotent at the model level."""
        table_model = vgt_app.bridge("tableModel")

        assert table_model is not None, "Table model should be available"
        assert isinstance(table_model, models.TableModel), "Should be TableModel instance"

        # Clear any existing data
        table_model.load({})
        assert not table_model.hasData(), "Should start with no data"

        # First resource load
        table_model.load_resource("data/clinical_data")
        qtbot.waitUntil(lambda: table_model.hasData(), timeout=300)
        first_has_data = table_model.hasData()
        first_row_count = table_model.rowCount()

        # Second resource load (should be idempotent)
        table_model.load_resource("data/clinical_data")
        qtbot.wait(100)
        second_has_data = table_model.hasData()
        second_row_count = table_model.rowCount()

        # Third resource load
        table_model.load_resource("data/clinical_data")
        qtbot.wait(100)
        third_has_data = table_model.hasData()
        third_row_count = table_model.rowCount()

        # Verify idempotency of data presence and row counts
        assert first_has_data == second_has_data == third_has_data, "hasData should be idempotent"
        assert (
            first_row_count == second_row_count == third_row_count
        ), "Row count should be idempotent"
        # Ensure we actually loaded rows
        assert first_row_count > 0, "Should actually load data"

    def test_navigation_commutativity_where_applicable(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test commutativity: some navigation sequences should be order-independent."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        patient_data_model = vgt_app.bridge("patientDataModel")
        table_model = vgt_app.bridge("tableModel")

        # Reset to clean state
        patient_data_model.reset()
        table_model.load({})

        # Sequence A: Load patient then load clinical data
        load_patient(vgt_app)
        table_model.load_resource("data/clinical_data")

        state_a_patient_loaded = patient_data_model.is_loaded
        state_a_table_has_data = table_model.hasData()

        # Reset and try Sequence B: Load clinical data then load patient
        patient_data_model.reset()
        table_model.load({})

        table_model.load_resource("data/clinical_data")
        load_patient(vgt_app)

        state_b_patient_loaded = patient_data_model.is_loaded
        state_b_table_has_data = table_model.hasData()

        # Verify commutativity (where order shouldn't matter)
        assert (
            state_a_patient_loaded == state_b_patient_loaded
        ), "Patient loading should be commutative"
        assert (
            state_a_table_has_data == state_b_table_has_data
        ), "Table loading should be commutative"

    def test_state_consistency_across_navigation(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that application state remains consistent during navigation."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        load_patient(vgt_app)

        patient_data_model = vgt_app.bridge("patientDataModel")

        # Capture initial state
        initial_patient_loaded = patient_data_model.is_loaded

        # Navigate through multiple views
        patient_loader = root.findChild(
            QQuickItem, "patientLoader", Qt.FindChildOption.FindChildrenRecursively
        )

        # Helper function to get source as string
        def get_source_string(loader):
            source = loader.property("source")
            return str(source) if source is not None else ""

        buttons = [
            ("patientInfoButton", "PatientInfo.qml"),
            ("clinicalDataButton", "Table.qml"),
            ("patientInfoButton", "PatientInfo.qml"),
            ("clinicalDataButton", "Table.qml"),
        ]

        for button_name, expected_qml in buttons:
            button = root.findChild(
                QObject, button_name, Qt.FindChildOption.FindChildrenRecursively
            )
            button.metaObject().invokeMethod(button, "clicked")
            qtbot.wait(100)

            # Verify patient state consistency throughout navigation
            assert (
                patient_data_model.is_loaded == initial_patient_loaded
            ), f"Patient state should persist during navigation to {expected_qml}"

            # Verify navigation worked
            current_source = get_source_string(patient_loader)
            assert expected_qml in current_source, f"Should navigate to {expected_qml}"
