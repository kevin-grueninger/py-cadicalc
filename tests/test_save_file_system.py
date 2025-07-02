"""Comprehensive tests for the new SaveFile system.

This test suite covers:
- SaveFile class functionality (load, save, diff tracking)
- SaveFileManager class (state management, change tracking)
- File format detection and conversion
- Serialization/deserialization with TOML
- Resource and config file inclusion
- Error handling and edge cases
- Backward compatibility
- Integration with the application
"""

import json
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest

from cadicalc import config
from cadicalc.country import Region
from cadicalc.file import (
    ChangePath,
    Diff,
    MetaData,
    SaveFile,
    SaveFileManager,
    ZipPath,
    calculate_patient_diff,
    check_file_needs_migration,
    convert_legacy_to_savefile,
    detect_file_format,
    get_save_file_manager,
    import_patient_data,
    import_patient_data_advanced,
    load_patient_data_simple,
    migrate_legacy_file,
    save_patient_data,
    save_patient_data_advanced,
    save_patient_data_simple,
)
from cadicalc.patient import (
    AntiplateletTherapy,
    BloodPressure,
    Cholesterol,
    Dob,
    Height,
    Parameters,
    Patient,
    Sex,
    SmokingStatus,
    Weight,
)
from cadicalc.patient.medical_data.demographics import Date
from cadicalc.util import Drug


# Test Fixtures
@pytest.fixture
def temp_dir() -> Generator[Path, None, None]:
    """Create a temporary directory for test files."""
    with tempfile.TemporaryDirectory() as tmp_dir:
        yield Path(tmp_dir)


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


@pytest.fixture
def sample_patient() -> Patient:
    """Create a sample patient for testing."""
    # Use existing test pattern - load from the real test file
    from cadicalc.file import import_patient_data

    # Use the working dummy patient data
    test_patient = import_patient_data("dummy_patient.toml")
    if isinstance(test_patient, Patient):
        return test_patient

    # Fallback: create minimal patient without problematic fields

    minimal_params = Parameters(
        dob=Dob(Date(1990, 5, 15)),
        sex=Sex.Male,
        region=Region.Europe,
        height=Height(180),
        weight=Weight(75),
        bmi=23.1,
        ethnicity=None,  # Set to None to avoid dynamic enum issues
        smoking_status=SmokingStatus.Never,
        arterial_hypertension=None,
        blood_pressure=BloodPressure(systolic=120, diastolic=80),
        diabetis_mellitus=None,
        alcohol_consumption=None,
        time_since_first_event=12,
        coronary_heart_disease=None,
        myokardial_infarction=None,
        heart_insufficiency=None,
        lvef=55,
        atrial_fibrillation=None,
        pavk=None,
        embolic_vascular_occlusion=None,
        stroke=None,
        tia=None,
        cerebral_hemorrhage=None,
        aortic_plaques=None,
        abdominal_aortic_aneurysm=None,
        chronic_kidney_disease=None,
        egfr=90,
        liver_insufficiency=None,
        chronic_heart_failure=None,
        antiplatelet_therapy=AntiplateletTherapy.None_,
        cholesterol=Cholesterol(total=200, ldl=120, hdl=50),
        diuretics=Diuretics.None_,
        cardiovascular_disease_drugs=[],
        kidney_disease_drugs=[],
        diabetes_drugs=[],
        other_drugs=[Drug("TestDrug")],
        supplement_drugs=[],
    )
    return Patient(name="Minimal Patient", parameters=minimal_params)


@pytest.fixture
def modified_patient(sample_patient: Patient) -> Patient:
    """Create a modified version of the sample patient for diff testing."""
    # Create a deep copy of the patient to avoid modifying the original
    import copy

    modified = Patient(
        name=sample_patient.name, parameters=copy.deepcopy(sample_patient.parameters)
    )
    # Modify some parameters
    modified.parameters.weight = Weight(80)  # Changed from 75 to 80
    modified.parameters.bmi = 24.7  # Updated BMI
    modified.parameters.blood_pressure = BloodPressure(systolic=130, diastolic=85)  # Changed BP
    return modified


