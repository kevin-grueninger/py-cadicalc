"""Test configuration and fixtures for the entire test suite.

This module provides common fixtures and configuration for all tests.
"""

import sys
from collections.abc import Generator
from pathlib import Path
from typing import Optional

import pytest

from cadicalc import file
from cadicalc.patient import Patient
from cadicalc.resource import ResourceManager

# =============================================================================
# Qt Application Management
# =============================================================================

try:
    import gc
    import platform

    from PySide6.QtWidgets import QApplication

    @pytest.fixture(scope="session", autouse=True)
    def qt_session_app():
        """Ensure a single QApplication instance for the entire test session.

        This prevents Qt application conflicts between different test modules
        that use Qt/QML functionality.
        """
        app = QApplication.instance()
        if app is None:
            app = QApplication([])

        yield app

        # Cleanup at end of session - avoid access violations on Windows
        try:
            app.closeAllWindows()
            # Skip forced garbage collection on Windows to prevent access violations
            if platform.system() != "Windows":
                import gc

                gc.collect()
        except Exception as e:
            import logging

            logging.warning(f"Error during Qt session cleanup: {e}")

    @pytest.fixture(scope="session", autouse=True)
    def manage_gc_for_windows():
        """Manage garbage collection for Windows to prevent Qt access violations."""
        if platform.system() == "Windows":
            # Disable automatic garbage collection during tests
            gc.disable()
            yield
            # Re-enable but don't force collection
            gc.enable()
        else:
            yield

    @pytest.fixture(autouse=True)
    def patch_qtbot_for_windows(monkeypatch):
        """Patch qtbot operations on Windows to prevent access violations."""
        if platform.system() == "Windows":
            try:
                import pytestqt.qtbot

                # Store original methods
                original_wait = pytestqt.qtbot.QtBot.wait
                original_wait_until = pytestqt.qtbot.QtBot.waitUntil

                def safe_wait(self, ms):
                    """Safe replacement for qtbot.wait() on Windows."""
                    try:
                        # Use simple time.sleep instead of Qt event processing
                        import time

                        time.sleep(ms / 1000.0)
                    except Exception:
                        pass

                def safe_wait_until(self, callback, timeout=5000):
                    """Safe replacement for qtbot.waitUntil() on Windows."""
                    import time

                    start_time = time.time()
                    timeout_seconds = timeout / 1000.0

                    while time.time() - start_time < timeout_seconds:
                        try:
                            if callback():
                                return True
                            time.sleep(0.01)  # 10ms polling
                        except Exception:
                            break
                    return False

                # Apply patches
                monkeypatch.setattr(pytestqt.qtbot.QtBot, "wait", safe_wait)
                monkeypatch.setattr(pytestqt.qtbot.QtBot, "waitUntil", safe_wait_until)

            except ImportError:
                pass  # pytest-qt not available

        yield

except ImportError:
    # PySide6 not available
    @pytest.fixture(scope="session", autouse=True)
    def qt_session_app():
        """Dummy Qt app fixture when PySide6 is not available."""
        yield None

# =============================================================================
# VGT Test Fixtures Import
# =============================================================================

# Import VGT fixtures - they need to be available at the package level
try:
    # Add the tests directory to sys.path to enable absolute imports
    tests_dir = Path(__file__).parent
    if str(tests_dir) not in sys.path:
        sys.path.insert(0, str(tests_dir))

    # Now import using absolute import
    import vgt.fixtures.shared_fixtures as vgt_fixtures

    # Make the fixtures available at module level
    vgt_app = vgt_fixtures.vgt_app
    vgt_config = vgt_fixtures.vgt_config
    vgt_capture_logs = vgt_fixtures.vgt_capture_logs
    load_patient = vgt_fixtures.load_patient
    loaded_table_model = vgt_fixtures.loaded_table_model

except (ImportError, ModuleNotFoundError) as e:
    # VGT fixtures may not be available in all test environments
    import logging

    logging.warning(f"Could not import VGT fixtures: {e}")

    # Define dummy fixtures to prevent test errors
    @pytest.fixture
    def vgt_app():
        """Dummy VGT app fixture."""
        pytest.skip("VGT fixtures not available")

    @pytest.fixture
    def vgt_config():
        """Dummy VGT config fixture."""
        pytest.skip("VGT fixtures not available")

    @pytest.fixture
    def vgt_capture_logs():
        """Dummy VGT capture logs fixture."""
        pytest.skip("VGT fixtures not available")

    @pytest.fixture
    def load_patient():
        """Dummy load patient fixture."""
        pytest.skip("VGT fixtures not available")

    @pytest.fixture
    def loaded_table_model():
        """Dummy loaded table model fixture."""
        pytest.skip("VGT fixtures not available")


# =============================================================================
# Global Test Configuration
# =============================================================================


def pytest_configure(config):  # type: ignore[misc]
    """Configure test environment."""
    config.addinivalue_line(
        "markers", "gui: mark test as GUI-related to preserve ResourceManager state"
    )


def pytest_collection_modifyitems(config, items):  # type: ignore[misc]
    """Mark VGT tests with 'gui' marker."""
    for item in items:
        if "vgt" in str(item.fspath):
            item.add_marker(pytest.mark.gui)


# =============================================================================
# Resource Management Fixtures
# =============================================================================


