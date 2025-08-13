"""Integration tests for CLI functionality.

This module tests the command-line interface integration including:
- Argument parsing and validation
- Configuration file handling
- Patient file loading from CLI
- Resource management initialization
- Application startup integration
- Error handling and edge cases
"""

import subprocess
import sys
from pathlib import Path
from typing import Any
from unittest.mock import MagicMock, patch

import cadicalc.__main__ as main_module
from cadicalc.config import Config, Language, LoggingLevel
from cadicalc.patient import Parameters, Patient
from cadicalc.translate import Language


class TestCLIArgumentParsing:
    """Test command-line argument parsing functionality."""

    def test_parse_args_basic(self) -> None:
        """Test basic argument parsing without any arguments."""
        with patch("sys.argv", ["cadicalc"]):
            args = main_module.parse_args()

        assert args.config is None
        assert args.debug is False
        assert args.patient_file is None
        assert args.locale is not None  # Should have default

    def test_parse_args_with_config(self) -> None:
        """Test parsing with config file argument."""
        with patch("sys.argv", ["cadicalc", "--config", "test_config.toml"]):
            args = main_module.parse_args()

        assert args.config == "test_config.toml"
        assert args.debug is False

    def test_parse_args_with_debug(self) -> None:
        """Test parsing with debug flag."""
        with patch("sys.argv", ["cadicalc", "--debug"]):
            args = main_module.parse_args()

        assert args.debug is True

    def test_parse_args_with_log_level(self) -> None:
        """Test parsing with different log levels."""
        test_levels = ["debug", "DEBUG", "info", "INFO", "warning", "WARNING", "error", "ERROR"]

        for level in test_levels:
            with patch("sys.argv", ["cadicalc", "--log-level", level]):
                args = main_module.parse_args()
                assert args.log_level == level

    def test_parse_args_with_patient_file(self) -> None:
        """Test parsing with patient file argument."""
        with patch("sys.argv", ["cadicalc", "patient.toml"]):
            args = main_module.parse_args()

        assert args.patient_file == "patient.toml"

    def test_parse_args_with_locale(self) -> None:
        """Test parsing with locale argument."""
        with patch("sys.argv", ["cadicalc", "--locale", "en_US"]):
            args = main_module.parse_args()

        assert args.locale == "en_US"

    def test_parse_args_combined(self) -> None:
        """Test parsing with multiple arguments combined."""
        with patch(
            "sys.argv",
            [
                "cadicalc",
                "--config",
                "config.toml",
                "--debug",
                "--log-level",
                "ERROR",
                "--locale",
                "de_DE",
                "patient.toml",
            ],
        ):
            args = main_module.parse_args()

        assert args.config == "config.toml"
        assert args.debug is True
        assert args.log_level == "ERROR"
        assert args.locale == "de_DE"
        assert args.patient_file == "patient.toml"


