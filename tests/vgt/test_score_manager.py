"""VGT tests for score management functionality."""

import json
import tempfile
from pathlib import Path
from typing import Generator
from unittest.mock import MagicMock, patch

import pytest
from PySide6.QtCore import QObject
from pytestqt.qtbot import QtBot

from cadicalc.gui.score_manager import ScoreManagerBridge
from cadicalc.score.importer import ScoreImporter, ScoreMetadata


class TestScoreManagerBridgeVGT:
    """VGT tests for ScoreManagerBridge QML integration."""

    @pytest.fixture
    def qtbot(self, qtbot: QtBot) -> QtBot:
        """Return qtbot fixture for GUI testing."""
        return qtbot

    @pytest.fixture
    def mock_score_importer(self) -> Generator[MagicMock, None, None]:
        """Mock ScoreImporter for testing."""
        with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
            mock_importer = MagicMock(spec=ScoreImporter)
            mock_importer_class.return_value = mock_importer
            yield mock_importer

    @pytest.fixture
    def score_bridge(self, qtbot: QtBot, mock_score_importer: MagicMock) -> ScoreManagerBridge:
        """Create ScoreManagerBridge instance for testing."""
        bridge = ScoreManagerBridge()
        # ScoreManagerBridge is QObject, not QWidget, so we don't add it to qtbot
        return bridge

    def test_bridge_initialization(self, score_bridge: ScoreManagerBridge, qtbot: QtBot) -> None:
        """Test that ScoreManagerBridge initializes correctly."""
        assert isinstance(score_bridge, QObject)
        assert hasattr(score_bridge, "scoresChanged")
        assert hasattr(score_bridge, "scoreImported")
        assert hasattr(score_bridge, "scoreImportError")

    def test_get_available_scores_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test getting available scores through QML interface."""
        # Mock the importer response
        mock_score_importer.get_available_scores.return_value = [
            "CHA₂DS₂-VASc Score Calculation Rules",
            "HAS-BLED Score Calculation Rules",
            "SMART Score Calculation Rules",
        ]

        # Test the slot call
        with qtbot.waitSignal(score_bridge.scoresChanged, timeout=10, raising=False):
            result = score_bridge.getAvailableScores()

        assert isinstance(result, list)
        assert len(result) == 3
        assert "CHA₂DS₂-VASc Score Calculation Rules" in result
        assert "HAS-BLED Score Calculation Rules" in result
        assert "SMART Score Calculation Rules" in result

    def test_import_all_scores_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test importing all scores through QML interface."""
        # Mock no scores initially loaded, so import_all_scores gets called
        mock_score_importer.get_available_scores.return_value = []
        mock_score_importer.import_all_scores.return_value = {
            "Test Score": (MagicMock(), MagicMock())
        }

        # Test the slot call
        with qtbot.waitSignal(score_bridge.scoresChanged, timeout=10, raising=False):
            result = score_bridge.importAllScores()

        assert result is True
        mock_score_importer.import_all_scores.assert_called_once()

    def test_calculate_score_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test calculating a score through QML interface."""
        # Mock score object
        mock_score = MagicMock()
        mock_score.evaluate.return_value = {
            "total_score": 3,
            "high_risk": True,
            "age_score": 1,
            "sex_score": 1,
            "diabetes_score": 1,
        }
        mock_score_importer.get_score.return_value = mock_score

        # Test parameters
        test_params = {"age": 75, "sex": 1, "diabetes_mellitus": True}

        # Test the slot call
        result_json = score_bridge.calculateScore("Test Score", json.dumps(test_params))
        result = json.loads(result_json)

        assert result["success"] is True
        assert result["score_name"] == "Test Score"
        assert "results" in result
        assert result["results"]["total_score"] == 3
        assert result["results"]["high_risk"] is True

    def test_get_score_metadata_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test getting score metadata through QML interface."""
        # Mock metadata
        mock_metadata = ScoreMetadata(
            name="Test Score",
            description="Test description",
            output_description="Test output",
            version="1.0",
            author="Test Author",
            reference="https://example.com",
            parameters=["age", "sex", "diabetes_mellitus"],
        )
        mock_score_importer.get_score_metadata.return_value = mock_metadata

        # Test the slot call
        result_json = score_bridge.getScoreMetadata("Test Score")
        result = json.loads(result_json)

        assert result["name"] == "Test Score"
        assert result["description"] == "Test description"
        assert result["output_description"] == "Test output"
        assert result["version"] == "1.0"
        assert result["author"] == "Test Author"
        assert result["reference"] == "https://example.com"
        assert result["parameters"] == ["age", "sex", "diabetes_mellitus"]

    def test_signal_emission_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test that signals are emitted correctly."""
        # Test scoreImported signal
        with qtbot.waitSignal(score_bridge.scoreImported, timeout=10) as blocker:
            score_bridge.scoreImported.emit("Test Score")

        assert blocker.signal_triggered
        assert blocker.args == ["Test Score"]

        # Test scoreImportError signal
        with qtbot.waitSignal(score_bridge.scoreImportError, timeout=10) as blocker:
            score_bridge.scoreImportError.emit("Test Score", "Error message")

        assert blocker.signal_triggered
        assert blocker.args == ["Test Score", "Error message"]

    def test_error_handling_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test error handling in VGT context."""
        # Mock error in get_available_scores
        mock_score_importer.get_available_scores.side_effect = Exception("Test error")

        result = score_bridge.getAvailableScores()
        assert result == []

        # Mock error in calculateScore
        mock_score_importer.get_score.return_value = None

        result_json = score_bridge.calculateScore("Nonexistent", '{"age": 70}')
        result = json.loads(result_json)
        assert "error" in result
        assert "Score not found" in result["error"]

    def test_validate_score_vgt(self, qtbot: QtBot) -> None:
        """Test score validation through QML interface."""
        # Create a real ScoreManagerBridge without mocking for this test
        bridge = ScoreManagerBridge()

        # Test validation with a real score that should pass
        result = bridge.validateScore("CHA₂DS₂-VASc Score Calculation Rules")
        assert result is True

        # Test validation with a non-existent score
        result = bridge.validateScore("Non-existent Score")
        assert result is False

    def test_reload_score_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test reloading a score through QML interface."""
        # Mock successful reload
        mock_score_importer.reload_score.return_value = True

        with qtbot.waitSignal(score_bridge.scoresChanged, timeout=10, raising=False):
            result = score_bridge.reloadScore("Test Score")

        assert result is True
        mock_score_importer.reload_score.assert_called_once_with("Test Score")

    def test_json_serialization_vgt(
        self, score_bridge: ScoreManagerBridge, mock_score_importer: MagicMock, qtbot: QtBot
    ) -> None:
        """Test JSON serialization in VGT context."""
        # Mock score with various data types
        mock_score = MagicMock()
        mock_score.evaluate.return_value = {
            "boolean_true": True,
            "boolean_false": False,
            "integer": 42,
            "float": 3.14,
            "string": "test",
            "none_value": None,
            "list": [1, 2, 3],
            "dict": {"key": "value"},
        }
        mock_score_importer.get_score.return_value = mock_score

        result_json = score_bridge.calculateScore("Test Score", '{"param": "value"}')
        result = json.loads(result_json)

        assert result["success"] is True
        assert result["results"]["boolean_true"] is True
        assert result["results"]["boolean_false"] is False
        assert result["results"]["integer"] == 42
        assert result["results"]["float"] == pytest.approx(3.14)
        assert result["results"]["string"] == "test"
        assert result["results"]["none_value"] is None
        assert result["results"]["list"] == [1, 2, 3]
        assert result["results"]["dict"] == {"key": "value"}


class TestScoreImporterVGT:
    """VGT tests for ScoreImporter functionality."""

    @pytest.fixture
    def temp_scores_dir(self) -> Generator[Path, None, None]:
        """Create temporary directory with test scores."""
        with tempfile.TemporaryDirectory() as temp_dir:
            scores_dir = Path(temp_dir) / "scores"
            scores_dir.mkdir()

            # Create test score files
            score_content = """# Simple Test Score
