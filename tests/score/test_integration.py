"""Integration test for the complete score parsing workflow."""

import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from cadicalc.gui.score_manager import ScoreManagerBridge
from cadicalc.score.importer import ScoreImporter


class TestScoreParsingIntegration:
    """Integration tests for the complete score parsing workflow."""

    def test_complete_score_workflow(self) -> None:
        """Test the complete workflow from file import to GUI calculation."""
        # Create a temporary directory with score files
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create a sample score file
            score_content = """# CHA₂DS₂-VASc Score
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

# Parameter validation
age_valid: age >= 0 and age <= 120
sex_valid: sex == 0 or sex == 1

# Individual risk factor scoring rules
chf_score: congestive_heart_failure
hypertension_score: arterial_hypertension
age_75_plus_score: age >= 75
diabetes_score: diabetes_mellitus
stroke_score: stroke * 2
vascular_disease_score: vascular_disease
age_65_to_74_score: age >= 65 and age < 75
female_score: sex == 1

# Total CHA₂DS₂-VASc score calculation
total_score: chf_score + hypertension_score + age_75_plus_score + diabetes_score + stroke_score + vascular_disease_score + age_65_to_74_score + female_score
"""

            score_file = temp_path / "chads_vasc.txt"
            score_file.write_text(score_content, encoding="utf-8")

            # Test 1: ScoreImporter can import the score
            importer = ScoreImporter(temp_path)
            scores = importer.import_all_scores()

            assert len(scores) == 1
            assert "CHA₂DS₂-VASc Score" in scores

            score, metadata = scores["CHA₂DS₂-VASc Score"]
            assert metadata.name == "CHA₂DS₂-VASc Score"
            assert metadata.description == "Stroke risk assessment in atrial fibrillation"
            assert metadata.version == "1.0"
            assert metadata.author == "Clinical Team"
            assert metadata.reference == "https://doi.org/10.1378/chest.09-1584"

            # Test 2: Score calculation works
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
            assert results["total_score"] == 4  # CHF + HT + Age 65-74 + Female

            # Test 3: GUI bridge integration
            with patch("cadicalc.gui.score_manager.ScoreImporter") as mock_importer_class:
                mock_importer_class.return_value = importer

                bridge = ScoreManagerBridge()

                # Test getting available scores
                available = bridge.getAvailableScores()
                assert "CHA₂DS₂-VASc Score" in available

                # Test getting metadata
                metadata_json = bridge.getScoreMetadata("CHA₂DS₂-VASc Score")
                metadata_dict = json.loads(metadata_json)
                assert metadata_dict["name"] == "CHA₂DS₂-VASc Score"
                assert (
                    metadata_dict["description"] == "Stroke risk assessment in atrial fibrillation"
                )

                # Test score calculation through GUI
                gui_test_params = {
                    "age": 70,
                    "sex": 1,  # Female
                    "congestive_heart_failure": True,
                    "arterial_hypertension": True,
                    "diabetes_mellitus": False,
                    "stroke": False,
                    "vascular_disease": False,
                }
                result_json = bridge.calculateScore(
                    "CHA₂DS₂-VASc Score", json.dumps(gui_test_params)
                )
                result = json.loads(result_json)

                assert result["results"]["total_score"] == 4
                assert result["results"]["chf_score"] is True
                assert result["results"]["hypertension_score"] is True
                assert result["results"]["female_score"] is True
                assert result["results"]["age_65_to_74_score"] is True
                assert result["results"]["age_75_plus_score"] is False

    def test_file_integration_with_resource_manager(self) -> None:
        """Test integration with the score importer directly."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create sample score files
            score1_content = """# Test Score 1
age_valid: age >= 0 and age <= 120
result: age_valid
"""
            score2_content = """# Test Score 2
