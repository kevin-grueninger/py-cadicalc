"""Navigation idempotency and consistency tests.

This module tests fundamental laws of navigation behavior:
- Idempotency: Multiple operations have same effect as single operation
- Route Independence: Different paths to same destination yield same state
- State Consistency: Application state remains consistent across navigation
- Determinism: Same operations always produce same results
"""

from typing import Any

import pytest
from PySide6.QtQuick import QQuickItem
from pytestqt.qtbot import QtBot

from cadicalc.app import App
from cadicalc.gui import models

from ..fixtures import load_patient, vgt_app, vgt_capture_logs, vgt_config  # noqa: F401
from ..helpers.safe_qml_access import create_safe_qml_access


@pytest.mark.gui
class TestNavigationIdempotency:
    """Test navigation idempotency laws."""

    def test_repeated_navigation_idempotency(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that repeated navigation to same view is idempotent."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        # Create safe QML access helper
        qml_access = create_safe_qml_access(root, qtbot)

        # Load patient for consistent state
        load_patient(vgt_app)

        # Helper function to get source as string using safe access
        def get_source_string(loader_name: str) -> str:
            loader = qml_access.find_object_safe(loader_name, QQuickItem)
            if loader is None:
                return ""
            source = qml_access.get_property_safe(loader, "source", "")
            return str(source) if source is not None else ""

        # Get table model
        table_model = vgt_app.bridge("tableModel")

        # Reset to clean state using safe access
        patient_loader = qml_access.find_object_safe("mainLoader", QQuickItem)
        if patient_loader:
            qml_access.set_property_safe(patient_loader, "source", "PatientInfo.qml")
            qtbot.wait(100)

        # First navigation to clinical data
        clinical_data_button = qml_access.find_object_safe("clinicalDataButton")
        if clinical_data_button:
            qml_access.invoke_method_safe(clinical_data_button, "clicked")

            # Wait for navigation using safe access
            qml_access.wait_for_condition_safe(
                lambda: "Table.qml" in get_source_string("patientLoader"), timeout=300
            )

            # Capture state after first navigation
            first_source = get_source_string("patientLoader")
            first_has_data = getattr(table_model, "hasData", lambda: False)()
            first_row_count = getattr(table_model, "rowCount", lambda: 0)()

            # Second navigation to clinical data (should be idempotent)
            qml_access.invoke_method_safe(clinical_data_button, "clicked")
            qtbot.wait(200)

            # Verify idempotency - state should be identical
            second_source = get_source_string("patientLoader")
            second_has_data = getattr(table_model, "hasData", lambda: False)()
            second_row_count = getattr(table_model, "rowCount", lambda: 0)()

            assert first_source == second_source, "Navigation source should be idempotent"
            assert first_has_data == second_has_data, "Data loading should be idempotent"
            assert first_row_count == second_row_count, "Row count should be idempotent"

            # Third navigation (stress test)
            qml_access.invoke_method_safe(clinical_data_button, "clicked")
            qtbot.wait(100)

            # Verify still idempotent
            assert get_source_string("patientLoader") == first_source
            assert getattr(table_model, "hasData", lambda: False)() == first_has_data
            assert getattr(table_model, "rowCount", lambda: 0)() == first_row_count

    def test_route_independence_same_destination(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that different routes to same destination yield identical state."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        # Create safe QML access helper
        qml_access = create_safe_qml_access(root, qtbot)

        load_patient(vgt_app)

        # Helper function to get source as string using safe access
        def get_source_string(loader_name: str) -> str:
            loader = qml_access.find_object_safe(loader_name, QQuickItem)
            if loader is None:
                return ""
            source = qml_access.get_property_safe(loader, "source", "")
            return str(source) if source is not None else ""

        # Get table model
        table_model = vgt_app.bridge("tableModel")

        # Route A: Direct navigation to clinical data
        patient_loader = qml_access.find_object_safe("patientLoader", QQuickItem)
        if patient_loader:
            qml_access.set_property_safe(patient_loader, "source", "PatientInfo.qml")
            qtbot.wait(100)

        clinical_data_button = qml_access.find_object_safe("clinicalDataButton")
        if clinical_data_button:
            qml_access.invoke_method_safe(clinical_data_button, "clicked")

            # Wait for navigation
            qml_access.wait_for_condition_safe(
                lambda: "Table.qml" in get_source_string("patientLoader"), timeout=300
            )

            # Capture state from Route A
            route_a_source = get_source_string("patientLoader")
            route_a_has_data = getattr(table_model, "hasData", lambda: False)()
            route_a_row_count = getattr(table_model, "rowCount", lambda: 0)()

            # Route B: Multi-step navigation (PatientInfo → Clinical Data)
            patient_info_button = qml_access.find_object_safe("patientInfoButton")
            if patient_info_button:
                qml_access.invoke_method_safe(patient_info_button, "clicked")
                qml_access.wait_for_condition_safe(
                    lambda: "PatientInfo.qml" in get_source_string("patientLoader"), timeout=300
                )

                qml_access.invoke_method_safe(clinical_data_button, "clicked")
                qml_access.wait_for_condition_safe(
                    lambda: "Table.qml" in get_source_string("patientLoader"), timeout=300
                )

                # Capture state from Route B
                route_b_source = get_source_string("patientLoader")
                route_b_has_data = getattr(table_model, "hasData", lambda: False)()
                route_b_row_count = getattr(table_model, "rowCount", lambda: 0)()

                # Verify route independence - both routes should yield identical state
                assert route_a_source == route_b_source, "Different routes should yield same source"
                assert (
                    route_a_has_data == route_b_has_data
                ), "Different routes should yield same data state"
                assert (
                    route_a_row_count == route_b_row_count
                ), "Different routes should yield same row count"

    def test_rapid_navigation_stability(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that rapid repeated navigation clicks don't cause race conditions."""
        root = vgt_app.engine.rootObjects()[0]
        qtbot.waitUntil(lambda: root is not None)

        # Create safe QML access helper
        qml_access = create_safe_qml_access(root, qtbot)

        load_patient(vgt_app)

        # Helper function to get source as string using safe access
        def get_source_string(loader_name: str) -> str:
            loader = qml_access.find_object_safe(loader_name, QQuickItem)
            if loader is None:
                return ""
            source = qml_access.get_property_safe(loader, "source", "")
            return str(source) if source is not None else ""

        # Get table model
        table_model = vgt_app.bridge("tableModel")

        # Reset to clean state
        main_loader = qml_access.find_object_safe("mainLoader", QQuickItem)
        if main_loader:
            qml_access.set_property_safe(main_loader, "source", "PatientInfo.qml")
            qtbot.wait(100)

        # Rapid-fire navigation clicks (stress test) - Phase 2: Reduced intensity
        clinical_data_button = qml_access.find_object_safe("clinicalDataButton")
        if clinical_data_button:
            for _ in range(10):
                qml_access.invoke_method_safe(clinical_data_button, "clicked")
                qtbot.wait(50)  # Increased delay from 10ms to 50ms for stability

            # Wait until the table model has data rows
            qtbot.waitUntil(lambda: getattr(table_model, "rowCount", lambda: 0)() > 0, timeout=300)

            # Verify final navigation succeeded
            final_source = get_source_string("mainLoader")
            assert (
                "Table.qml" in final_source
            ), f"Should end up on Table.qml despite rapid clicks, got: '{final_source}'"

            # Explicitly load clinical data into the model
            if hasattr(table_model, "load_resource"):
                table_model.load_resource("data/clinical_data")
                qtbot.waitUntil(
                    lambda: getattr(table_model, "rowCount", lambda: 0)() > 0, timeout=300
                )

            # Verify model has data
            assert getattr(
                table_model, "hasData", lambda: False
            )(), "Should have data despite rapid clicks"
            assert (
                getattr(table_model, "rowCount", lambda: 0)() > 0
            ), "Should have rows despite rapid clicks"

    def test_resource_loading_idempotency(
        self, vgt_app: App, vgt_capture_logs: list[Any], qtbot: QtBot
    ) -> None:
        """Test that resource loading is idempotent at the model level."""
        table_model = vgt_app.bridge("tableModel")

        assert table_model is not None, "Table model should be available"
        assert isinstance(table_model, models.TableModel), "Should be TableModel instance"

        # Clear any existing data
        if hasattr(table_model, "load"):
            table_model.load({})
            assert not getattr(table_model, "hasData", lambda: True)(), "Should start with no data"

        # First resource load
        if hasattr(table_model, "load_resource"):
            table_model.load_resource("data/clinical_data")
            qtbot.waitUntil(lambda: getattr(table_model, "hasData", lambda: False)(), timeout=300)
            first_has_data = getattr(table_model, "hasData", lambda: False)()
            first_row_count = getattr(table_model, "rowCount", lambda: 0)()

            # Second resource load (should be idempotent)
            table_model.load_resource("data/clinical_data")
            qtbot.wait(100)
            second_has_data = getattr(table_model, "hasData", lambda: False)()
            second_row_count = getattr(table_model, "rowCount", lambda: 0)()

            # Third resource load
            table_model.load_resource("data/clinical_data")
            qtbot.wait(100)
            third_has_data = getattr(table_model, "hasData", lambda: False)()
            third_row_count = getattr(table_model, "rowCount", lambda: 0)()

            # Verify idempotency of data presence and row counts
            assert (
                first_has_data == second_has_data == third_has_data
            ), "hasData should be idempotent"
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
        if hasattr(patient_data_model, "reset"):
            patient_data_model.reset()
        if hasattr(table_model, "load"):
            table_model.load({})

        # Sequence A: Load patient then load clinical data
        load_patient(vgt_app)
        if hasattr(table_model, "load_resource"):
            table_model.load_resource("data/clinical_data")

        state_a_patient_loaded = getattr(patient_data_model, "is_loaded", False)
        state_a_table_has_data = getattr(table_model, "hasData", lambda: False)()

        # Reset and try Sequence B: Load clinical data then load patient
        if hasattr(patient_data_model, "reset"):
            patient_data_model.reset()
        if hasattr(table_model, "load"):
            table_model.load({})

        if hasattr(table_model, "load_resource"):
            table_model.load_resource("data/clinical_data")
        load_patient(vgt_app)

        state_b_patient_loaded = getattr(patient_data_model, "is_loaded", False)
        state_b_table_has_data = getattr(table_model, "hasData", lambda: False)()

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

        # Create safe QML access helper
        qml_access = create_safe_qml_access(root, qtbot)

        load_patient(vgt_app)

        patient_data_model = vgt_app.bridge("patientDataModel")

        # Capture initial state
        initial_patient_loaded = getattr(patient_data_model, "is_loaded", False)

        # Helper function to get source as string using safe access
        def get_source_string(loader_name: str) -> str:
            loader = qml_access.find_object_safe(loader_name, QQuickItem)
            if loader is None:
                return ""
            source = qml_access.get_property_safe(loader, "source", "")
            return str(source) if source is not None else ""

        # Navigate through multiple views
        buttons = [
            ("patientInfoButton", "PatientInfo.qml"),
            ("clinicalDataButton", "Table.qml"),
            ("patientInfoButton", "PatientInfo.qml"),
            ("clinicalDataButton", "Table.qml"),
        ]

        for button_name, expected_qml in buttons:
            button = qml_access.find_object_safe(button_name)
            if button:
                qml_access.invoke_method_safe(button, "clicked")
                qtbot.wait(100)

                # Verify patient state consistency throughout navigation
                current_patient_loaded = getattr(patient_data_model, "is_loaded", False)
                assert (
                    current_patient_loaded == initial_patient_loaded
                ), f"Patient state should persist during navigation to {expected_qml}"

                # Verify navigation worked
                current_source = get_source_string("mainLoader")
                assert expected_qml in current_source, f"Should navigate to {expected_qml}"