@pytest.fixture
def sample_metadata() -> MetaData:
    """Create sample metadata for testing."""
    return MetaData(
        version="1.0.0",
        last_updated=datetime(2023, 10, 15, 14, 30, 0),
        creation_date=datetime(2023, 10, 15, 14, 30, 0),
        change_history=None,
    )


@pytest.fixture
def mock_resource_files(temp_dir: Path) -> dict[str, Path]:
    """Create mock resource files for testing."""
    # Create sample resource files
    resource_dir = temp_dir / "resources"
    resource_dir.mkdir()

    # Create a sample rule file
    rules_file = resource_dir / "rules.txt"
    rules_file.write_text("# Sample rule file\nrule1: value1\nrule2: value2")

    # Create a sample data file
    data_file = resource_dir / "data.json"
    data_file.write_text(json.dumps({"test": "data", "version": 1}))

    return {
        "resources/rules.txt": rules_file,
        "resources/data.json": data_file,
    }


class TestZipPath:
    """Test the ZipPath class."""

    def test_zip_path_creation(self) -> None:
        """Test ZipPath creation with valid paths."""
        path = ZipPath("config/settings.toml")
        assert str(path) == "config/settings.toml"
        assert repr(path) == "ZipPath(config/settings.toml)"

    def test_zip_path_backslash_conversion(self) -> None:
        """Test that backslashes are converted to forward slashes."""
        path = ZipPath("config\\settings.toml")
        assert str(path) == "config/settings.toml"

    def test_zip_path_invalid_characters(self) -> None:
        """Test that invalid characters raise ValueError."""
        with pytest.raises(ValueError, match="Invalid characters in path"):
            ZipPath("config/settings*.toml")  # Asterisk is invalid


class TestChangePath:
    """Test the ChangePath class."""

    def test_change_path_from_path(self) -> None:
        """Test ChangePath creation from Path object."""
        path_obj = Path("patient.toml")
        change_path = ChangePath(path_obj)
        assert change_path.path == "patient.toml"
        assert change_path.entire_file is True
        assert change_path.file() == path_obj

    def test_change_path_from_uri(self) -> None:
        """Test ChangePath creation from URI string."""
        uri = "patient.toml:10:5:10:20"
        change_path = ChangePath(uri)
        assert change_path.path == uri
        assert change_path.entire_file is False
        assert change_path.file() == Path("patient.toml")
        assert change_path.range() == (10, 5, 10, 20)

    def test_change_path_entire_file_range(self) -> None:
        """Test that entire file changes return None for range."""
        change_path = ChangePath(Path("patient.toml"))
        assert change_path.range() is None


class TestDiffCalculation:
    """Test patient diff calculation functionality."""

    def test_calculate_patient_diff_no_changes(self, sample_patient: Patient) -> None:
        """Test diff calculation when there are no changes."""
        # Create an identical patient
        identical_patient = Patient(name=sample_patient.name, parameters=sample_patient.parameters)

        diff = calculate_patient_diff(sample_patient, identical_patient)

        # Should return None or empty changes for identical patients
        assert diff is None or len(diff.changes) == 0

    def test_calculate_patient_diff_with_changes(
        self, sample_patient: Patient, modified_patient: Patient
    ) -> None:
        """Test diff calculation when there are changes."""
        diff = calculate_patient_diff(sample_patient, modified_patient)

        assert diff is not None
        assert len(diff.changes) > 0
        assert isinstance(diff.date, datetime)

        # Check that changes include weight and blood pressure modifications
        change_paths = [str(change.path.path) for change in diff.changes if change.path]
        assert any("patient.toml" in path for path in change_paths)

    def test_calculate_patient_diff_error_handling(self) -> None:
        """Test diff calculation error handling with None patients."""
        # Test with None patient - should handle gracefully
        diff = calculate_patient_diff(None, None)  # type: ignore
        assert diff is None


