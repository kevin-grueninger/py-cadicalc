"""Comprehensive tests for the score import functionality."""

from pathlib import Path

import pytest

from cadicalc.score.core import Score
from cadicalc.score.importer import (
    ScoreImporter,
    ScoreImportError,
    ScoreMetadata,
    ScoreValidationError,
)


class TestScoreImporter:
    """Tests for the ScoreImporter class."""

    def test_init_with_valid_directory(self, tmp_path: Path) -> None:
        """Test initialization with a valid directory."""
        importer = ScoreImporter(tmp_path)
        assert importer.scores_directory == tmp_path
        assert importer._imported_scores == {}

    def test_init_with_invalid_directory(self, tmp_path: Path) -> None:
        """Test initialization with an invalid directory."""
        invalid_path = tmp_path / "nonexistent"
        with pytest.raises(FileNotFoundError):
            ScoreImporter(invalid_path)

    def test_init_with_file_instead_of_directory(self, tmp_path: Path) -> None:
        """Test initialization with a file instead of directory."""
        file_path = tmp_path / "test.txt"
        file_path.write_text("test")
        with pytest.raises(NotADirectoryError):
            ScoreImporter(file_path)

    def test_parse_metadata_from_comments(self, tmp_path: Path) -> None:
        """Test metadata parsing from comments."""
        content = """# CHA₂DS₂-VASc Score Calculation
# Description: Stroke risk assessment in atrial fibrillation
# Version: 1.0
# Author: Clinical Team
# Reference: https://doi.org/10.1378/chest.09-1584
# Online calculator: https://www.chadsvasc.org/

# Score calculation rules
age_valid: age >= 0 and age <= 120
"""
        importer = ScoreImporter(tmp_path)
        metadata = importer._parse_metadata_from_comments(content)

        assert metadata.name == "CHA₂DS₂-VASc Score Calculation"
        assert metadata.description == "Stroke risk assessment in atrial fibrillation"
        assert metadata.version == "1.0"
        assert metadata.author == "Clinical Team"
        assert metadata.reference == "https://doi.org/10.1378/chest.09-1584"
        assert metadata.online_calculator == "https://www.chadsvasc.org/"

    def test_parse_metadata_with_fallback_name(self, tmp_path: Path) -> None:
        """Test metadata parsing with fallback name from filename."""
        content = """# Score calculation rules
age_valid: age >= 0 and age <= 120
"""
        file_path = tmp_path / "test_score.txt"
        importer = ScoreImporter(tmp_path)
        metadata = importer._parse_metadata_from_comments(content, file_path)

        assert metadata.name == "Score calculation rules"

    def test_parse_metadata_with_filename_fallback(self, tmp_path: Path) -> None:
        """Test metadata parsing with filename as fallback when no comment titles."""
        content = """# PARAMETERS USED IN THIS SCORE:
# age: int
age_valid: age >= 0 and age <= 120
"""
        file_path = tmp_path / "test_score.txt"
        importer = ScoreImporter(tmp_path)
        metadata = importer._parse_metadata_from_comments(content, file_path)

        assert metadata.name == "Test Score"

    def test_extract_parameters_from_comments(self, tmp_path: Path) -> None:
        """Test parameter extraction from comments."""
        content = """# HAS-BLED Score Calculation
# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# systolic_blood_pressure: int     # Systolic blood pressure in mmHg
# arterial_hypertension: bool      # Hypertension diagnosis

# Individual HAS-BLED components
hypertension_score: arterial_hypertension
"""
        importer = ScoreImporter(tmp_path)
        parameters = importer._extract_parameters_from_comments(content)

        assert "age" in parameters
        assert "systolic_blood_pressure" in parameters
        assert "arterial_hypertension" in parameters

    def test_clean_content(self, tmp_path: Path) -> None:
        """Test content cleaning."""
        content = """# Score: Test Score
# Description: Test description
# Version: 1.0

# This is a rule comment
age_valid: age >= 0 and age <= 120
"""
        importer = ScoreImporter(tmp_path)
        cleaned = importer._clean_content(content)

        assert "Score: Test Score" not in cleaned
        assert "Description: Test description" not in cleaned
        assert "Version: 1.0" not in cleaned
        assert "# This is a rule comment" in cleaned
        assert "age_valid: age >= 0 and age <= 120" in cleaned

    def test_import_score_from_file(self, tmp_path: Path) -> None:
        """Test importing a score from a file."""
        score_content = """# CHA₂DS₂-VASc Score
# Description: Stroke risk assessment

# Parameter validation
age_valid: age >= 0 and age <= 120
sex_valid: sex == 0 or sex == 1

# Score calculation
chf_score: congestive_heart_failure
hypertension_score: arterial_hypertension
total_score: chf_score + hypertension_score
"""
        score_file = tmp_path / "chads_vasc.txt"
        score_file.write_text(score_content, encoding="utf-8")

        importer = ScoreImporter(tmp_path)
        score, metadata = importer.import_score_from_file(score_file)

        assert isinstance(score, Score)
        assert isinstance(metadata, ScoreMetadata)
        assert metadata.name == "CHA₂DS₂-VASc Score"
        assert metadata.description == "Stroke risk assessment"
        assert len(score.required_parameters) > 0
        assert len(score.functions) > 0

    def test_import_score_from_nonexistent_file(self, tmp_path: Path) -> None:
        """Test importing from a nonexistent file."""
        importer = ScoreImporter(tmp_path)
        nonexistent_file = tmp_path / "nonexistent.txt"

        with pytest.raises(FileNotFoundError):
            importer.import_score_from_file(nonexistent_file)

    def test_import_score_with_invalid_syntax(self, tmp_path: Path) -> None:
        """Test importing a score with invalid syntax."""
        invalid_content = """# Invalid Score
invalid_rule missing_colon age >= 18
"""
        score_file = tmp_path / "invalid.txt"
        score_file.write_text(invalid_content)

        importer = ScoreImporter(tmp_path)
        with pytest.raises(ScoreImportError):
            importer.import_score_from_file(score_file)

    def test_import_all_scores(self, tmp_path: Path) -> None:
        """Test importing all scores from directory."""
        # Create multiple score files
        score1_content = """# Score 1
age_valid: age >= 0 and age <= 120
"""
        score2_content = """# Score 2
weight_valid: weight >= 0 and weight <= 300
"""

        (tmp_path / "score1.txt").write_text(score1_content)
        (tmp_path / "score2.txt").write_text(score2_content)

        importer = ScoreImporter(tmp_path)
        scores = importer.import_all_scores()

        assert len(scores) == 2
        assert "Score 1" in scores
        assert "Score 2" in scores

        # Test that each score is properly imported
        score1, metadata1 = scores["Score 1"]
        assert isinstance(score1, Score)
        assert metadata1.name == "Score 1"

    def test_import_all_scores_with_invalid_files(self, tmp_path: Path) -> None:
        """Test importing all scores with some invalid files."""
        # Create valid and invalid score files
        valid_content = """# Valid Score
age_valid: age >= 0 and age <= 120
"""
        invalid_content = """# Invalid Score
invalid_rule missing_colon
"""

        (tmp_path / "valid.txt").write_text(valid_content)
        (tmp_path / "invalid.txt").write_text(invalid_content)

        importer = ScoreImporter(tmp_path)
        scores = importer.import_all_scores()

        # Should only import the valid score
        assert len(scores) == 1
        assert "Valid Score" in scores

    def test_validate_score_file(self, tmp_path: Path) -> None:
        """Test score file validation."""
        # Create valid score file
        valid_content = """# Valid Score
age_valid: age >= 0 and age <= 120
"""
        valid_file = tmp_path / "valid.txt"
        valid_file.write_text(valid_content)

        # Create invalid score file
        invalid_content = """# Invalid Score
invalid_rule missing_colon
"""
        invalid_file = tmp_path / "invalid.txt"
        invalid_file.write_text(invalid_content)

        importer = ScoreImporter(tmp_path)

        # Test valid file
        is_valid, error = importer.validate_score_file(valid_file)
        assert is_valid is True
        assert error is None

        # Test invalid file
        is_valid, error = importer.validate_score_file(invalid_file)
        assert is_valid is False
        assert error is not None

    def test_get_available_scores(self, tmp_path: Path) -> None:
        """Test getting available scores without importing."""
        score_content = """# Test Score
age_valid: age >= 0 and age <= 120
"""
        (tmp_path / "test.txt").write_text(score_content)

        importer = ScoreImporter(tmp_path)
        available = importer.get_available_scores()

        assert len(available) == 1
        assert "Test Score" in available

    def test_get_score_metadata(self, tmp_path: Path) -> None:
        """Test getting score metadata."""
        score_content = """# Test Score
# Description: Test description
age_valid: age >= 0 and age <= 120
"""
        (tmp_path / "test.txt").write_text(score_content)

        importer = ScoreImporter(tmp_path)
        importer.import_all_scores()

        metadata = importer.get_score_metadata("Test Score")
        assert metadata is not None
        assert metadata.name == "Test Score"
        assert metadata.description == "Test description"

        # Test nonexistent score
        metadata = importer.get_score_metadata("Nonexistent")
        assert metadata is None

    def test_get_score(self, tmp_path: Path) -> None:
        """Test getting a specific score."""
        score_content = """# Test Score
age_valid: age >= 0 and age <= 120
"""
        (tmp_path / "test.txt").write_text(score_content)

        importer = ScoreImporter(tmp_path)
        importer.import_all_scores()

        score = importer.get_score("Test Score")
        assert score is not None
        assert isinstance(score, Score)

        # Test nonexistent score
        score = importer.get_score("Nonexistent")
        assert score is None

    def test_reload_score(self, tmp_path: Path) -> None:
        """Test reloading a score."""
        initial_content = """# Test Score
age_valid: age >= 0 and age <= 120
"""
        score_file = tmp_path / "test.txt"
        score_file.write_text(initial_content)

        importer = ScoreImporter(tmp_path)
        importer.import_all_scores()

        # Modify the file
        modified_content = """# Test Score
age_valid: age >= 0 and age <= 120
weight_valid: weight >= 0 and weight <= 300
"""
        score_file.write_text(modified_content)

        # Reload the score
        success = importer.reload_score("Test Score")
        assert success is True

        # Verify the score was reloaded
        score = importer.get_score("Test Score")
        assert score is not None
        assert len(score.functions) >= 2  # Should have both age_valid and weight_valid

    def test_validate_score_with_dummy_data(self, tmp_path: Path) -> None:
        """Test score validation with dummy data."""
        score_content = """# Test Score
age_valid: age >= 0 and age <= 120
result: age_valid
"""
        score_file = tmp_path / "test.txt"
        score_file.write_text(score_content)

        importer = ScoreImporter(tmp_path)
        # Should not raise exception
        score, metadata = importer.import_score_from_file(score_file)
        assert score is not None
        assert metadata is not None


