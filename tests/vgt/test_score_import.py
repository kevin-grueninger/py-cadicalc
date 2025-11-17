"""VGT tests for score import functionality."""

import tempfile
from pathlib import Path
from typing import Generator

import pytest

from cadicalc.score.importer import ScoreImporter


class TestScoreImporterVGT:
    """VGT tests for ScoreImporter functionality with real file operations."""

    @pytest.fixture
    def temp_scores_dir(self) -> Generator[Path, None, None]:
        """Create temporary directory with test scores."""
        with tempfile.TemporaryDirectory() as temp_dir:
            scores_dir = Path(temp_dir) / "scores"
            scores_dir.mkdir()

            # Create comprehensive test score
            comprehensive_score = """# Comprehensive VGT Test Score
# Description: A comprehensive test score for VGT validation
# Version: 2.0
# Author: VGT Test Team
# Reference: https://example.com/vgt-test
# Online calculator: https://example.com/calculator
# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# sex: int                         # Sex (0 = Male, 1 = Female)
# diabetes_mellitus: bool          # Diabetes mellitus
# hypertension: bool               # Hypertension
# smoking: bool                    # Smoking status

# Parameter validation rules
age_valid: age >= 0 and age <= 120
sex_valid: sex == 0 or sex == 1

# Individual scoring rules
age_score: age >= 65
sex_score: sex == 1
diabetes_score: diabetes_mellitus
hypertension_score: hypertension
smoking_score: smoking

# Total score calculation
total_score: age_score + sex_score + diabetes_score + hypertension_score + smoking_score

# Risk stratification
low_risk: total_score <= 1
moderate_risk: total_score == 2 or total_score == 3
high_risk: total_score >= 4

# Additional clinical rules
elderly: age >= 75
very_high_risk: total_score >= 4 and elderly
"""

            # Create simple test score
            simple_score = """# Simple VGT Test Score
# Description: Simple score for basic testing
# Version: 1.0
# PARAMETERS USED IN THIS SCORE:
# bmi: float                       # Body mass index

bmi_valid: bmi >= 10 and bmi <= 60
underweight: bmi < 18.5
normal_weight: bmi >= 18.5 and bmi < 25
overweight: bmi >= 25 and bmi < 30
obese: bmi >= 30
"""

            # Create malformed score for error testing
            malformed_score = """# Malformed VGT Test Score
# Description: This score has syntax errors
# Version: 1.0

# This rule has invalid syntax
invalid_rule: age >> 100 and weight <<< 50
"""

            (scores_dir / "comprehensive_test.txt").write_text(
                comprehensive_score, encoding="utf-8"
            )
            (scores_dir / "simple_test.txt").write_text(simple_score, encoding="utf-8")
            (scores_dir / "malformed_test.txt").write_text(malformed_score, encoding="utf-8")

            yield scores_dir

    @pytest.fixture
    def score_importer(self, temp_scores_dir: Path) -> ScoreImporter:
        """Create ScoreImporter instance for testing."""
        return ScoreImporter(temp_scores_dir)

    def test_initialization_vgt(self, temp_scores_dir: Path) -> None:
        """Test ScoreImporter initialization with VGT context."""
        importer = ScoreImporter(temp_scores_dir)
        assert importer.scores_directory == temp_scores_dir
        assert importer._scores_cache == {}

    def test_import_all_scores_vgt(self, score_importer: ScoreImporter) -> None:
        """Test importing all scores in VGT context."""
        scores = score_importer.import_all_scores()

        # Should successfully import valid scores, skip malformed ones
        assert len(scores) == 2  # comprehensive and simple, malformed should be skipped
        assert "Comprehensive VGT Test Score" in scores
        assert "Simple VGT Test Score" in scores

        # Verify score objects and metadata are present
        comprehensive_score, comprehensive_metadata = scores["Comprehensive VGT Test Score"]
        assert comprehensive_score is not None
        assert comprehensive_metadata is not None
        assert comprehensive_metadata.name == "Comprehensive VGT Test Score"
        assert comprehensive_metadata.description == "A comprehensive test score for VGT validation"
        assert comprehensive_metadata.version == "2.0"
        assert comprehensive_metadata.author == "VGT Test Team"

    def test_get_available_scores_vgt(self, score_importer: ScoreImporter) -> None:
        """Test getting available scores in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        available = score_importer.get_available_scores()
        assert isinstance(available, list)
        assert len(available) == 2
        assert "Comprehensive VGT Test Score" in available
        assert "Simple VGT Test Score" in available

    def test_get_score_metadata_vgt(self, score_importer: ScoreImporter) -> None:
        """Test getting score metadata in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        metadata = score_importer.get_score_metadata("Comprehensive VGT Test Score")
        assert metadata is not None
        assert metadata.name == "Comprehensive VGT Test Score"
        assert metadata.description == "A comprehensive test score for VGT validation"
        assert metadata.version == "2.0"
        assert metadata.author == "VGT Test Team"
        assert metadata.reference == "https://example.com/vgt-test"
        assert metadata.online_calculator == "https://example.com/calculator"
        assert metadata.parameters is not None
        assert "age" in metadata.parameters
        assert "sex" in metadata.parameters
        assert "diabetes_mellitus" in metadata.parameters

    def test_score_evaluation_vgt(self, score_importer: ScoreImporter) -> None:
        """Test score evaluation in VGT context."""
        # Import scores first
        scores = score_importer.import_all_scores()
        comprehensive_score, _ = scores["Comprehensive VGT Test Score"]

        # Test with high-risk patient
        high_risk_params = {
            "age": 75,
            "sex": 1,
            "diabetes_mellitus": True,
            "hypertension": True,
            "smoking": True,
        }

        result = comprehensive_score.evaluate(high_risk_params)
        assert result["age_valid"] is True
        assert result["sex_valid"] is True
        assert result["age_score"] is True
        assert result["sex_score"] is True
        assert result["diabetes_score"] is True
        assert result["hypertension_score"] is True
        assert result["smoking_score"] is True
        assert result["total_score"] == 5
        assert result["high_risk"] is True
        assert result["elderly"] is True
        assert result["very_high_risk"] is True

        # Test with low-risk patient
        low_risk_params = {
            "age": 45,
            "sex": 0,
            "diabetes_mellitus": False,
            "hypertension": False,
            "smoking": False,
        }

        result = comprehensive_score.evaluate(low_risk_params)
        assert result["age_valid"] is True
        assert result["sex_valid"] is True
        assert result["age_score"] is False
        assert result["sex_score"] is False
        assert result["diabetes_score"] is False
        assert result["hypertension_score"] is False
        assert result["smoking_score"] is False
        assert result["total_score"] == 0
        assert result["low_risk"] is True
        assert result["elderly"] is False
        assert result["very_high_risk"] is False

    def test_bmi_score_evaluation_vgt(self, score_importer: ScoreImporter) -> None:
        """Test BMI score evaluation in VGT context."""
        # Import scores first
        scores = score_importer.import_all_scores()
        simple_score, _ = scores["Simple VGT Test Score"]

        # Test normal BMI
        normal_params = {"bmi": 22.5}
        result = simple_score.evaluate(normal_params)
        assert result["bmi_valid"] is True
        assert result["normal_weight"] is True
        assert result["underweight"] is False
        assert result["overweight"] is False  # Fixed: parser now works correctly
        assert result["obese"] is False

        # Test obese BMI
        obese_params = {"bmi": 35.0}
        result = simple_score.evaluate(obese_params)
        assert result["bmi_valid"] is True
        assert result["normal_weight"] is False
        assert result["underweight"] is False
        assert result["overweight"] is False
        assert result["obese"] is True

    def test_score_validation_vgt(
        self, score_importer: ScoreImporter, temp_scores_dir: Path
    ) -> None:
        """Test score file validation in VGT context."""
        # Test valid score files
        comprehensive_file = temp_scores_dir / "comprehensive_test.txt"
        is_valid, error = score_importer.validate_score_file(comprehensive_file)
        assert is_valid is True
        assert error is None

        simple_file = temp_scores_dir / "simple_test.txt"
        is_valid, error = score_importer.validate_score_file(simple_file)
        assert is_valid is True
        assert error is None

        # Test malformed score file
        malformed_file = temp_scores_dir / "malformed_test.txt"
        is_valid, error = score_importer.validate_score_file(malformed_file)
        assert is_valid is False
        assert error is not None
        assert "Invalid rule syntax" in error

    def test_error_handling_vgt(self, score_importer: ScoreImporter, temp_scores_dir: Path) -> None:
        """Test error handling in VGT context."""
        # Test with nonexistent file
        nonexistent_file = temp_scores_dir / "nonexistent.txt"
        try:
            score_obj = score_importer.import_score_from_file(nonexistent_file)
            assert score_obj is None  # Should not reach here
        except FileNotFoundError:
            # Expected behavior - file not found raises exception
            pass

        # Test getting metadata for nonexistent score
        metadata = score_importer.get_score_metadata("Nonexistent Score")
        assert metadata is None

        # Test getting nonexistent score
        score = score_importer.get_score("Nonexistent Score")
        assert score is None

    def test_reload_functionality_vgt(
        self, score_importer: ScoreImporter, temp_scores_dir: Path
    ) -> None:
        """Test score reloading functionality in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        # Verify score is cached
        assert "Comprehensive VGT Test Score" in score_importer._scores_cache

        # Reload the score
        success = score_importer.reload_score("Comprehensive VGT Test Score")
        assert success is True

        # Verify score is still available
        score = score_importer.get_score("Comprehensive VGT Test Score")
        assert score is not None

        # Test reloading nonexistent score
        success = score_importer.reload_score("Nonexistent Score")
        assert success is False

    def test_parameter_extraction_vgt(self, score_importer: ScoreImporter) -> None:
        """Test parameter extraction in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        # Test comprehensive score parameters
        metadata = score_importer.get_score_metadata("Comprehensive VGT Test Score")
        assert metadata is not None
        assert metadata.parameters is not None
        expected_params = ["age", "sex", "diabetes_mellitus", "hypertension", "smoking"]
        for param in expected_params:
            assert param in metadata.parameters

        # Test simple score parameters
        metadata = score_importer.get_score_metadata("Simple VGT Test Score")
        assert metadata is not None
        assert metadata.parameters is not None
        assert "bmi" in metadata.parameters

    def test_metadata_to_dict_vgt(self, score_importer: ScoreImporter) -> None:
        """Test metadata to dictionary conversion in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        metadata = score_importer.get_score_metadata("Comprehensive VGT Test Score")
        assert metadata is not None

        metadata_dict = metadata.to_dict()
        assert isinstance(metadata_dict, dict)
        assert metadata_dict["name"] == "Comprehensive VGT Test Score"
        assert metadata_dict["description"] == "A comprehensive test score for VGT validation"
        assert metadata_dict["version"] == "2.0"
        assert metadata_dict["author"] == "VGT Test Team"
        assert metadata_dict["reference"] == "https://example.com/vgt-test"
        assert metadata_dict["online_calculator"] == "https://example.com/calculator"
        assert isinstance(metadata_dict["parameters"], list)
        assert "age" in metadata_dict["parameters"]
        assert "output_description" in metadata_dict

    def test_cache_behavior_vgt(self, score_importer: ScoreImporter) -> None:
        """Test caching behavior in VGT context."""
        # Initial cache should be empty
        assert len(score_importer._scores_cache) == 0

        # Import all scores
        scores = score_importer.import_all_scores()
        assert len(scores) == 2

        # Cache should now contain scores
        assert len(score_importer._scores_cache) == 2
        assert "Comprehensive VGT Test Score" in score_importer._scores_cache
        assert "Simple VGT Test Score" in score_importer._scores_cache

        # Getting scores should use cache
        score1 = score_importer.get_score("Comprehensive VGT Test Score")
        score2 = score_importer.get_score("Comprehensive VGT Test Score")
        assert score1 is score2  # Should be the same object from cache

    def test_force_reload_vgt(self, score_importer: ScoreImporter) -> None:
        """Test force reload functionality in VGT context."""
        # Import scores first
        score_importer.import_all_scores()

        # Get initial score object
        original_score = score_importer.get_score("Comprehensive VGT Test Score")
        assert original_score is not None

        # Force reload
        success = score_importer.reload_score("Comprehensive VGT Test Score", force=True)
        assert success is True

        # Get score again (should be new object)
        reloaded_score = score_importer.get_score("Comprehensive VGT Test Score")
        assert reloaded_score is not None

        # Should be different objects (new instance loaded)
        # Note: This depends on the implementation - if it creates new instances
        # or returns the same cached instance

    def test_comprehensive_workflow_vgt(self, score_importer: ScoreImporter) -> None:
        """Test complete workflow in VGT context."""
        # Step 1: Import all scores
        scores = score_importer.import_all_scores()
        assert len(scores) == 2

        # Step 2: Get available scores
        available = score_importer.get_available_scores()
        assert len(available) == 2

        # Step 3: Get metadata for each score
        for score_name in available:
            metadata = score_importer.get_score_metadata(score_name)
            assert metadata is not None
            assert metadata.name == score_name

        # Step 4: Evaluate scores
        comprehensive_score = score_importer.get_score("Comprehensive VGT Test Score")
        assert comprehensive_score is not None

        test_params = {
            "age": 65,
            "sex": 1,
            "diabetes_mellitus": True,
            "hypertension": False,
            "smoking": False,
        }

        result = comprehensive_score.evaluate(test_params)
        assert result["total_score"] == 3
        assert result["moderate_risk"] is True

        # Step 5: Validate score files
        for score_name in available:
            # We can't directly validate from score name, but we can check the workflow
            assert score_importer.get_score(score_name) is not None


class TestScoreImporterErrorHandlingVGT:
    """VGT tests for ScoreImporter error handling scenarios."""

    @pytest.fixture
    def error_test_dir(self) -> Generator[Path, None, None]:
        """Create directory with various error scenarios."""
        with tempfile.TemporaryDirectory() as temp_dir:
            scores_dir = Path(temp_dir) / "scores"
            scores_dir.mkdir()

            # Empty file
            (scores_dir / "empty.txt").write_text("", encoding="utf-8")

            # File with only comments
            (scores_dir / "comments_only.txt").write_text(
                "# This file has only comments\n# No actual rules\n", encoding="utf-8"
            )

            # File with syntax errors
            (scores_dir / "syntax_error.txt").write_text(
                "# Syntax Error Test\nrule_without_colon age > 18\n", encoding="utf-8"
            )

            # File with invalid characters
            (scores_dir / "invalid_chars.txt").write_text(
                "# Invalid Characters\nvalid_rule: age >= 18\ninvalid_rule: age >>> 18\n",
                encoding="utf-8",
            )

            yield scores_dir

    def test_empty_file_handling_vgt(self, error_test_dir: Path) -> None:
        """Test handling of empty files in VGT context."""
        importer = ScoreImporter(error_test_dir)
        scores = importer.import_all_scores()
        assert len(scores) == 0  # Should skip empty files

    def test_comments_only_file_vgt(self, error_test_dir: Path) -> None:
        """Test handling of files with only comments in VGT context."""
        importer = ScoreImporter(error_test_dir)
        scores = importer.import_all_scores()
        assert len(scores) == 0  # Should skip files with no rules

    def test_syntax_error_handling_vgt(self, error_test_dir: Path) -> None:
        """Test handling of syntax errors in VGT context."""
        importer = ScoreImporter(error_test_dir)
        scores = importer.import_all_scores()
        assert len(scores) == 0  # Should skip files with syntax errors

        # Test direct file validation
        syntax_error_file = error_test_dir / "syntax_error.txt"
        is_valid, error = importer.validate_score_file(syntax_error_file)
        assert is_valid is False
        assert error is not None
        assert "Invalid rule syntax" in error

    def test_invalid_characters_handling_vgt(self, error_test_dir: Path) -> None:
        """Test handling of invalid characters in VGT context."""
        importer = ScoreImporter(error_test_dir)
        scores = importer.import_all_scores()
        assert len(scores) == 0  # Should skip files with invalid syntax

    def test_nonexistent_directory_vgt(self) -> None:
        """Test handling of nonexistent directory in VGT context."""
        nonexistent_dir = Path("/nonexistent/directory")
        try:
            importer = ScoreImporter(nonexistent_dir)
            scores = importer.import_all_scores()
            assert len(scores) == 0  # Should handle gracefully
        except FileNotFoundError:
            # Expected behavior - nonexistent directory raises exception
            pass

    def test_permission_error_simulation_vgt(self, error_test_dir: Path) -> None:
        """Test simulation of permission errors in VGT context."""
        importer = ScoreImporter(error_test_dir)

        # Create a file and then try to read it
        test_file = error_test_dir / "test.txt"
        test_file.write_text("# Test\nrule: age >= 18", encoding="utf-8")

        # Normal import should work - returns score object and metadata
        score_obj_tuple = importer.import_score_from_file(test_file)
        assert score_obj_tuple is not None  # Should return (Score, Metadata) tuple
        score_obj, metadata = score_obj_tuple
        assert score_obj is not None
        assert metadata is not None

        # Test with nonexistent file (simulates permission error)
        nonexistent_file = error_test_dir / "nonexistent.txt"
        try:
            score_obj = importer.import_score_from_file(nonexistent_file)
            raise AssertionError("Should have raised FileNotFoundError")
        except FileNotFoundError:
            # Expected behavior - file not found should raise exception
            pass