class TestMetaDataSerialization:
    """Test MetaData serialization and deserialization."""

    def test_metadata_to_dict(self, sample_metadata: MetaData) -> None:
        """Test converting metadata to dictionary for JSON serialization."""
        meta_dict = {
            "version": sample_metadata.version,
            "last_updated": sample_metadata.last_updated.isoformat(),
            "creation_date": sample_metadata.creation_date.isoformat(),
            "change_history": sample_metadata.change_history,
        }

        assert meta_dict["version"] == "1.0.0"
        assert meta_dict["last_updated"] == "2023-10-15T14:30:00"
        assert meta_dict["creation_date"] == "2023-10-15T14:30:00"
        assert meta_dict["change_history"] is None

    def test_metadata_from_dict(self) -> None:
        """Test creating metadata from dictionary (JSON deserialization)."""
        meta_dict = {
            "version": "1.0.0",
            "last_updated": "2023-10-15T14:30:00",
            "creation_date": "2023-10-15T14:30:00",
            "change_history": None,
        }

        metadata = MetaData(
            version=meta_dict["version"],
            last_updated=datetime.fromisoformat(meta_dict["last_updated"]),
            creation_date=datetime.fromisoformat(meta_dict["creation_date"]),
            change_history=meta_dict.get("change_history"),
        )

        assert metadata.version == "1.0.0"
        assert metadata.last_updated == datetime(2023, 10, 15, 14, 30, 0)
        assert metadata.creation_date == datetime(2023, 10, 15, 14, 30, 0)
        assert metadata.change_history is None