class TestScoreMetadata:
    """Tests for the ScoreMetadata class."""

    def test_to_dict(self) -> None:
        """Test conversion to dictionary."""
        metadata = ScoreMetadata(
            name="Test Score",
            description="Test description",
            output_description="Test output details",
            version="1.0",
            author="Test Author",
            reference="https://example.com",
            online_calculator="https://calculator.com",
            parameters=["age", "weight"],
            file_path="/path/to/file.txt",
        )

        result = metadata.to_dict()

        assert result["name"] == "Test Score"
        assert result["description"] == "Test description"
        assert result["output_description"] == "Test output details"
        assert result["version"] == "1.0"
        assert result["author"] == "Test Author"
        assert result["reference"] == "https://example.com"
        assert result["online_calculator"] == "https://calculator.com"
        assert result["parameters"] == ["age", "weight"]
        assert result["file_path"] == "/path/to/file.txt"

    def test_to_dict_with_none_values(self) -> None:
        """Test conversion to dictionary with None values."""
        metadata = ScoreMetadata(name="Test Score")
        result = metadata.to_dict()

        assert result["name"] == "Test Score"
        assert result["description"] is None
        assert result["output_description"] is None
        assert result["version"] is None


class TestScoreExceptions:
    """Tests for score-related exceptions."""

    def test_score_import_error(self) -> None:
        """Test ScoreImportError exception."""
        with pytest.raises(ScoreImportError):
            raise ScoreImportError("Test error")

    def test_score_validation_error(self) -> None:
        """Test ScoreValidationError exception."""
        with pytest.raises(ScoreValidationError):
            raise ScoreValidationError("Validation failed")

    def test_score_validation_error_inherits_from_import_error(self) -> None:
        """Test that ScoreValidationError inherits from ScoreImportError."""
        assert issubclass(ScoreValidationError, ScoreImportError)