weight_valid: weight >= 0 and weight <= 300
result: weight_valid
"""

            (temp_path / "score1.txt").write_text(score1_content, encoding="utf-8")
            (temp_path / "score2.txt").write_text(score2_content, encoding="utf-8")

            # Test ScoreImporter directly
            importer = ScoreImporter(temp_path)
            scores = importer.import_all_scores()

            assert len(scores) == 2
            assert "Test Score 1" in scores
            assert "Test Score 2" in scores

    def test_error_handling_integration(self) -> None:
        """Test error handling across the entire system."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create an invalid score file
            invalid_content = """# Invalid Score
invalid_rule missing_colon
"""
            (temp_path / "invalid.txt").write_text(invalid_content, encoding="utf-8")

            # Test that ScoreImporter handles invalid files gracefully
            importer = ScoreImporter(temp_path)
            scores = importer.import_all_scores()

            # Should not crash and should return empty dict for invalid files
            assert len(scores) == 0

            # Test GUI bridge with empty importer
            bridge = ScoreManagerBridge()

            # Test calculating non-existent score
            result_json = bridge.calculateScore("Nonexistent", '{"age": 70}')
            result = json.loads(result_json)

            assert "error" in result
            assert "Score not found" in result["error"]

    def test_metadata_extraction_integration(self) -> None:
        """Test metadata extraction and usage across components."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create a comprehensive score file with all metadata
            comprehensive_content = """# Comprehensive Test Score
# Description: A comprehensive test score for validation
# Version: 2.1.0
# Author: Test Team
# Reference: https://example.com/reference
# Online calculator: https://example.com/calculator

# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# weight: float                    # Patient weight in kg
# height: float                    # Patient height in cm
# chronic_disease: bool            # Presence of chronic disease

# Parameter validation
age_valid: age >= 0 and age <= 120
weight_valid: weight >= 0 and weight <= 300
height_valid: height >= 50 and height <= 250

# Score calculation
age_score: age >= 65
weight_score: weight >= 80
chronic_score: chronic_disease
total_score: age_score + weight_score + chronic_score

# Risk assessment
low_risk: total_score <= 1
moderate_risk: total_score == 2
high_risk: total_score >= 3
"""

            score_file = temp_path / "comprehensive.txt"
            score_file.write_text(comprehensive_content, encoding="utf-8")

            # Test metadata extraction
            importer = ScoreImporter(temp_path)
            scores = importer.import_all_scores()

            assert len(scores) == 1
            score, metadata = scores["Comprehensive Test Score"]

            # Verify all metadata fields
            assert metadata.name == "Comprehensive Test Score"
            assert metadata.description == "A comprehensive test score for validation"
            assert metadata.version == "2.1.0"
            assert metadata.author == "Test Team"
            assert metadata.reference == "https://example.com/reference"
            assert metadata.online_calculator == "https://example.com/calculator"

            # Verify parameter extraction
            assert metadata.parameters is not None
            assert "age" in metadata.parameters
            assert "weight" in metadata.parameters
            assert "height" in metadata.parameters
            assert "chronic_disease" in metadata.parameters

            # Test calculation with complex logic
            test_params = {"age": 70, "weight": 85, "height": 175, "chronic_disease": True}

            results = score.evaluate(test_params)

            # Verify score calculation
            assert results["age_score"] is True  # age >= 65
            assert results["weight_score"] is True  # weight >= 80
            assert results["chronic_score"] is True
            assert results["total_score"] == 3

            # Verify risk assessment
            assert results["low_risk"] is False
            assert results["moderate_risk"] is False
            assert results["high_risk"] is True

    def test_multiple_score_integration(self) -> None:
        """Test integration with multiple scores."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Create multiple score files
            scores_data = {
                "score_a.txt": """# Score A
age_valid: age >= 0 and age <= 120
result_a: age_valid
""",
                "score_b.txt": """# Score B
weight_valid: weight >= 0 and weight <= 300
result_b: weight_valid
""",
                "score_c.txt": """# Score C
height_valid: height >= 50 and height <= 250
result_c: height_valid
""",
            }

            for filename, content in scores_data.items():
                (temp_path / filename).write_text(content, encoding="utf-8")

            # Test that all scores are imported
            importer = ScoreImporter(temp_path)
            scores = importer.import_all_scores()

            assert len(scores) == 3
            assert "Score A" in scores
            assert "Score B" in scores
            assert "Score C" in scores

            # Test basic calculation functionality

            # Test Score A (age validation)
            score_a, _ = scores["Score A"]
            result_a = score_a.evaluate({"age": 45, "weight": 70, "height": 170})
            assert result_a["result_a"] is True

            # Test Score B (weight validation)
            score_b, _ = scores["Score B"]
            result_b = score_b.evaluate({"age": 45, "weight": 70, "height": 170})
            assert result_b["result_b"] is True

            # Test Score C (height validation)
            score_c, _ = scores["Score C"]
            result_c = score_c.evaluate({"age": 45, "weight": 70, "height": 170})
            assert result_c["result_c"] is True