class TestConfigManagement:
    """Test configuration management functionality."""

    def test_ensure_config_with_valid_file(self, tmp_path: Any) -> None:
        """Test config loading with valid config file."""
        config_file = tmp_path / "test_config.toml"
        config_content = """
        debug = true
        log_level = "DEBUG"
        language = "en-gb"
        """
        config_file.write_text(config_content)

        config = main_module.ensure_config(str(config_file))

        assert isinstance(config, Config)
        assert config.debug is True
        assert config.log_level == LoggingLevel.DEBUG
        assert config.language == Language.English

    def test_ensure_config_with_invalid_file(self, tmp_path: Any) -> None:
        """Test config loading with invalid/corrupted config file."""
        config_file = tmp_path / "invalid_config.toml"
        config_file.write_text("invalid toml [ syntax")

        # Should return default config on error
        config = main_module.ensure_config(str(config_file))

        assert isinstance(config, Config)
        # Should be default config values
        assert config.debug is False

    def test_ensure_config_with_missing_file(self) -> None:
        """Test config loading with non-existent config file."""
        config = main_module.ensure_config("/nonexistent/config.toml")

        assert isinstance(config, Config)
        # Should be default config values
        assert config.debug is False

    def test_ensure_config_with_none(self) -> None:
        """Test config loading with None path."""
        config = main_module.ensure_config(None)

        assert isinstance(config, Config)
        # Should be default config values
        assert config.debug is False

    def test_override_config_params_debug(self) -> None:
        """Test overriding config with debug parameter."""
        config = Config()
        args = MagicMock()
        args.debug = True
        args.log_file = None
        args.log_level = None
        args.locale = None

        main_module.override_config_params(config, args)

        assert config.debug is True

    def test_override_config_params_log_level(self) -> None:
        """Test overriding config with log level parameter."""
        config = Config()
        args = MagicMock()
        args.debug = False
        args.log_file = None
        args.log_level = "ERROR"
        args.locale = None

        main_module.override_config_params(config, args)

        assert config.log_level == LoggingLevel.ERROR

    def test_override_config_params_invalid_log_level(self) -> None:
        """Test overriding config with invalid log level."""
        config = Config()
        original_level = config.log_level
        args = MagicMock()
        args.debug = False
        args.log_file = None
        args.log_level = "INVALID_LEVEL"
        args.locale = None

        main_module.override_config_params(config, args)

        # Should keep original level
        assert config.log_level == original_level

    def test_override_config_params_locale(self) -> None:
        """Test overriding config with locale parameter."""
        config = Config()
        args = MagicMock()
        args.debug = False
        args.log_file = None
        args.log_level = None
        args.locale = "de-de"

        main_module.override_config_params(config, args)

        assert config.language == Language.German


class TestPatientFileLoading:
    """Test patient file loading from CLI."""

    def test_patient_file_loading_success(self, tmp_path):
        """Test successful patient file loading."""
        # Create a mock patient file
        patient_file = tmp_path / "test_patient.toml"
        patient_content = """
        name = "Test Patient"
        
        [parameters]
        age = 35
        weight = 70.5
        """
        patient_file.write_text(patient_content)

        # Mock the save file manager
        mock_save_manager = MagicMock()
        mock_patient = Patient(name="Test Patient", parameters={})
        mock_save_manager.load_from_file.return_value = mock_patient

        with patch("cadicalc.file.get_save_file_manager", return_value=mock_save_manager):
            with patch("sys.argv", ["cadicalc", str(patient_file)]):
                with patch.object(main_module, "run_cadicalc"):
                    # This should not raise an exception
                    main_module.main()

        # Verify patient file was attempted to be loaded
        mock_save_manager.load_from_file.assert_called_once_with(str(patient_file))

    def test_patient_file_loading_failure(self, tmp_path):
        """Test patient file loading failure handling."""
        patient_file = tmp_path / "nonexistent_patient.toml"

        # Mock the save file manager to return None (failure)
        mock_save_manager = MagicMock()
        mock_save_manager.load_from_file.return_value = None

        with patch("cadicalc.file.get_save_file_manager", return_value=mock_save_manager):
            with patch("sys.argv", ["cadicalc", str(patient_file)]):
                with patch.object(main_module, "run_cadicalc"):
                    # Should handle failure gracefully
                    main_module.main()

        mock_save_manager.load_from_file.assert_called_once_with(str(patient_file))

    def test_patient_file_loading_error(self, tmp_path):
        """Test patient file loading with OS error."""
        patient_file = tmp_path / "error_patient.toml"

        # Mock the save file manager to return OSError
        mock_save_manager = MagicMock()
        mock_save_manager.load_from_file.return_value = OSError("File not accessible")

        with patch("cadicalc.file.get_save_file_manager", return_value=mock_save_manager):
            with patch("sys.argv", ["cadicalc", str(patient_file)]):
                with patch.object(main_module, "run_cadicalc"):
                    # Should handle error gracefully
                    main_module.main()

        mock_save_manager.load_from_file.assert_called_once_with(str(patient_file))


