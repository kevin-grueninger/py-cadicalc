"""Tests for the new SaveFile system architecture.

This module contains tests specifically for the new file system implementation,
including:
- SaveFile class functionality
- SaveFileManager operations
- Metadata handling and versioning
- ZIP file structure and organization
- Error handling
"""

import tempfile
import zipfile
from pathlib import Path
from typing import Generator

import pytest

from cadicalc import config
from cadicalc.file import (
    ChangeType,
    SaveFile,
    SaveFileManager,
    save_patient_data_advanced,
)
from cadicalc.patient import (
    BloodPressure,
    Patient,
    Weight,
)


@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


@pytest.fixture
def minimal_patient() -> Patient:
    """Create a minimal patient for testing without complex dependencies."""
    return Patient.default_patient("Test Patient")


@pytest.fixture
def modified_patient(minimal_patient: Patient) -> Patient:
    """Create a modified version of the minimal patient for diff testing."""
    modified = Patient.default_patient("Modified Patient")
    # Copy over the existing parameters and then modify some
    modified.parameters = minimal_patient.parameters
    modified.parameters.weight = Weight(80)  # Changed from 75 to 80
    modified.parameters.bmi = 24.7  # Updated BMI
    modified.parameters.blood_pressure = BloodPressure(systolic=130, diastolic=85)  # Changed BP
    return modified


@pytest.fixture
def sample_config() -> config.Config:
    """Create a sample config for testing."""
    return config.Config(
        default_save_path="test_saves",
        autosave_interval=60,
        autosave=True,
        verbose=False,
        debug=True,
        logging=True,
        log_path="test_logs",
        log_level=config.LoggingLevel.DEBUG,
        log_file="test.log",
        parameters_template=None,
        language="en-gb",
    )


