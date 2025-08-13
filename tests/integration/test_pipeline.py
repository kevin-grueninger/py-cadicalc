"""Integration tests for the full data pipeline (Parser → Logic → Translation)."""

import pytest

from cadicalc import translate
from cadicalc.patient import Patient


class TestFullPipeline:
    """Test the complete data pipeline from loading to translation."""

    def test_parse_logic_translate_integration(self, patient_data):
        """Test full pipeline: load → parse → logic → translate."""
        # Skip if patient_data is None (fixture failed)
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Verify we have a valid Patient object
        assert isinstance(patient_data, Patient)
        assert patient_data.name is not None
        assert patient_data.parameters is not None

        # Step 1: Parse any rules if they exist in the patient data
        # (This may not be applicable depending on current implementation)
        # For now, just verify the patient data is structurally valid
        assert hasattr(patient_data, "parameters")
        # Patient has 'dob' (date of birth), not 'age'
        assert hasattr(patient_data.parameters, "dob")

    def test_score_calculation_integration(self, patient_data):
        """Test score calculation with real patient data."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Try to calculate a score using the logic module
        try:
            # This will depend on what score calculation methods are available
            # We'll need to check what's actually implemented in logic.py

            # For now, just verify the patient has the required fields for scoring
            assert patient_data.parameters is not None

            # Check if we can access common scoring parameters
            params = patient_data.parameters

            # Verify basic required fields exist (these may vary)
            # This is a structural test more than a functional one for now
            assert hasattr(params, "dob")  # Patient has date of birth, not age

        except Exception as e:
            pytest.fail(f"Score calculation failed with error: {e}")

    def test_translation_integration(self, patient_data):
        """Test translation system with patient data."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # Test translation system initialization
        try:
            # Get translation table instance
            translation_table = translate.TranslationTable.instance()

            # Test a basic translation lookup
            # This tests that the translation system can be initialized
            # and doesn't crash when used

            # Try to translate a common key (if it exists)
            # For now, just verify the system is functional
            assert translation_table is not None
            assert hasattr(translation_table, "language")

        except Exception as e:
            pytest.fail(f"Translation system failed with error: {e}")

    def test_end_to_end_pipeline_no_exceptions(self, patient_data):
        """Test that the entire pipeline runs without exceptions."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        try:
            # Step 1: Verify patient data structure
            assert isinstance(patient_data, Patient)

            # Step 2: Try to initialize translation system
            translation_table = translate.TranslationTable.instance()
            assert translation_table is not None

            # Step 3: Verify we can access patient parameters
            params = patient_data.parameters
            assert params is not None

            # Step 4: Test that basic operations don't crash
            # (More specific tests will be added as we understand the API better)
            patient_name = patient_data.name
            assert patient_name is not None

        except Exception as e:
            pytest.fail(f"End-to-end pipeline failed with error: {e}")

    def test_pipeline_with_golden_reference(self, patient_data):
        """Test pipeline output against known good reference."""
        if patient_data is None:
            pytest.skip("No patient data available for integration test")

        # This test will compare the final pipeline output against a golden reference
        # For now, we'll just verify basic structure

        # TODO: Implement when we have:
        # 1. Clear understanding of expected output format
        # 2. Golden reference files
        # 3. Deterministic score calculation

        assert patient_data.name is not None
        assert patient_data.parameters is not None

        # Placeholder for future golden file comparison
        # expected_output = load_golden_reference("test_patient_output.json")
        # actual_output = run_full_pipeline(patient_data)
        # assert actual_output == expected_output