class TestSaveFile:
    """Test the SaveFile class functionality."""

    def test_save_file_initialization(self, temp_dir: Path) -> None:
        """Test SaveFile initialization."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)

        assert save_file.save_path == save_path
        assert save_file.meta_data is None
        assert save_file.config_files == []
        assert save_file.patient_data is None
        assert save_file.resource_files == {}
        assert save_file.data_diff == []
        assert save_file.is_loaded is False

    @patch("cadicalc.file.zipfile.ZipFile")
    def test_save_file_save_success(
        self, mock_zipfile, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test successful SaveFile save operation."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)
        save_file.patient_data = sample_patient

        # Mock the ZipFile context manager
        mock_zip = MagicMock()
        mock_zipfile.return_value.__enter__.return_value = mock_zip

        result = save_file.save()

        assert result is None  # No error
        mock_zipfile.assert_called_once_with(save_path, "w")
        # Verify that files were written to the zip
        assert mock_zip.open.call_count >= 2  # At least meta.json and patient.toml

    def test_save_file_save_no_patient_data(self, temp_dir: Path) -> None:
        """Test SaveFile save with no patient data."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)

        result = save_file.save()

        assert isinstance(result, OSError)
        assert "No patient data to save" in str(result)

    @patch("cadicalc.file.zipfile.ZipFile")
    def test_save_file_load_success(
        self, mock_zipfile, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test successful SaveFile load operation."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)

        # Mock file existence
        with patch.object(Path, "exists", return_value=True):
            # Mock the ZipFile and its contents
            mock_zip = MagicMock()
            mock_zipfile.return_value.__enter__.return_value = mock_zip
            mock_zip.namelist.return_value = ["meta.json", "patient.toml"]

            # Mock meta.json content
            meta_content = json.dumps(
                {
                    "version": "1.0.0",
                    "last_updated": "2023-10-15T14:30:00",
                    "creation_date": "2023-10-15T14:30:00",
                    "change_history": [],
                }
            )

            # Mock patient.toml content
            patient_toml = sample_patient.as_toml().as_string()

            # Set up file mocks to return BytesIO objects
            from io import BytesIO

            mock_zip.open.side_effect = [
                BytesIO(meta_content.encode()),
                BytesIO(patient_toml.encode()),
            ]

            result = save_file.load()

        assert result is None  # No error
        assert save_file.is_loaded is True
        assert save_file.meta_data is not None
        assert save_file.patient_data is not None

    @patch("cadicalc.file.zipfile.ZipFile")
    def test_save_file_load_file_not_found(self, mock_zipfile, temp_dir: Path) -> None:
        """Test SaveFile load with non-existent file."""
        save_path = temp_dir / "nonexistent.zip"
        save_file = SaveFile(save_path)

        result = save_file.load()

        assert isinstance(result, OSError)
        assert "not found" in str(result)

    def test_save_file_close(self, temp_dir: Path, sample_patient: Patient) -> None:
        """Test SaveFile close operation."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)
        save_file.patient_data = sample_patient
        save_file.is_loaded = True

        save_file.close()

        assert save_file.is_loaded is False
        assert save_file.meta_data is None
        assert save_file.patient_data is None
        assert save_file.config_files == []
        assert save_file.resource_files == {}
        assert save_file.data_diff == []
        assert save_file.save_path == Path("")

    def test_save_file_add_diff(self, temp_dir: Path) -> None:
        """Test adding diff to SaveFile."""
        save_path = temp_dir / "test.zip"
        save_file = SaveFile(save_path)

        diff = Diff(date=datetime.now(), changes=[], data={})

        with patch.object(save_file, "save", return_value=None):
            save_file.add_diff(diff)

        assert len(save_file.data_diff) == 1
        assert save_file.data_diff[0] == diff


class TestSaveFileManager:
    """Test the SaveFileManager class functionality."""

    def test_save_file_manager_initialization(self) -> None:
        """Test SaveFileManager initialization."""
        manager = SaveFileManager()

        assert manager.current_save_file is None
        assert manager.current_patient is None
        assert manager.last_save_path is None
        assert manager.config_data is None
        assert manager.resource_files == {}

    def test_save_file_manager_singleton(self) -> None:
        """Test that get_save_file_manager returns the same instance."""
        manager1 = get_save_file_manager()
        manager2 = get_save_file_manager()

        assert manager1 is manager2

    @patch("cadicalc.file.import_patient_data")
    def test_load_from_file_success(
        self, mock_import, sample_patient: Patient, temp_dir: Path
    ) -> None:
        """Test successful file loading with SaveFileManager."""
        manager = SaveFileManager()
        file_path = temp_dir / "test.toml"

        mock_import.return_value = sample_patient

        result = manager.load_from_file(file_path)

        assert result == sample_patient
        assert manager.current_patient == sample_patient
        assert manager.last_save_path == file_path
        mock_import.assert_called_once_with(file_path)

    @patch("cadicalc.file.import_patient_data")
    def test_load_from_file_error(self, mock_import) -> None:
        """Test file loading error handling."""
        manager = SaveFileManager()
        file_path = Path("nonexistent.toml")

        error = OSError("File not found")
        mock_import.return_value = error

        result = manager.load_from_file(file_path)

        assert result == error
        assert manager.current_patient is None

    @patch("cadicalc.file.save_patient_data")
    def test_save_to_file_success(self, mock_save, sample_patient: Patient, temp_dir: Path) -> None:
        """Test successful file saving with SaveFileManager."""
        manager = SaveFileManager()
        file_path = temp_dir / "test.zip"

        mock_save.return_value = None  # Success

        result = manager.save_to_file(sample_patient, file_path)

        assert result is None
        assert manager.current_patient == sample_patient
        assert manager.last_save_path == file_path
        mock_save.assert_called_once()

    @patch("cadicalc.file.save_patient_data")
    def test_save_to_file_error(self, mock_save, sample_patient: Patient, temp_dir: Path) -> None:
        """Test file saving error handling."""
        manager = SaveFileManager()
        file_path = temp_dir / "test.zip"

        error = OSError("Save failed")
        mock_save.return_value = error

        result = manager.save_to_file(sample_patient, file_path)

        assert result == error

    def test_has_changes_no_current_patient(self, sample_patient: Patient) -> None:
        """Test has_changes with no current patient."""
        manager = SaveFileManager()

        result = manager.has_changes(sample_patient)

        assert result is True  # Always true when no current patient

    def test_has_changes_with_identical_patient(self, sample_patient: Patient) -> None:
        """Test has_changes with identical patient data."""
        manager = SaveFileManager()
        manager.current_patient = sample_patient

        # Create identical patient
        identical_patient = Patient(name=sample_patient.name, parameters=sample_patient.parameters)

        result = manager.has_changes(identical_patient)

        # Should be False for identical patients
        assert result is False

    def test_has_changes_with_modified_patient(
        self, sample_patient: Patient, modified_patient: Patient
    ) -> None:
        """Test has_changes with modified patient data."""
        manager = SaveFileManager()
        manager.current_patient = sample_patient

        result = manager.has_changes(modified_patient)

        assert result is True

    def test_set_config_data(self, sample_config: config.Config) -> None:
        """Test setting config data."""
        manager = SaveFileManager()

        manager.set_config_data(sample_config)

        assert manager.config_data == sample_config

    def test_add_resource_file(self, temp_dir: Path) -> None:
        """Test adding resource file."""
        manager = SaveFileManager()
        file_path = temp_dir / "resource.txt"

        manager.add_resource_file("test_resource", file_path)

        assert "test_resource" in manager.resource_files
        assert manager.resource_files["test_resource"] == file_path

    def test_clear_state(
        self, sample_patient: Patient, sample_config: config.Config, temp_dir: Path
    ) -> None:
        """Test clearing manager state."""
        manager = SaveFileManager()
        manager.current_patient = sample_patient
        manager.config_data = sample_config
        manager.last_save_path = temp_dir / "test.zip"
        manager.add_resource_file("test", temp_dir / "test.txt")

        manager.clear_state()

        assert manager.current_save_file is None
        assert manager.current_patient is None
        assert manager.last_save_path is None
        assert manager.resource_files == {}
        # Note: config_data is not cleared by clear_state

    def test_get_change_summary_no_current_patient(self, sample_patient: Patient) -> None:
        """Test change summary with no current patient."""
        manager = SaveFileManager()

        summary = manager.get_change_summary(sample_patient)

        assert "New patient data" in summary
        assert "no previous state" in summary

    def test_get_change_summary_with_changes(
        self, sample_patient: Patient, modified_patient: Patient
    ) -> None:
        """Test change summary with changes."""
        manager = SaveFileManager()
        manager.current_patient = sample_patient

        summary = manager.get_change_summary(modified_patient)

        assert "Found" in summary
        assert "changes:" in summary

    def test_get_change_summary_no_changes(self, sample_patient: Patient) -> None:
        """Test change summary with no changes."""
        manager = SaveFileManager()
        manager.current_patient = sample_patient

        identical_patient = Patient(name=sample_patient.name, parameters=sample_patient.parameters)

        summary = manager.get_change_summary(identical_patient)

        assert "No changes detected" in summary


class TestFileFormatDetection:
    """Test file format detection functionality."""

    def test_detect_file_format_toml(self, temp_dir: Path) -> None:
        """Test TOML file format detection."""
        toml_file = temp_dir / "test.toml"
        toml_file.write_text("[test]\nkey = 'value'")

        format_type = detect_file_format(toml_file)

        assert format_type == "toml"

    def test_detect_file_format_zip(self, temp_dir: Path) -> None:
        """Test ZIP file format detection."""
        zip_file = temp_dir / "test.zip"
        with zipfile.ZipFile(zip_file, "w") as zf:
            zf.writestr("meta.json", '{"version": "1.0"}')
            zf.writestr("test.txt", "test content")

        format_type = detect_file_format(zip_file)

        assert format_type == "zip"

    def test_detect_file_format_unknown(self, temp_dir: Path) -> None:
        """Test unknown file format detection."""
        unknown_file = temp_dir / "test.xyz"
        unknown_file.write_text("unknown content")

        format_type = detect_file_format(unknown_file)

        assert format_type == "unknown"


class TestLegacyFileConversion:
    """Test legacy file conversion functionality."""

    def test_check_file_needs_migration_toml(self, temp_dir: Path) -> None:
        """Test migration check for TOML files."""
        toml_file = temp_dir / "test.toml"
        toml_file.write_text("[test]\nkey = 'value'")

        needs_migration = check_file_needs_migration(toml_file)

        assert needs_migration is True

    def test_check_file_needs_migration_zip(self, temp_dir: Path) -> None:
        """Test migration check for ZIP files."""
        zip_file = temp_dir / "test.zip"
        with zipfile.ZipFile(zip_file, "w") as zf:
            zf.writestr("meta.json", json.dumps({"version": "1.0.0"}))

        needs_migration = check_file_needs_migration(zip_file)

        assert needs_migration is False

    @patch("cadicalc.file.import_patient_data")
    @patch("cadicalc.file.save_patient_data_advanced")
    def test_convert_legacy_to_savefile_success(
        self, mock_save, mock_import, sample_patient: Patient, temp_dir: Path
    ) -> None:
        """Test successful legacy file conversion."""
        legacy_file = temp_dir / "test.toml"
        output_file = temp_dir / "test.zip"

        mock_import.return_value = sample_patient
        mock_save.return_value = None  # Success

        result = convert_legacy_to_savefile(legacy_file, output_file)

        assert result is None
        mock_import.assert_called_once_with(legacy_file)
        mock_save.assert_called_once()

    @patch("cadicalc.file.import_patient_data")
    def test_convert_legacy_to_savefile_import_error(self, mock_import, temp_dir: Path) -> None:
        """Test legacy file conversion with import error."""
        legacy_file = temp_dir / "test.toml"
        output_file = temp_dir / "test.zip"

        error = OSError("Import failed")
        mock_import.return_value = error

        result = convert_legacy_to_savefile(legacy_file, output_file)

        assert result == error

    def test_migrate_legacy_file_auto_path(self, temp_dir: Path) -> None:
        """Test legacy file migration with automatic path generation."""
        legacy_file = temp_dir / "test.toml"

        with patch("cadicalc.file.convert_legacy_to_savefile") as mock_convert:
            mock_convert.return_value = None

            result = migrate_legacy_file(legacy_file)

            assert result is None
            # Should generate .zip path automatically
            expected_zip_path = temp_dir / "test.zip"
            mock_convert.assert_called_once_with(legacy_file, expected_zip_path)


class TestIntegrationSaveLoad:
    """Integration tests for the complete save/load cycle."""

    def test_full_save_load_cycle_new_format(self, temp_dir: Path, sample_patient: Patient) -> None:
        """Test complete save and load cycle with new format."""
        save_path = temp_dir / "integration_test.zip"

        # Save using new format
        save_error = save_patient_data_simple(sample_patient, save_path, use_legacy=False)
        assert save_error is None
        assert save_path.exists()

        # Load back
        loaded_patient = load_patient_data_simple(save_path)
        assert isinstance(loaded_patient, Patient)

        # Verify data integrity
        assert loaded_patient.parameters.weight == sample_patient.parameters.weight
        assert loaded_patient.parameters.height == sample_patient.parameters.height
        assert loaded_patient.parameters.dob.year == sample_patient.parameters.dob.year

    def test_full_save_load_cycle_legacy_format(
        self, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test complete save and load cycle with legacy format."""
        save_path = temp_dir / "integration_test.toml"

        # Save using legacy format
        save_error = save_patient_data_simple(sample_patient, save_path, use_legacy=True)
        assert save_error is None
        assert save_path.exists()

        # Load back
        loaded_patient = load_patient_data_simple(save_path)
        assert isinstance(loaded_patient, Patient)

        # Verify data integrity
        assert loaded_patient.parameters.weight == sample_patient.parameters.weight
        assert loaded_patient.parameters.height == sample_patient.parameters.height

    def test_save_load_with_resources(
        self, temp_dir: Path, sample_patient: Patient, mock_resource_files: dict[str, Path]
    ) -> None:
        """Test save and load with resource files included."""
        save_path = temp_dir / "with_resources.zip"

        # Save with resources
        save_error = save_patient_data_advanced(
            sample_patient, save_path, resource_files=mock_resource_files
        )
        assert save_error is None

        # Load and verify
        loaded_patient = import_patient_data_advanced(save_path)
        assert isinstance(loaded_patient, Patient)

        # Verify ZIP contains resource files
        with zipfile.ZipFile(save_path, "r") as zf:
            files = zf.namelist()
            assert "resources/rules.txt" in files
            assert "resources/data.json" in files

    def test_save_load_with_config(
        self, temp_dir: Path, sample_patient: Patient, sample_config: config.Config
    ) -> None:
        """Test save and load with config data included."""
        save_path = temp_dir / "with_config.zip"

        # Save with config
        save_error = save_patient_data_advanced(
            sample_patient, save_path, config_data=sample_config
        )
        assert save_error is None

        # Load and verify
        loaded_patient = import_patient_data_advanced(save_path)
        assert isinstance(loaded_patient, Patient)

        # Verify ZIP structure
        with zipfile.ZipFile(save_path, "r") as zf:
            files = zf.namelist()
            assert "meta.json" in files
            assert "patient.toml" in files

    def test_diff_tracking_integration(
        self, temp_dir: Path, sample_patient: Patient, modified_patient: Patient
    ) -> None:
        """Test integration of diff tracking through save/load cycle."""
        save_path = temp_dir / "diff_test.zip"
        manager = SaveFileManager()

        # Initial save
        save_error = manager.save_to_file(sample_patient, save_path)
        assert save_error is None

        # Load to establish state
        loaded_patient = manager.load_from_file(save_path)
        assert isinstance(loaded_patient, Patient)

        # Check for changes
        has_changes = manager.has_changes(modified_patient)
        assert has_changes is True

        # Get change summary
        summary = manager.get_change_summary(modified_patient)
        assert "Found" in summary
        assert "changes:" in summary

        # Save modified version
        save_error = manager.save_to_file(modified_patient, save_path)
        assert save_error is None


class TestErrorHandlingAndEdgeCases:
    """Test error handling and edge cases."""

    def test_save_file_with_corrupted_zip(self, temp_dir: Path) -> None:
        """Test loading a corrupted ZIP file."""
        corrupted_zip = temp_dir / "corrupted.zip"
        corrupted_zip.write_text("This is not a ZIP file")

        save_file = SaveFile(corrupted_zip)
        result = save_file.load()

        assert isinstance(result, OSError)

    def test_save_file_with_missing_patient_toml(self, temp_dir: Path) -> None:
        """Test loading a ZIP file without patient.toml."""
        incomplete_zip = temp_dir / "incomplete.zip"
        with zipfile.ZipFile(incomplete_zip, "w") as zf:
            zf.writestr("meta.json", json.dumps({"version": "1.0.0"}))
            # Missing patient.toml

        save_file = SaveFile(incomplete_zip)
        result = save_file.load()

        assert isinstance(result, OSError)

    def test_save_file_with_invalid_patient_toml(self, temp_dir: Path) -> None:
        """Test loading a ZIP file with invalid patient.toml."""
        invalid_zip = temp_dir / "invalid.zip"
        with zipfile.ZipFile(invalid_zip, "w") as zf:
            zf.writestr("meta.json", json.dumps({"version": "1.0.0"}))
            zf.writestr("patient.toml", "invalid toml content [[[")

        save_file = SaveFile(invalid_zip)
        result = save_file.load()

        assert isinstance(result, OSError)

    def test_save_patient_data_invalid_format(
        self, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test saving with invalid file format."""
        save_path = temp_dir / "test.invalid"

        # Function returns OSError for invalid formats, doesn't raise exception
        result = save_patient_data(
            sample_patient, save_path, "invalid_format", use_new_format=False
        )
        assert isinstance(result, OSError)

    def test_import_patient_data_nonexistent_file(self) -> None:
        """Test importing from non-existent file."""
        result = import_patient_data("nonexistent_file.toml")
        assert result is None

    def test_save_file_manager_error_in_diff_calculation(self, sample_patient: Patient) -> None:
        """Test SaveFileManager behavior when diff calculation fails."""
        manager = SaveFileManager()

        # Set up a scenario where diff calculation might fail
        manager.current_patient = sample_patient

        # Mock calculate_patient_diff to raise an exception
        with patch("cadicalc.file.calculate_patient_diff") as mock_diff:
            mock_diff.side_effect = ValueError("Simulated diff calculation error")

            # Test error handling - should return True on exception
            has_changes = manager.has_changes(sample_patient)
            assert has_changes is True  # Should assume changes on error

            summary = manager.get_change_summary(None)  # type: ignore
            assert "Could not analyze changes" in summary or "New patient data" in summary


class TestBackwardCompatibility:
    """Test backward compatibility with legacy file formats."""

    def test_load_legacy_toml_file(self, temp_dir: Path, sample_patient: Patient) -> None:
        """Test loading a legacy TOML file."""
        toml_file = temp_dir / "legacy.toml"

        # Create a legacy TOML file
        toml_content = sample_patient.as_toml()
        toml_file.write_text(toml_content.as_string())

        # Load using new system
        result = load_patient_data_simple(toml_file)

        assert isinstance(result, Patient)
        assert result.parameters.weight == sample_patient.parameters.weight

    def test_auto_format_detection_on_load(self, temp_dir: Path, sample_patient: Patient) -> None:
        """Test automatic format detection during load."""
        # Create both formats
        toml_file = temp_dir / "test.toml"
        zip_file = temp_dir / "test.zip"

        # Save in legacy format
        toml_content = sample_patient.as_toml()
        toml_file.write_text(toml_content.as_string())

        # Save in new format
        save_patient_data_simple(sample_patient, zip_file, use_legacy=False)

        # Load both and verify they work
        toml_result = load_patient_data_simple(toml_file)
        zip_result = load_patient_data_simple(zip_file)

        assert isinstance(toml_result, Patient)
        assert isinstance(zip_result, Patient)

        # Both should have equivalent data
        assert toml_result.parameters.weight == zip_result.parameters.weight

    def test_legacy_migration_preserves_data(self, temp_dir: Path, sample_patient: Patient) -> None:
        """Test that migrating a legacy file preserves all data."""
        legacy_file = temp_dir / "legacy.toml"
        migrated_file = temp_dir / "migrated.zip"

        # Create legacy file
        toml_content = sample_patient.as_toml()
        legacy_file.write_text(toml_content.as_string())

        # Migrate to new format
        migration_error = migrate_legacy_file(legacy_file, migrated_file)
        assert migration_error is None

        # Load both files and compare
        original_data = load_patient_data_simple(legacy_file)
        migrated_data = load_patient_data_simple(migrated_file)

        assert isinstance(original_data, Patient)
        assert isinstance(migrated_data, Patient)

        # Verify data integrity
        assert original_data.parameters.weight == migrated_data.parameters.weight
        assert original_data.parameters.height == migrated_data.parameters.height
        assert original_data.parameters.dob == migrated_data.parameters.dob


# Additional utility tests
class TestConvenienceFunctions:
    """Test the convenience functions for easy transition."""

    def test_save_patient_data_simple_default_format(
        self, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test that save_patient_data_simple defaults to new format."""
        save_path = temp_dir / "default_format.zip"

        result = save_patient_data_simple(sample_patient, save_path)

        assert result is None
        assert save_path.exists()

        # Verify it's a ZIP file
        assert zipfile.is_zipfile(save_path)

    def test_save_patient_data_simple_legacy_override(
        self, temp_dir: Path, sample_patient: Patient
    ) -> None:
        """Test overriding to legacy format with save_patient_data_simple."""
        save_path = temp_dir / "legacy_override.toml"

        result = save_patient_data_simple(sample_patient, save_path, use_legacy=True)

        assert result is None
        assert save_path.exists()

        # Verify it's a TOML file (not ZIP)
        assert not zipfile.is_zipfile(save_path)
        content = save_path.read_text()
        assert "[parameters]" in content


if __name__ == "__main__":
    # Run the tests
    pytest.main([__file__, "-v", "--tb=short"])