class TestSaveFileArchitecture:
    """Test the core SaveFile class functionality."""

    def test_savefile_creation(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test creating a new SaveFile."""
        save_path = temp_dir / "test_patient.zip"

        # Create SaveFile
        save_file = SaveFile(save_path)
        save_file.patient_data = minimal_patient
        save_file.config_data = config.Config()

        # Save the file
        error = save_file.save()
        assert error is None, "Save should succeed"
        assert save_path.exists(), "Save file should be created"
        assert save_path.suffix == ".zip", "Should be a ZIP file"

    def test_savefile_load_and_validate(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test loading and validating a SaveFile."""
        save_path = temp_dir / "test_patient.zip"

        # Save patient using new system
        error = save_patient_data_advanced(minimal_patient, save_path)
        assert error is None, "Save should succeed"

        # Load using SaveFile
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None, "Load should succeed"

        # Validate patient data
        assert save_file.patient_data is not None
        assert save_file.patient_data.name == minimal_patient.name
        assert save_file.patient_data.parameters.height == minimal_patient.parameters.height

    def test_metadata_persistence(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test that metadata is properly saved and loaded."""
        save_path = temp_dir / "test_patient.zip"

        # Save with metadata
        error = save_patient_data_advanced(minimal_patient, save_path)
        assert error is None

        # Load and check metadata (note: meta_data not metadata)
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        assert load_error is None

        assert save_file.meta_data is not None
        assert save_file.meta_data.version is not None
        assert save_file.meta_data.creation_date is not None
        assert save_file.meta_data.last_updated is not None

    def test_zip_structure_validation(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test that the ZIP file has the expected structure."""
        save_path = temp_dir / "test_patient.zip"

        # Save patient
        error = save_patient_data_advanced(minimal_patient, save_path)
        assert error is None

        # Check ZIP structure (note: meta.json not metadata.json)
        with zipfile.ZipFile(save_path, "r") as zf:
            file_list = zf.namelist()

            # Required files
            assert "patient.toml" in file_list
            assert "meta.json" in file_list

            # Check file contents are valid
            with zf.open("patient.toml") as f:
                patient_content = f.read().decode("utf-8")
                assert "name" in patient_content
                assert minimal_patient.name in patient_content

            with zf.open("meta.json") as f:
                import json

                metadata_content = json.loads(f.read().decode("utf-8"))
                assert "version" in metadata_content
                assert "creation_date" in metadata_content


class TestSaveFileManager:
    """Test the SaveFileManager functionality."""

    def test_manager_load_from_file(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test SaveFileManager load operations."""
        save_path = temp_dir / "managed_patient.zip"

        # Save first
        error = save_patient_data_advanced(minimal_patient, save_path)
        assert error is None

        # Load using manager
        manager = SaveFileManager()
        loaded_patient = manager.load_from_file(save_path)
        assert loaded_patient is not None
        assert isinstance(loaded_patient, Patient)
        assert loaded_patient.name == minimal_patient.name

    def test_manager_save_to_file(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test SaveFileManager save operations."""
        save_path = temp_dir / "managed_save.zip"

        manager = SaveFileManager()
        error = manager.save_to_file(minimal_patient, save_path, file_format="zip")
        assert error is None
        assert save_path.exists()

        # Verify it can be loaded back
        loaded_patient = manager.load_from_file(save_path)
        assert loaded_patient is not None
        assert isinstance(loaded_patient, Patient)

    def test_manager_tracks_state(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test that SaveFileManager tracks current state."""
        save_path = temp_dir / "tracked_patient.zip"

        manager = SaveFileManager()
        error = manager.save_to_file(minimal_patient, save_path, file_format="zip")
        assert error is None

        # Manager should track current patient
        assert manager.current_patient is not None
        assert manager.last_save_path == save_path


class TestChangeTracking:
    """Test change tracking functionality."""

    def test_change_types_defined(self) -> None:
        """Test that change types are properly defined."""
        # Test all change types are available (note: ADD not ADDED)
        assert ChangeType.ADD is not None
        assert ChangeType.REMOVE is not None
        assert ChangeType.UPDATE is not None

    def test_diff_tracking_basic(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test basic diff tracking functionality."""
        save_path = temp_dir / "diff_test.zip"

        # Save initial patient
        save_file = SaveFile(save_path)
        save_file.patient_data = minimal_patient
        error = save_file.save()
        assert error is None

        # Verify diff list is accessible
        assert hasattr(save_file, "data_diff")
        assert isinstance(save_file.data_diff, list)


class TestResourceInclusion:
    """Test resource and config file inclusion in save files."""

    def test_config_inclusion(
        self, temp_dir: Path, minimal_patient: Patient, sample_config: config.Config
    ) -> None:
        """Test that config files are included in save files."""
        save_path = temp_dir / "patient_with_config.zip"

        # Save with custom config
        save_file = SaveFile(save_path)
        save_file.patient_data = minimal_patient
        save_file.config_data = sample_config

        error = save_file.save()
        assert error is None

        # Check config is in ZIP
        with zipfile.ZipFile(save_path, "r") as zf:
            assert "config.toml" in zf.namelist()

            with zf.open("config.toml") as f:
                config_content = f.read().decode("utf-8")
                assert sample_config.language.value in config_content


class TestErrorHandling:
    """Test error handling and edge cases."""

    def test_invalid_zip_file(self, temp_dir: Path) -> None:
        """Test handling of invalid ZIP files."""
        invalid_path = temp_dir / "invalid.zip"

        # Create invalid ZIP file
        with open(invalid_path, "w") as f:
            f.write("not a zip file")

        save_file = SaveFile(invalid_path)
        error = save_file.load()
        assert error is not None
        assert isinstance(error, OSError)

    def test_missing_required_files(self, temp_dir: Path) -> None:
        """Test handling of ZIP files missing required files."""
        save_path = temp_dir / "incomplete.zip"

        # Create ZIP with missing patient.toml
        with zipfile.ZipFile(save_path, "w") as zf:
            zf.writestr(
                "meta.json",
                '{"version": "1.0.0", "creation_date": "2023-01-01T00:00:00", "last_updated": "2023-01-01T00:00:00"}',
            )

        save_file = SaveFile(save_path)
        error = save_file.load()
        assert error is not None
        assert isinstance(error, OSError)

    def test_corrupted_toml_content(self, temp_dir: Path) -> None:
        """Test handling of corrupted TOML content."""
        save_path = temp_dir / "corrupted.zip"

        # Create ZIP with invalid TOML
        with zipfile.ZipFile(save_path, "w") as zf:
            zf.writestr("patient.toml", "invalid toml content [[[")
            zf.writestr(
                "meta.json",
                '{"version": "1.0.0", "creation_date": "2023-01-01T00:00:00", "last_updated": "2023-01-01T00:00:00"}',
            )

        save_file = SaveFile(save_path)
        error = save_file.load()
        assert error is not None
        assert isinstance(error, OSError)


class TestPerformance:
    """Test performance characteristics of the new file system."""

    def test_large_patient_save_load(self, temp_dir: Path) -> None:
        """Test saving and loading larger patient data."""
        # Create patient with more complex data
        patient = Patient.default_patient("Large Test Patient")

        save_path = temp_dir / "large_patient.zip"

        # Save and measure basic performance
        import time

        start_time = time.time()
        error = save_patient_data_advanced(patient, save_path)
        save_time = time.time() - start_time

        assert error is None
        assert save_time < 5.0  # Should save in reasonable time

        # Load and measure performance
        start_time = time.time()
        save_file = SaveFile(save_path)
        load_error = save_file.load()
        load_time = time.time() - start_time

        assert load_error is None
        assert load_time < 5.0  # Should load in reasonable time

    def test_multiple_saves_performance(self, temp_dir: Path, minimal_patient: Patient) -> None:
        """Test performance of multiple save operations."""
        import time

        save_times = []
        for i in range(5):
            save_path = temp_dir / f"patient_{i}.zip"

            start_time = time.time()
            error = save_patient_data_advanced(minimal_patient, save_path)
            save_time = time.time() - start_time

            assert error is None
            save_times.append(save_time)

        # All saves should complete in reasonable time
        assert all(t < 2.0 for t in save_times)

        # Performance should be consistent (no memory leaks)
        avg_time = sum(save_times) / len(save_times)
        assert all(abs(t - avg_time) < 2 * avg_time for t in save_times)  # Within 200% of average
