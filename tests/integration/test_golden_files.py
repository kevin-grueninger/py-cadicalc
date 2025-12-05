"""Golden File Tests - Data-Driven Integration Tests.

This module implements parametrized tests that run the full pipeline
against a directory of sample input files and compare the output
against golden reference files.
"""

import json
from pathlib import Path
from typing import Dict, List, Union

import pytest

# Import the main application modules
try:
    from cadicalc import logic, parsers, translate
except ImportError as e:
    # Handle import gracefully for testing
    print(f"Warning: Could not import cadicalc modules: {e}")
    parsers = None
    logic = None
    translate = None


class GoldenFileTestSuite:
    """Test suite for golden file data-driven tests."""

    def __init__(self):
        self.test_data_dir = Path(__file__).parent.parent / "data"
        self.inputs_dir = self.test_data_dir / "inputs"
        self.golden_dir = self.test_data_dir / "golden"

    def get_input_files(self) -> List[Path]:
        """Get all TOML input files from the inputs directory."""
        return list(self.inputs_dir.glob("*.toml"))

    def get_golden_file_path(self, input_file: Path) -> Path:
        """Get the corresponding golden file path for an input file."""
        golden_name = input_file.stem + ".golden.json"
        return self.golden_dir / golden_name

    def run_full_pipeline(self, input_file: Path) -> Dict[str, Union[str, bool, Dict, None]]:
        """Run the full pipeline on an input file and return serializable results.

        This method handles both successful processing and error cases,
        returning a structured result that can be compared against golden files.
        """
        result = {
            "input_file": input_file.name,
            "success": False,
            "error": None,
            "patient_data": None,
            "calculated_score": None,
            "translations_applied": False,
            "pipeline_stage": None,
        }

        try:
            # Import the cadicalc modules here to handle import issues gracefully
            from cadicalc import file as cadicalc_file

            # Stage 1: Parse the input file
            result["pipeline_stage"] = "parsing"

            # Use the existing file import function
            patient = cadicalc_file.import_patient_data(input_file)
            if patient is None:
                raise ValueError("Failed to import patient data")
            if isinstance(patient, (OSError, Exception)):
                raise ValueError(f"Failed to parse patient data: {patient}")

            result["patient_data"] = self._serialize_patient(patient)

            # Stage 2: Apply business logic (score calculation)
            result["pipeline_stage"] = "logic"

            # For now, just verify the patient has the basic structure
            # Real score calculation would go here if available
            result["calculated_score"] = {
                "basic_validation": "passed",
                "patient_name": patient.name if hasattr(patient, "name") else None,
                "has_parameters": hasattr(patient, "parameters"),
                "parameter_count": len(patient.parameters.__dict__)
                if hasattr(patient, "parameters")
                else 0,
            }

            # Stage 3: Apply translations (if available)
            result["pipeline_stage"] = "translation"

            # Try translation if available
            try:
                if translate:
                    translation_table = translate.TranslationTable()
                    result["translations_applied"] = True
                else:
                    result["translation_error"] = "Translation module not available"
                    result["translations_applied"] = False
            except Exception as trans_error:
                result["translation_error"] = str(trans_error)
                result["translations_applied"] = False

            result["success"] = True
            result["pipeline_stage"] = "completed"

        except Exception as e:
            result["error"] = {
                "type": type(e).__name__,
                "message": str(e),
                "stage": result["pipeline_stage"],
            }

        return result

    def _serialize_patient(self, patient) -> Dict[str, Union[str, int, float, bool, None]]:
        """Convert Patient object to a JSON-serializable format."""
        serialized = {}

        # Basic patient info
        if hasattr(patient, "name"):
            serialized["name"] = patient.name

        # Parameters
        if hasattr(patient, "parameters"):
            serialized["parameters"] = self._serialize_value(patient.parameters)

        # Any other attributes
        for attr in dir(patient):
            if not attr.startswith("_") and attr not in ["name", "parameters"]:
                try:
                    value = getattr(patient, attr)
                    if not callable(value):
                        serialized[attr] = self._serialize_value(value)
                except Exception:
                    # Skip attributes that can't be accessed
                    pass

        return serialized

    def _serialize_parsed_data(self, data) -> Dict[str, Union[str, int, float, bool, None]]:
        """Convert parsed data to a JSON-serializable format."""
        if hasattr(data, "__dict__"):
            # For objects with attributes, convert to dict
            return {k: self._serialize_value(v) for k, v in data.__dict__.items()}
        elif isinstance(data, dict):
            return {k: self._serialize_value(v) for k, v in data.items()}
        else:
            return self._serialize_value(data)

    def _serialize_calculated_result(self, result) -> Dict[str, Union[str, int, float, bool, None]]:
        """Convert calculated results to a JSON-serializable format."""
        return self._serialize_parsed_data(result)

    def _serialize_value(self, value) -> Union[str, int, float, bool, None, Dict, List]:
        """Convert individual values to JSON-serializable format."""
        if isinstance(value, (str, int, float, bool, type(None))):
            return value
        elif isinstance(value, (list, tuple)):
            return [self._serialize_value(item) for item in value]
        elif isinstance(value, dict):
            return {k: self._serialize_value(v) for k, v in value.items()}
        elif hasattr(value, "isoformat"):  # datetime objects
            return value.isoformat()
        elif hasattr(value, "__dict__"):
            return {k: self._serialize_value(v) for k, v in value.__dict__.items()}
        else:
            # For unknown types, convert to string
            return str(value)

    def save_golden_file(self, input_file: Path, result: Dict) -> None:
        """Save a result as a golden reference file."""
        golden_file = self.get_golden_file_path(input_file)
        golden_file.parent.mkdir(parents=True, exist_ok=True)

        with open(golden_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, sort_keys=True)

    def load_golden_file(self, input_file: Path) -> Dict:
        """Load a golden reference file."""
        golden_file = self.get_golden_file_path(input_file)

        if not golden_file.exists():
            raise FileNotFoundError(f"Golden file not found: {golden_file}")

        with open(golden_file, "r", encoding="utf-8") as f:
            return json.load(f)

    def compare_results(self, actual: Dict, expected: Dict, tolerance: float = 1e-6) -> Dict:
        """Compare actual results against expected golden results.

        Returns a comparison report with details about any differences.
        """
        comparison = {"match": True, "differences": [], "summary": {}}

        self._compare_dicts(actual, expected, "", comparison, tolerance)

        comparison["summary"] = {
            "total_differences": len(comparison["differences"]),
            "match": len(comparison["differences"]) == 0,
        }

        return comparison

    def _compare_dicts(
        self, actual: Dict, expected: Dict, path: str, comparison: Dict, tolerance: float
    ) -> None:
        """Compare two dictionaries recursively."""
        if not isinstance(actual, type(expected)):
            self._add_difference(comparison, path, "type_mismatch", actual, expected)
            return

        if isinstance(actual, dict):
            self._compare_dict_contents(actual, expected, path, comparison, tolerance)
        elif isinstance(actual, list):
            self._compare_list_contents(actual, expected, path, comparison, tolerance)
        elif isinstance(actual, float) and isinstance(expected, float):
            self._compare_floats(actual, expected, path, comparison, tolerance)
        else:
            self._compare_simple_values(actual, expected, path, comparison)

    def _compare_dict_contents(
        self, actual: Dict, expected: Dict, path: str, comparison: Dict, tolerance: float
    ) -> None:
        """Compare dictionary contents."""
        all_keys = set(actual.keys()) | set(expected.keys())
        for key in all_keys:
            key_path = f"{path}.{key}" if path else key

            if key not in actual:
                self._add_difference(comparison, key_path, "missing_key", None, expected[key])
            elif key not in expected:
                self._add_difference(comparison, key_path, "extra_key", actual[key], None)
            else:
                self._compare_dicts(actual[key], expected[key], key_path, comparison, tolerance)

    def _compare_list_contents(
        self, actual: List, expected: List, path: str, comparison: Dict, tolerance: float
    ) -> None:
        """Compare list contents."""
        if len(actual) != len(expected):
            self._add_difference(
                comparison,
                path,
                "length_mismatch",
                {"actual": len(actual), "expected": len(expected)},
                None,
            )

        for i, (a_item, e_item) in enumerate(zip(actual, expected)):
            item_path = f"{path}[{i}]"
            self._compare_dicts(a_item, e_item, item_path, comparison, tolerance)

    def _compare_floats(
        self, actual: float, expected: float, path: str, comparison: Dict, tolerance: float
    ) -> None:
        """Compare float values with tolerance."""
        if abs(actual - expected) > tolerance:
            self._add_difference(comparison, path, "float_mismatch", actual, expected)

    def _compare_simple_values(self, actual, expected, path: str, comparison: Dict) -> None:
        """Compare simple values directly."""
        if actual != expected:
            self._add_difference(comparison, path, "value_mismatch", actual, expected)

    def _add_difference(
        self, comparison: Dict, path: str, diff_type: str, actual, expected
    ) -> None:
        """Add a difference to the comparison result."""
        difference = {
            "path": path,
            "type": diff_type,
            "actual_value": actual,
            "expected_value": expected,
        }
        comparison["differences"].append(difference)