# Description: A simple test score for VGT testing
# Version: 1.0
# Author: VGT Test
# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# sex: int                         # Sex (0 = Male, 1 = Female)

# Parameter validation
age_valid: age >= 0 and age <= 120
sex_valid: sex == 0 or sex == 1

# Simple score calculation
age_score: age >= 65
sex_score: sex == 1
total_score: age_score + sex_score

# Risk assessment
low_risk: total_score == 0
moderate_risk: total_score == 1
high_risk: total_score >= 2
"""

            (scores_dir / "simple_test.txt").write_text(score_content, encoding="utf-8")

            yield scores_dir

    @pytest.fixture
    def score_importer(self, temp_scores_dir: Path) -> ScoreImporter:
        """Create ScoreImporter instance for testing."""
        return ScoreImporter(temp_scores_dir)

    def test_import_real_scores_vgt(self, score_importer: ScoreImporter) -> None:
        """Test importing real scores for VGT testing."""
        scores = score_importer.import_all_scores()

        assert len(scores) == 1
        assert "Simple Test Score" in scores

        score_obj, metadata = scores["Simple Test Score"]
        assert score_obj is not None
        assert metadata is not None
        assert metadata.name == "Simple Test Score"
        assert metadata.description == "A simple test score for VGT testing"
        assert metadata.version == "1.0"
        assert metadata.author == "VGT Test"

    def test_score_evaluation_vgt(self, score_importer: ScoreImporter) -> None:
        """Test score evaluation for VGT testing."""
        scores = score_importer.import_all_scores()
        score_obj, _ = scores["Simple Test Score"]

        # Test with valid parameters
        test_params = {"age": 70, "sex": 1}
        result = score_obj.evaluate(test_params)

        # Check that we get a result (the actual result format depends on the implementation)
        assert result is not None
        assert isinstance(result, dict)

        # Check that we have some rule evaluations
        assert len(result) > 0
        assert result["sex_valid"] is True
        assert result["age_score"] is True
        assert result["sex_score"] is True
        assert result["total_score"] == 2
        assert result["high_risk"] is True

    def test_metadata_extraction_vgt(self, score_importer: ScoreImporter) -> None:
        """Test metadata extraction for VGT testing."""
        metadata = score_importer.get_score_metadata("Simple Test Score")

        assert metadata is not None
        assert metadata.name == "Simple Test Score"
        assert metadata.description == "A simple test score for VGT testing"
        assert metadata.version == "1.0"
        assert metadata.author == "VGT Test"
        assert metadata.parameters is not None
        assert "age" in metadata.parameters
        assert "sex" in metadata.parameters

    def test_available_scores_vgt(self, score_importer: ScoreImporter) -> None:
        """Test getting available scores for VGT testing."""
        available = score_importer.get_available_scores()

        assert isinstance(available, list)
        assert len(available) == 1
        assert "Simple Test Score" in available

    def test_score_validation_vgt(
        self, score_importer: ScoreImporter, temp_scores_dir: Path
    ) -> None:
        """Test score validation for VGT testing."""
        # Test valid score file
        score_file = temp_scores_dir / "simple_test.txt"
        is_valid, error = score_importer.validate_score_file(score_file)

        assert is_valid is True
        assert error is None

        # Test invalid score file
        invalid_content = """# Invalid Score