class TestScoreIntegration:
    """Integration tests for the complete score import workflow."""

    def test_full_workflow_with_real_score(self, tmp_path: Path) -> None:
        """Test the full workflow with a realistic score."""
        chads_vasc_content = (
            "# CHA₂DS₂-VASc Score Calculation Rules\n"
            "# Refining Clinical Risk Stratification for Predicting Stroke\n"
            "# and Thromboembolism in Atrial Fibrillation\n"
            "# Reference: https://doi.org/10.1378/chest.09-1584\n\n"
            "# PARAMETERS USED IN THIS SCORE:\n"
            "# age: int                         # Patient age in years\n"
            "# sex: int                         # Sex (0 = Male, 1 = Female)\n"
            "# congestive_heart_failure: bool   # Congestive heart failure\n"
            "# arterial_hypertension: bool      # Hypertension\n"
            "# diabetes_mellitus: bool          # Diabetes mellitus\n"
            "# stroke: bool                     # Stroke/TIA/Thromboembolism history\n"
            "# vascular_disease: bool           # Vascular disease\n\n"
            "# Parameter validation rules\n"
            "age_valid: age >= 0 and age <= 120\n"
            "sex_valid: sex == 0 or sex == 1\n\n"
            "# Individual risk factor scoring rules\n"
            "chf_score: congestive_heart_failure\n"
            "hypertension_score: arterial_hypertension\n"
            "age_75_plus_score: age >= 75\n"
            "diabetes_score: diabetes_mellitus\n"
            "stroke_score: stroke * 2\n"
            "vascular_disease_score: vascular_disease\n"
            "age_65_to_74_score: age >= 65 and age < 75\n"
            "female_score: sex == 1\n\n"
            "# Total CHA₂DS₂-VASc score calculation\n"
            "total_score: chf_score + hypertension_score + age_75_plus_score +\n"
            "    diabetes_score + stroke_score + vascular_disease_score +\n"
            "    age_65_to_74_score + female_score\n\n"
            "# Risk stratification rules\n"
            "low_risk: total_score == 0\n"
            "intermediate_risk: total_score == 1\n"
            "high_risk: total_score >= 2\n"
        )

        score_file = tmp_path / "chads_vasc_rules.txt"
        score_file.write_text(chads_vasc_content, encoding="utf-8")

        importer = ScoreImporter(tmp_path)

        # Import the score
        score, metadata = importer.import_score_from_file(score_file)

        # Test metadata
        assert metadata.name == "CHA₂DS₂-VASc Score Calculation Rules"
        assert (
            metadata.description is not None
            and "Refining Clinical Risk Stratification" in metadata.description
        )
        assert metadata.reference == "https://doi.org/10.1378/chest.09-1584"
        assert metadata.parameters is not None and len(metadata.parameters) >= 7

        # Test score functionality
        assert len(score.functions) > 0
        assert len(score.required_parameters) > 0

        # Test score calculation
        test_params = {
            "age": 70,
            "sex": 1,  # Female
            "congestive_heart_failure": True,
            "arterial_hypertension": True,
            "diabetes_mellitus": False,
            "stroke": False,
            "vascular_disease": False,
        }

        results = score.evaluate(test_params)

        # Should have various calculated values
        assert "total_score" in results
        assert "chf_score" in results
        assert "hypertension_score" in results
        assert "female_score" in results

        # Check specific calculations
        assert results["chf_score"] is True
        assert results["hypertension_score"] is True
        assert results["female_score"] is True
        assert results["age_65_to_74_score"] is True
        assert results["age_75_plus_score"] is False

        # Total score should be 4 (CHF + HT + Age 65-74 + Female)
        assert results["total_score"] == 4

    def test_error_handling_with_malformed_files(self, tmp_path: Path) -> None:
        """Test error handling with various malformed score files."""
        test_cases = [
            ("empty.txt", ""),
            ("only_comments.txt", "# This is only a comment"),
            ("syntax_error.txt", "invalid_syntax without colon"),
            ("missing_colon.txt", "rule_name age >= 18"),
            ("unbalanced_parens.txt", "rule: (age >= 18"),
        ]

        importer = ScoreImporter(tmp_path)

        for filename, content in test_cases:
            score_file = tmp_path / filename
            score_file.write_text(content)

            with pytest.raises(ScoreImportError):
                importer.import_score_from_file(score_file)

    def test_force_reload_functionality(self, tmp_path: Path) -> None:
        """Test force reload functionality."""
        score_content = """# Test Score
age_valid: age >= 0 and age <= 120
"""
        (tmp_path / "test.txt").write_text(score_content)

        importer = ScoreImporter(tmp_path)

        # First import
        scores1 = importer.import_all_scores()
        assert len(scores1) == 1

        # Import again without force_reload (should use cached)
        scores2 = importer.import_all_scores(force_reload=False)
        assert scores1 is scores2  # Should be the same object

        # Import with force_reload
        scores3 = importer.import_all_scores(force_reload=True)
        assert len(scores3) == 1
        assert scores1 is not scores3  # Should be different objects
