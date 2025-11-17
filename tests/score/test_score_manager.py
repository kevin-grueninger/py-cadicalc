"""Tests for the GUI ScoreManagerBridge."""

from pathlib import Path
from typing import Any, Iterator
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QObject

from cadicalc.gui.score_manager import ScoreManagerBridge
from cadicalc.score.core import Score
from cadicalc.score.importer import ScoreImporter, ScoreImportError, ScoreMetadata


class TestScoreManagerBridge:
    """Tests for the ScoreManagerBridge class."""

    @pytest.fixture
    def mock_importer(self) -> MagicMock:
        """Mock ScoreImporter for testing."""
        mock = MagicMock(spec=ScoreImporter)
        mock.get_available_scores.return_value = ["Test Score 1", "Test Score 2"]
        mock.get_score_metadata.return_value = ScoreMetadata(
            name="Test Score",
            description="Test description",
            output_description=None,
            version="1.0",
        )
        mock.get_score.return_value = MagicMock(spec=Score)
        mock.import_all_scores.return_value = {}
        return mock

    @pytest.fixture
    def bridge(self, mock_importer: MagicMock) -> Iterator[Any]:
        """Create a ScoreManagerBridge instance for testing."""
        with patch("cadicalc.gui.score_manager.ScoreImporter", return_value=mock_importer):
            bridge_instance = ScoreManagerBridge()

        yield bridge_instance

        # Clean up any background threads
        try:
            bridge_instance._cleanup_background_loading()
        except AttributeError:
            pass  # Method doesn't exist or already cleaned up

        # Force cleanup of Qt objects
        import gc

        gc.collect()

    def test_init(self, bridge: ScoreManagerBridge) -> None:
        """Test ScoreManagerBridge initialization."""
        assert isinstance(bridge, QObject)
        assert bridge._importer is not None

    def test_get_available_scores(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test getting available scores."""
        result = bridge.getAvailableScores()

        assert result == ["Test Score 1", "Test Score 2"]
        mock_importer.get_available_scores.assert_called_once()

    def test_get_available_scores_error_handling(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling in getAvailableScores."""
        mock_importer.get_available_scores.side_effect = Exception("Test error")

        result = bridge.getAvailableScores()

        assert result == []

    def test_import_all_scores(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test importing all scores."""
        # Mock that scores are already available, avoiding background loading
        mock_importer.get_available_scores.return_value = ["Test Score 1", "Test Score 2"]

        result = bridge.importAllScores()

        assert result is True
        # Should check for existing scores first
        mock_importer.get_available_scores.assert_called_once()

    def test_import_all_scores_error_handling(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling in importAllScores."""
        # Mock that checking existing scores fails
        mock_importer.get_available_scores.side_effect = Exception("Test error")

        # Mock both QThread and ScoreLoadingWorker to prevent actual thread creation
        # This avoids Qt thread cleanup issues that crash pytest on Windows
        with (
            patch("cadicalc.gui.score_manager.QThread") as mock_qthread,
            patch("cadicalc.gui.score_manager.ScoreLoadingWorker") as mock_worker_class,
        ):
            mock_thread = MagicMock()
            mock_worker = MagicMock()
            mock_qthread.return_value = mock_thread
            mock_worker_class.return_value = mock_worker

            result = bridge.importAllScores()

            # Should still try to start background loading
            assert result is True

            # Verify thread was created and started (but didn't actually run async)
            mock_qthread.assert_called_once()
            mock_worker_class.assert_called_once()
            mock_thread.start.assert_called_once()

    def test_calculate_score(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test calculating a score."""
        mock_score = MagicMock(spec=Score)
        mock_score.evaluate.return_value = {"total_score": 3, "result": True}
        mock_importer.get_score.return_value = mock_score

        result = bridge.calculateScore("Test Score", '{"age": 70, "sex": 1}')

        import json

        result_dict = json.loads(result)
        assert result_dict["success"] is True
        assert result_dict["score_name"] == "Test Score"
        assert result_dict["results"]["total_score"] == 3
        assert result_dict["results"]["result"] is True
        assert result_dict["parameters"]["age"] == 70
        assert result_dict["parameters"]["sex"] == 1
        mock_importer.get_score.assert_called_once_with("Test Score")
        mock_score.evaluate.assert_called_once_with({"age": 70, "sex": 1})

    def test_calculate_score_nonexistent_score(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test calculating a nonexistent score."""
        mock_importer.get_score.return_value = None

        result = bridge.calculateScore("Nonexistent", '{"age": 70}')

        assert result == '{"error": "Score not found: Nonexistent"}'

    def test_calculate_score_invalid_json(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test calculating a score with invalid JSON parameters."""
        mock_importer.get_score.return_value = MagicMock(spec=Score)

        result = bridge.calculateScore("Test Score", "invalid json")

        assert '"error"' in result
        assert "Invalid JSON" in result

    def test_calculate_score_evaluation_error(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling during score evaluation."""
        mock_score = MagicMock(spec=Score)
        mock_score.evaluate.side_effect = Exception("Evaluation error")
        mock_importer.get_score.return_value = mock_score

        result = bridge.calculateScore("Test Score", '{"age": 70}')

        assert '"error"' in result
        assert "Evaluation error" in result

    def test_get_score_metadata(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test getting score metadata."""
        metadata = ScoreMetadata(
            name="Test Score",
            description="Test description",
            output_description=None,
            version="1.0",
            author="Test Author",
            reference="https://example.com",
            parameters=["age", "sex"],
        )
        mock_importer.get_score_metadata.return_value = metadata

        result = bridge.getScoreMetadata("Test Score")

        import json

        result_dict = json.loads(result)
        expected = {
            "name": "Test Score",
            "description": "Test description",
            "output_description": None,
            "version": "1.0",
            "author": "Test Author",
            "reference": "https://example.com",
            "online_calculator": None,
            "parameters": ["age", "sex"],
            "file_path": None,
        }

        assert result_dict == expected
        mock_importer.get_score_metadata.assert_called_once_with("Test Score")

    def test_get_score_metadata_nonexistent(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test getting metadata for nonexistent score."""
        mock_importer.get_score_metadata.return_value = None

        result = bridge.getScoreMetadata("Nonexistent")

        assert result == ""

    def test_get_score_metadata_error_handling(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling in getScoreMetadata."""
        mock_importer.get_score_metadata.side_effect = Exception("Test error")

        result = bridge.getScoreMetadata("Test Score")

        assert result == ""

    def test_reload_score(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test reloading a score."""
        mock_importer.reload_score.return_value = True

        result = bridge.reloadScore("Test Score")

        assert result is True
        mock_importer.reload_score.assert_called_once_with("Test Score")

    def test_reload_score_error_handling(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling in reloadScore."""
        mock_importer.reload_score.side_effect = ScoreImportError("Test error")

        result = bridge.reloadScore("Test Score")

        assert result is False

    def test_validate_score(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test validating a score."""
        # Create a temporary score file for testing
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            score_content = """# Test Score
age_valid: age >= 0 and age <= 120
"""
            score_file = temp_path / "test_score.txt"
            score_file.write_text(score_content)

            # Update the bridge's scores directory to point to our temp directory
            bridge._scores_directory = temp_path

            # Mock the metadata parsing to return the expected name
            mock_metadata = MagicMock()
            mock_metadata.name = "Test Score"
            mock_importer._parse_metadata_from_comments.return_value = mock_metadata

            # Mock the validation to return success
            mock_importer.validate_score_file.return_value = (True, None)

            result = bridge.validateScore("Test Score")

            assert result is True

    def test_validate_score_invalid(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test validating an invalid score."""
        # No matching score name found
        result = bridge.validateScore("Invalid Score")

        assert result is False

    def test_validate_score_error_handling(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test error handling in validateScore."""
        # Mock the importer to be None, causing validation to fail
        bridge._importer = None

        result = bridge.validateScore("Test Score")

        assert result is False

    def test_json_serialization_with_booleans(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test JSON serialization handles boolean values correctly."""
        mock_score = MagicMock(spec=Score)
        mock_score.evaluate.return_value = {
            "boolean_true": True,
            "boolean_false": False,
            "number": 42,
            "string": "test",
        }
        mock_importer.get_score.return_value = mock_score

        result = bridge.calculateScore("Test Score", '{"age": 70}')

        # Parse result and check types
        import json

        parsed = json.loads(result)

        assert parsed["results"]["boolean_true"] is True
        assert parsed["results"]["boolean_false"] is False
        assert parsed["results"]["number"] == 42
        assert parsed["results"]["string"] == "test"

    def test_json_serialization_with_none_values(
        self, bridge: ScoreManagerBridge, mock_importer: MagicMock
    ) -> None:
        """Test JSON serialization handles None values correctly."""
        mock_score = MagicMock(spec=Score)
        mock_score.evaluate.return_value = {"none_value": None, "valid_value": "test"}
        mock_importer.get_score.return_value = mock_score

        result = bridge.calculateScore("Test Score", '{"age": 70}')

        # Parse result and check types
        import json

        parsed = json.loads(result)

        assert parsed["results"]["none_value"] is None
        assert parsed["results"]["valid_value"] == "test"

    def test_score_directory_configuration(self, mock_importer: MagicMock) -> None:
        """Test that score directory is configured correctly."""
        with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
            mock_importer_class.return_value = mock_importer

            ScoreManagerBridge()

            # Should be called with score directory from resources
            mock_importer_class.assert_called_once()
            call_args = mock_importer_class.call_args[0]
            assert len(call_args) == 1
            assert isinstance(call_args[0], Path)
            assert call_args[0].name == "scores"

    def test_error_logging(self, bridge: ScoreManagerBridge, mock_importer: MagicMock) -> None:
        """Test that errors are properly logged."""
        mock_importer.get_available_scores.side_effect = Exception("Test error")

        with patch("cadicalc.gui.score_manager.logging") as mock_logging:
            bridge.getAvailableScores()
            mock_logging.error.assert_called()