invalid_rule_syntax: this is not valid
"""
        invalid_file = temp_scores_dir / "invalid.txt"
        invalid_file.write_text(invalid_content, encoding="utf-8")

        is_valid, error = score_importer.validate_score_file(invalid_file)

        assert is_valid is False
        assert error is not None
        assert "Invalid rule syntax" in error


class TestScoreIntegrationVGT:
    """VGT integration tests for complete score workflow."""

    @pytest.fixture
    def qtbot(self, qtbot: QtBot) -> QtBot:
        """Return qtbot fixture for GUI testing."""
        return qtbot

    @pytest.fixture
    def temp_scores_dir(self) -> Generator[Path, None, None]:
        """Create temporary directory with multiple test scores."""
        with tempfile.TemporaryDirectory() as temp_dir:
            scores_dir = Path(temp_dir) / "scores"
            scores_dir.mkdir()

            # Create multiple test score files
            chads_content = """# CHADS-VASc Test Score
# Description: Simplified CHADS-VASc for testing
# Version: 1.0
# PARAMETERS USED IN THIS SCORE:
# age: int
# sex: int
# diabetes_mellitus: bool

age_valid: age >= 0 and age <= 120
sex_valid: sex == 0 or sex == 1
age_score: age >= 65
sex_score: sex == 1
diabetes_score: diabetes_mellitus
total_score: age_score + sex_score + diabetes_score
"""

            has_bled_content = """# HAS-BLED Test Score