class TestResourceManagerIntegration:
    """Test ResourceManager integration during CLI startup."""

    def test_resource_manager_initialization(self):
        """Test that ResourceManager is properly initialized."""
        with patch("sys.argv", ["cadicalc"]):
            with patch.object(main_module, "run_cadicalc"):
                with patch("cadicalc.resource.ResourceManager.instance") as mock_rm:
                    mock_manager = MagicMock()
                    mock_rm.return_value.__enter__.return_value = mock_manager
                    mock_rm.return_value.__exit__.return_value = None

                    main_module.main()

                    # Verify resources are added
                    mock_manager.add_resource.assert_called()
                    mock_manager.add_later.assert_called()

    def test_config_resource_registration(self):
        """Test that config is registered as a resource."""
        with patch("sys.argv", ["cadicalc", "--debug"]):
            with patch.object(main_module, "run_cadicalc"):
                with patch("cadicalc.resource.ResourceManager.instance") as mock_rm:
                    mock_manager = MagicMock()
                    mock_rm.return_value.__enter__.return_value = mock_manager
                    mock_rm.return_value.__exit__.return_value = None

                    main_module.main()

                    # Check that config resource was added
                    config_calls = [
                        call
                        for call in mock_manager.add_resource.call_args_list
                        if "config" in str(call)
                    ]
                    assert len(config_calls) > 0

    def test_gui_resource_registration(self):
        """Test that GUI resources are registered."""
        with patch("sys.argv", ["cadicalc"]):
            with patch.object(main_module, "run_cadicalc"):
                with patch("cadicalc.resource.ResourceManager.instance") as mock_rm:
                    mock_manager = MagicMock()
                    mock_rm.return_value.__enter__.return_value = mock_manager
                    mock_rm.return_value.__exit__.return_value = None

                    main_module.main()

                    # Check that GUI main resource was added
                    gui_calls = [
                        call
                        for call in mock_manager.add_resource.call_args_list
                        if "gui/main" in str(call)
                    ]
                    assert len(gui_calls) > 0


class TestApplicationStartup:
    """Test application startup integration."""

    def test_run_cadicalc_basic(self) -> None:
        """Test basic application startup."""
        with patch("cadicalc.__main__.App") as mock_app_class:
            mock_app = MagicMock()
            mock_app_class.return_value = mock_app
            mock_app.engine.rootObjects.return_value = [MagicMock()]  # Has root objects
            mock_app.app.exec.return_value = 0  # Successful exit

            with patch("sys.exit") as mock_exit:
                main_module.run_cadicalc()

                # Verify app was created and started
                mock_app_class.assert_called_once()
                mock_app.load.assert_called_once()
                mock_app.register_qml_types.assert_called_once()
                mock_app.app.exec.assert_called_once()
                mock_exit.assert_called_once_with(0)

    def test_run_cadicalc_no_root_objects(self) -> None:
        """Test application startup with no root objects (failure)."""
        with patch("cadicalc.__main__.App") as mock_app_class:
            mock_app = MagicMock()
            mock_app_class.return_value = mock_app
            mock_app.engine.rootObjects.return_value = []  # No root objects
            mock_app.app.exec.return_value = 1  # Return integer exit code

            with patch("sys.exit") as mock_exit:
                main_module.run_cadicalc()

                # Should call exit with -1 first (no root objects)
                # The second exit call doesn't matter since the first one should terminate
                calls = mock_exit.call_args_list
                assert len(calls) >= 1
                assert calls[0][0][0] == -1  # First call should be exit(-1)

    def test_run_cadicalc_with_patient_data(self) -> None:
        """Test application startup with pre-loaded patient data."""
        # Create a mock patient with proper structure
        mock_patient = MagicMock(spec=Patient)
        mock_patient.name = "Test"
        mock_patient.parameters = MagicMock(spec=Parameters)
        mock_patient.parameters.__dict__ = {"age": "30", "sex": "male"}

        with patch("cadicalc.__main__.App") as mock_app_class:
            mock_app = MagicMock()
            mock_app_class.return_value = mock_app
            mock_app.engine.rootObjects.return_value = [MagicMock()]
            mock_app.app.exec.return_value = 0

            with patch("cadicalc.resource.ResourceManager.instance") as mock_rm:
                mock_rm.return_value.__getitem__.return_value = mock_patient

                with patch("sys.exit"):
                    main_module.run_cadicalc()

                    # Verify patient data was loaded into model
                    mock_app.bridge.assert_called_with("patientDataModel")