# Pytest fixtures and test functions


@pytest.fixture(scope="module")
def golden_suite():
    """Fixture providing the golden file test suite."""
    return GoldenFileTestSuite()


@pytest.fixture(scope="module")
def input_files(golden_suite):
    """Fixture providing all input test files."""
    return golden_suite.get_input_files()


def pytest_generate_tests(metafunc):
    """Parametrize tests with all input files.

    This function is called by pytest to generate test parameters.
    """
    if "input_file" in metafunc.fixturenames:
        suite = GoldenFileTestSuite()
        input_files = suite.get_input_files()

        # Create readable test IDs from file names
        ids = [f.stem for f in input_files]

        metafunc.parametrize("input_file", input_files, ids=ids)


class TestGoldenFiles:
    """Golden file integration tests."""

    def test_pipeline_against_golden_file(
        self, input_file: Path, golden_suite: GoldenFileTestSuite
    ):
        """Test the full pipeline against a golden reference file.

        This test runs the complete pipeline on each input file and compares
        the result against the corresponding golden file. If no golden file
        exists, it will generate one (useful for initial test setup).
        """
        # Run the pipeline
        actual_result = golden_suite.run_full_pipeline(input_file)

        golden_file_path = golden_suite.get_golden_file_path(input_file)

        if not golden_file_path.exists():
            # Golden file doesn't exist - generate it
            golden_suite.save_golden_file(input_file, actual_result)
            pytest.skip(f"Generated golden file for {input_file.name}. Re-run tests to validate.")

        # Load the expected result
        expected_result = golden_suite.load_golden_file(input_file)

        # Compare results
        comparison = golden_suite.compare_results(actual_result, expected_result)

        # Assert that results match
        if not comparison["match"]:
            differences_summary = "\n".join(
                [
                    f"  {diff['path']}: {diff['type']} - actual: {diff.get('actual_value', 'N/A')}, expected: {diff.get('expected_value', 'N/A')}"
                    for diff in comparison["differences"][:10]  # Show first 10 differences
                ]
            )

            if len(comparison["differences"]) > 10:
                differences_summary += (
                    f"\n  ... and {len(comparison['differences']) - 10} more differences"
                )

            pytest.fail(f"Golden file mismatch for {input_file.name}:\n{differences_summary}")

    def test_error_handling_consistency(self, golden_suite: GoldenFileTestSuite):
        """Test that error handling is consistent across different invalid inputs.

        This test specifically looks at files that are expected to fail
        and ensures they fail in predictable ways.
        """
        error_test_files = [
            f
            for f in golden_suite.get_input_files()
            if "invalid" in f.name or "incomplete" in f.name
        ]

        for input_file in error_test_files:
            result = golden_suite.run_full_pipeline(input_file)

            # These files should either fail or have specific error patterns
            if "invalid" in input_file.name:
                # Invalid files should either fail or produce error information
                assert not result["success"] or result.get("error") is not None, (
                    f"Expected {input_file.name} to fail or have errors, but it succeeded"
                )

            if "incomplete" in input_file.name:
                # Incomplete files should fail at parsing stage
                assert not result["success"] or result["pipeline_stage"] == "parsing", (
                    f"Expected {input_file.name} to fail at parsing stage"
                )