# Description: Simplified HAS-BLED for testing
# Version: 1.0
# PARAMETERS USED IN THIS SCORE:
# age: int
# hypertension: bool
# stroke: bool

age_valid: age >= 0 and age <= 120
age_score: age >= 65
hypertension_score: hypertension
stroke_score: stroke
total_score: age_score + hypertension_score + stroke_score
"""

            (scores_dir / "chads_test.txt").write_text(chads_content, encoding="utf-8")
            (scores_dir / "has_bled_test.txt").write_text(has_bled_content, encoding="utf-8")

            yield scores_dir

    def test_complete_workflow_vgt(self, temp_scores_dir: Path, qtbot: QtBot) -> None:
        """Test complete workflow from import to calculation."""
        # Mock the ScoreImporter to use our test directory
        with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
            real_importer = ScoreImporter(temp_scores_dir)
            mock_importer_class.return_value = real_importer

            # Create bridge (QObject, not QWidget)
            bridge = ScoreManagerBridge()

            # Test getting available scores
            available = bridge.getAvailableScores()
            assert len(available) == 2
            assert "CHADS-VASc Test Score" in available
            assert "HAS-BLED Test Score" in available

            # Test calculating CHADS-VASc score
            chads_params = {"age": 75, "sex": 1, "diabetes_mellitus": True}

            result_json = bridge.calculateScore("CHADS-VASc Test Score", json.dumps(chads_params))
            result = json.loads(result_json)

            assert result["success"] is True
            assert result["score_name"] == "CHADS-VASc Test Score"
            assert result["results"]["total_score"] == 3

            # Test getting metadata
            metadata_json = bridge.getScoreMetadata("CHADS-VASc Test Score")
            metadata = json.loads(metadata_json)

            assert metadata["name"] == "CHADS-VASc Test Score"
            assert metadata["description"] == "Simplified CHADS-VASc for testing"
            assert metadata["version"] == "1.0"

    def test_error_handling_integration_vgt(self, temp_scores_dir: Path, qtbot: QtBot) -> None:
        """Test error handling in complete workflow."""
        with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
            real_importer = ScoreImporter(temp_scores_dir)
            mock_importer_class.return_value = real_importer

            bridge = ScoreManagerBridge()

            # Test calculating nonexistent score
            result_json = bridge.calculateScore("Nonexistent Score", '{"age": 70}')
            result = json.loads(result_json)

            assert "error" in result
            assert "Score not found" in result["error"]

            # Test invalid JSON parameters
            result_json = bridge.calculateScore("CHADS-VASc Test Score", "invalid json")
            result = json.loads(result_json)

            assert "error" in result
            assert "Invalid JSON" in result["error"]

    def test_multiple_scores_calculation_vgt(self, temp_scores_dir: Path, qtbot: QtBot) -> None:
        """Test calculating multiple scores in sequence."""
        with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
            real_importer = ScoreImporter(temp_scores_dir)
            mock_importer_class.return_value = real_importer

            bridge = ScoreManagerBridge()

            # Test CHADS-VASc
            chads_params = {"age": 75, "sex": 1, "diabetes_mellitus": True}
            chads_result = json.loads(
                bridge.calculateScore("CHADS-VASc Test Score", json.dumps(chads_params))
            )

            assert chads_result["success"] is True
            assert chads_result["results"]["total_score"] == 3

            # Test HAS-BLED
            has_bled_params = {"age": 75, "hypertension": True, "stroke": False}
            has_bled_result = json.loads(
                bridge.calculateScore("HAS-BLED Test Score", json.dumps(has_bled_params))
            )

            assert has_bled_result["success"] is True
            assert has_bled_result["results"]["total_score"] == 2