class TestCLIEndToEnd:
    """End-to-end CLI integration tests."""

    def test_cli_help_output(self):
        """Test that CLI help can be displayed."""
        # Test that help doesn't crash
        result = subprocess.run(
            [sys.executable, "-m", "cadicalc", "--help"],
            capture_output=True,
            text=True,
            cwd=Path.cwd(),
        )

        # Should exit with 0 and contain help text
        assert result.returncode == 0
        assert "cadicalc" in result.stdout
        assert "--config" in result.stdout
        assert "--debug" in result.stdout

    def test_cli_version_compatibility(self):
        """Test CLI with minimal arguments runs without import errors."""
        # This tests that all imports work and basic startup doesn't crash
        # We'll mock the GUI startup to avoid actually launching the app

        with patch.object(main_module, "run_cadicalc") as mock_run:
            # Test with debug flag
            result = subprocess.run(
                [
                    sys.executable,
                    "-c",
                    """
import sys
sys.path.insert(0, ".")
from cadicalc.__main__ import parse_args
import unittest.mock
with unittest.mock.patch("sys.argv", ["cadicalc", "--debug"]):
    args = parse_args()
    print(f"Debug: {args.debug}")
""",
                ],
                capture_output=True,
                text=True,
                cwd=Path.cwd(),
            )

            assert result.returncode == 0
            assert "Debug: True" in result.stdout

    def test_cli_config_file_integration(self, tmp_path):
        """Test CLI with actual config file."""
        # Create a test config file
        config_file = tmp_path / "test_config.toml"
        config_content = """
        debug = true
        log_level = "INFO"
        language = "en-gb"
        """
        config_file.write_text(config_content)

        # Test config loading
        config = main_module.ensure_config(str(config_file))
        assert config.debug is True
        assert config.log_level == LoggingLevel.INFO
        assert config.language == Language.English

    def test_cli_invalid_arguments(self):
        """Test CLI with invalid arguments."""
        # Test invalid log level
        result = subprocess.run(
            [sys.executable, "-m", "cadicalc", "--log-level", "INVALID"],
            capture_output=True,
            text=True,
            cwd=Path.cwd(),
        )

        # Should exit with error
        assert result.returncode != 0
        assert "invalid choice" in result.stderr.lower()


class TestCLITranslationIntegration:
    """Test CLI integration with translation system."""

    def test_cli_help_translation_loading(self) -> None:
        """Test that translation system loads for help text."""
        # This tests that ResourceManager and translation loading work during main()
        with patch("cadicalc.__main__.load_translation_file") as mock_load_trans:
            with patch("cadicalc.__main__.load_keys") as mock_load_keys:
                mock_load_trans.return_value = {"test": "value"}
                mock_load_keys.return_value = {"key": "value"}

                with patch("sys.argv", ["cadicalc", "--help"]):
                    with patch.object(main_module, "parse_args") as mock_parse:
                        mock_parse.side_effect = SystemExit(0)  # argparse exits after help

                        try:
                            main_module.main()
                        except SystemExit:
                            pass  # Expected from --help

                # Translation loading should have been attempted during main()
                mock_load_trans.assert_called_once()

    def test_cli_translation_error_handling(self):
        """Test CLI handles translation loading errors gracefully."""
        with patch(
            "cadicalc.translate.load_translation_file", side_effect=Exception("Translation error")
        ):
            with patch("sys.argv", ["cadicalc"]):
                with patch.object(main_module, "run_cadicalc"):
                    # Should not crash even if translation loading fails
                    main_module.main()