@pytest.fixture(autouse=True)
def reset_resource_manager(request) -> Generator[None, None, None]:
    """Reset the global ResourceManager singleton before and after each test."""
    # Do not reset for GUI/VGT tests that rely on shared ResourceManager
    if hasattr(request, "node") and request.node.get_closest_marker("gui"):
        yield
        return
    ResourceManager._instance = None
    yield
    ResourceManager._instance = None


# =============================================================================
# Integration Test Fixtures
# =============================================================================


@pytest.fixture
def patient_data() -> Optional[Patient]:
    """Load a sample patient from the project root parameters.toml for integration tests."""
    toml_path = Path(__file__).parents[1] / "parameters.toml"
    return file.import_patient_data(toml_path)


@pytest.fixture
def temp_save_file(tmp_path: Path) -> Path:
    """Provide a temporary file path for saving patient data."""
    return tmp_path / "test_patient.zip"


@pytest.fixture
def cli_runner():
    """Provide a CLI runner for testing command-line entrypoints."""
    try:
        from click.testing import CliRunner

        runner = CliRunner()
        return lambda args: runner.invoke(None, args)  # CLI entrypoint TBD
    except ImportError:
        pytest.skip("Click or CLI entrypoint not available")


# =============================================================================
# Score Test Fixtures
# =============================================================================

# Test configuration
TEST_DATA_DIR = Path(__file__).parent / "score" / "test_data"
SCORE_FILES_DIR = TEST_DATA_DIR / "score_files"


@pytest.fixture(scope="session")
def test_data_dir() -> Path:
    """Provide test data directory."""
    return TEST_DATA_DIR


@pytest.fixture(scope="session")
def score_files_dir() -> Path:
    """Provide score files directory."""
    return SCORE_FILES_DIR


@pytest.fixture(autouse=True)
def setup_test_data() -> None:
    """Setup test data directories."""
    TEST_DATA_DIR.mkdir(exist_ok=True)
    SCORE_FILES_DIR.mkdir(exist_ok=True)

    # Create sample score files for testing
    sample_chads_vasc = """# CHA2DS2-VASc Score
# Description: Stroke risk assessment in atrial fibrillation
# Version: 1.0
# Author: Clinical Team
# Reference: https://doi.org/10.1378/chest.09-1584

# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# sex: int                         # Sex (0 = Male, 1 = Female)
# congestive_heart_failure: bool   # Congestive heart failure
# arterial_hypertension: bool      # Hypertension
# diabetes_mellitus: bool          # Diabetes mellitus
# stroke: bool                     # Stroke/TIA/Thromboembolism history
# vascular_disease: bool           # Vascular disease

# Individual risk factor scoring rules
chf_score: congestive_heart_failure
hypertension_score: arterial_hypertension
age_75_plus_score: age >= 75
diabetes_score: diabetes_mellitus
stroke_score: stroke * 2
vascular_disease_score: vascular_disease
age_65_to_74_score: age >= 65 and age < 75
female_score: sex == 1

# Total CHA2DS2-VASc score calculation
total_score: (chf_score + hypertension_score + age_75_plus_score + diabetes_score +
              stroke_score + vascular_disease_score + age_65_to_74_score + female_score)

# Risk stratification
low_risk: total_score == 0
intermediate_risk: total_score == 1
high_risk: total_score >= 2
"""

    sample_has_bled = """# HAS-BLED Score
# Description: Bleeding risk assessment in atrial fibrillation
# Version: 1.0
# Author: Clinical Team
# Reference: https://doi.org/10.1378/chest.09-1584

# PARAMETERS USED IN THIS SCORE:
# arterial_hypertension: bool      # Hypertension
# renal_disease: bool              # Renal disease
# liver_disease: bool              # Liver disease
# stroke: bool                     # Stroke history
# bleeding_predisposition: bool    # Bleeding predisposition
# labile_inr: bool                 # Labile INR
# elderly: bool                    # Age > 65
# drugs: bool                      # Drugs predisposing to bleeding
# alcohol: bool                    # Alcohol use

# Individual HAS-BLED components
hypertension_score: arterial_hypertension
abnormal_renal_function: renal_disease
abnormal_liver_function: liver_disease
stroke_score: stroke
bleeding_history: bleeding_predisposition
labile_inr_score: labile_inr
elderly_score: elderly
drugs_score: drugs
alcohol_score: alcohol

# Total HAS-BLED score
total_score: (hypertension_score + abnormal_renal_function + abnormal_liver_function +
              stroke_score + bleeding_history + labile_inr_score + elderly_score +
              drugs_score + alcohol_score)

# Risk interpretation
low_bleeding_risk: total_score <= 2
high_bleeding_risk: total_score >= 3
"""

    # Write sample files
    (SCORE_FILES_DIR / "chads_vasc_sample.txt").write_text(sample_chads_vasc)
    (SCORE_FILES_DIR / "has_bled_sample.txt").write_text(sample_has_bled)

    # Create invalid score file for testing
    invalid_score = """# Invalid Score
# This has syntax errors
invalid_rule without colon
another_invalid_rule: (missing closing parenthesis
"""
    (SCORE_FILES_DIR / "invalid_score.txt").write_text(invalid_score)


# =============================================================================
# VGT Test Fixtures Import
# =============================================================================

# Import VGT fixtures - they need to be available at the package level
try:
    from tests.vgt.fixtures.shared_fixtures import (  # noqa: F401
        load_patient,
        loaded_table_model,
        vgt_app,
        vgt_capture_logs,
        vgt_config,
    )
except ImportError:
    # VGT fixtures may not be available in all test environments
    pass
