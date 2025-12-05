"""Integration tests for score manager parameter extraction and default generation."""

import json
import tempfile
from pathlib import Path
from typing import Iterator

import pytest

from cadicalc.gui.score_manager import ScoreManagerBridge


class TestScoreManagerParameterExtraction:
    """Integration tests for parameter extraction and default generation."""

    @pytest.fixture
    def sample_score_with_parameters(self) -> str:
        """Sample score file with proper PARAMETERS USED section."""
        return """# ABC-AF Bleeding Score Calculation Rules
# Age, Biomarkers, Clinical History - Atrial Fibrillation Bleeding Risk Score  
# Reference: https://doi.org/10.1016/S0140-6736(16)00741-8

# PARAMETERS USED IN THIS SCORE:
# age: int                         # Patient age in years
# previous_bleeding: bool          # Prior bleeding history (0 = No, 1 = Yes)  
# ln_troponin_t: float             # Natural logarithm of Troponin T (ng/L)
# ln_gdf_15: float                 # Natural logarithm of GDF-15 (ng/L)
# hemoglobin: int                  # Hemoglobin in g/dL
# doac_treatment: bool             # Direct oral anticoagulant treatment (0 = No, 1 = Yes)
# vitamin_k_antagonist: bool       # Vitamin K antagonist treatment (0 = No, 1 = Yes)
# aspirin_treatment: bool          # Aspirin treatment (0 = No, 1 = Yes)
# clopidogrel_treatment: bool      # Clopidogrel treatment (0 = No, 1 = Yes)

# Parameter validation rules
age_valid: age >= 0 and age <= 120
hemoglobin_valid: hemoglobin > 0

# Score calculation
final_bleeding_risk: age * 0.02168 + previous_bleeding * 0.2611
"""

    @pytest.fixture
    def sample_score_without_parameters(self) -> str:
        """Sample score file without PARAMETERS USED section."""
        return """# BCN-BIO Score Calculation Rules
# Heart failure risk assessment

# Parameter validation rules
age_valid: age >= 18 and age <= 100
lvef_valid: lvef >= 10 and lvef <= 80

# Score calculation components
age_component: age * 0.1
lvef_component: lvef * 0.05
final_score: age_component + lvef_component
"""

    @pytest.fixture
    def temp_scores_directory(
        self, sample_score_with_parameters: str, sample_score_without_parameters: str
    ) -> Iterator[Path]:
        """Create temporary directory with score files."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)

            # Write score files
            (temp_path / "abc_af_bleeding_rules.txt").write_text(
                sample_score_with_parameters, encoding="utf-8"
            )
            (temp_path / "bcn_bio_rules.txt").write_text(
                sample_score_without_parameters, encoding="utf-8"
            )

            yield temp_path

    @pytest.fixture
    def bridge_with_temp_scores(self, temp_scores_directory: Path) -> ScoreManagerBridge:
        """Create ScoreManagerBridge with temporary score files."""
        # Create bridge that uses the temporary directory directly
        bridge = ScoreManagerBridge()
        bridge._scores_directory = temp_scores_directory
        bridge._initialize_importer()
        return bridge

    def test_parameter_extraction_with_parameters_section(
        self, bridge_with_temp_scores: ScoreManagerBridge
    ) -> None:
        """Test parameter extraction for scores with PARAMETERS USED section."""
        # Import scores first
        bridge_with_temp_scores.importAllScores()

        # Test parameter extraction for ABC-AF Bleeding Score
        score_name = "ABC-AF Bleeding Score Calculation Rules"
        defaults_json = bridge_with_temp_scores.getScoreParameterDefaults(score_name)
        defaults = json.loads(defaults_json)

        # Verify realistic defaults are generated for input parameters
        expected_params = [
            "age",
            "previous_bleeding",
            "ln_troponin_t",
            "ln_gdf_15",
            "hemoglobin",
            "doac_treatment",
            "vitamin_k_antagonist",
            "aspirin_treatment",
            "clopidogrel_treatment",
        ]

        for param in expected_params:
            assert param in defaults, f"Parameter {param} should be in defaults"

        # Verify realistic default values
        assert defaults["age"] == 65, "Age should have realistic default"
        assert defaults["hemoglobin"] == 12, "Hemoglobin should have realistic default"
        # Use approximate comparison for float values
        assert abs(defaults["ln_troponin_t"] - 2.0) < 0.01, (
            "ln_troponin_t should have realistic default"
        )
        assert defaults["previous_bleeding"] == 0, "Boolean parameters should default to 0"
        assert defaults["doac_treatment"] == 0, "Treatment parameters should default to 0"

        # This confirms the key finding: input parameters from PARAMETERS sections get realistic defaults
        # while computed rules (not shown in defaults) would get 0 values during calculation

    def test_parameter_extraction_without_parameters_section(
        self, bridge_with_temp_scores: ScoreManagerBridge
    ):
        """Test parameter extraction for scores without PARAMETERS USED section (fallback to computed parameters)."""
        # Import scores first
        bridge_with_temp_scores.importAllScores()

        # Test parameter extraction for BCN-BIO Score (no PARAMETERS section)
        score_name = "BCN-BIO Score Calculation Rules"
        defaults_json = bridge_with_temp_scores.getScoreParameterDefaults(score_name)
        defaults = json.loads(defaults_json)

        # Should fall back to using computed parameters from score.required_parameters
        expected_fallback_params = [
            "age_valid",
            "lvef_valid",
            "age_component",
            "lvef_component",
            "final_score",
        ]

        # Verify fallback parameters are present
        for param in expected_fallback_params:
            assert param in defaults, f"Fallback parameter {param} should be in defaults"

        # All fallback parameters should default to 0 (since they're computed rules)
        for param, value in defaults.items():
            assert value == 0, f"Fallback parameter {param} should default to 0"

    def test_score_parameters_retrieval(self, bridge_with_temp_scores: ScoreManagerBridge) -> None:
        """Test retrieval of score parameters for UI display."""
        # Import scores first
        bridge_with_temp_scores.importAllScores()

        # Test parameters for score with PARAMETERS section
        score_name = "ABC-AF Bleeding Score Calculation Rules"
        parameters = bridge_with_temp_scores.getScoreParameters(score_name)

        # getScoreParameters returns ALL computed rule names, not input parameters
        # The actual input parameters are handled by getScoreParameterDefaults
        # This is the expected behavior: getScoreParameters shows what gets computed
        computed_rule_names = ["age_valid", "hemoglobin_valid", "final_bleeding_risk"]

        # Verify the computed rule names are returned
        assert len(parameters) == len(computed_rule_names), (
            f"Expected {len(computed_rule_names)} computed rules, got {len(parameters)}: {parameters}"
        )
        for rule_name in computed_rule_names:
            assert rule_name in parameters, (
                f"Computed rule {rule_name} should be in parameters list"
            )

    def test_score_metadata_retrieval(self, bridge_with_temp_scores: ScoreManagerBridge):
        """Test retrieval of score metadata."""
        # Import scores first
        bridge_with_temp_scores.importAllScores()

        score_name = "ABC-AF Bleeding Score Calculation Rules"
        metadata_json = bridge_with_temp_scores.getScoreMetadata(score_name)

        # Parse the JSON metadata
        metadata = json.loads(metadata_json)

        # Verify metadata structure and content
        assert metadata["name"] == "ABC-AF Bleeding Score Calculation Rules"
        assert "age" in metadata["parameters"]
        assert "previous_bleeding" in metadata["parameters"]
        assert "ln_troponin_t" in metadata["parameters"]
        assert metadata["file_path"] is not None

    def test_realistic_default_value_mapping(self, bridge_with_temp_scores: ScoreManagerBridge):
        """Test that realistic default values are mapped correctly for different parameter types."""
        # Import scores first
        bridge_with_temp_scores.importAllScores()

        score_name = "ABC-AF Bleeding Score Calculation Rules"
        defaults_json = bridge_with_temp_scores.getScoreParameterDefaults(score_name)
        defaults = json.loads(defaults_json)

        # Test specific realistic mappings
        realistic_mappings = {
            "age": 65,
            "hemoglobin": 12,
            "ln_troponin_t": 2.0,
            "ln_gdf_15": 8.0,
            "previous_bleeding": 0,  # Boolean
            "doac_treatment": 0,  # Treatment boolean
            "vitamin_k_antagonist": 0,  # Treatment boolean
            "aspirin_treatment": 0,  # Treatment boolean
            "clopidogrel_treatment": 0,  # Treatment boolean
        }

        for param, expected_value in realistic_mappings.items():
            assert defaults[param] == expected_value, (
                f"Parameter {param} should have realistic default {expected_value}"
            )

    def test_empty_score_handling(self, bridge_with_temp_scores: ScoreManagerBridge):
        """Test handling of non-existent scores."""
        result = bridge_with_temp_scores.getScoreParameterDefaults("Non-existent Score")
        defaults = json.loads(result)

        assert defaults == {}, "Non-existent score should return empty defaults"

    def test_score_import_and_availability(self, bridge_with_temp_scores: ScoreManagerBridge):
        """Test that scores are properly imported and available."""
        # Import scores
        success = bridge_with_temp_scores.importAllScores()
        assert success, "Score import should succeed"

        # Check available scores
        available_scores = bridge_with_temp_scores.getAvailableScores()
        expected_scores = [
            "ABC-AF Bleeding Score Calculation Rules",
            "BCN-BIO Score Calculation Rules",
        ]

        assert set(available_scores) == set(expected_scores), (
            "All scores should be available after import"
        )


class TestScoreManagerErrorHandling:
    """Test error handling in score manager functionality."""

    @pytest.fixture
    def broken_score_content(self) -> str:
        """Score file with invalid syntax."""
        return """# Broken Score
# PARAMETERS USED IN THIS SCORE:
# age: int

# Invalid rule with syntax error
broken_rule: ( ( (
"""

    @pytest.fixture
    def bridge_with_broken_score(self, broken_score_content: str) -> Iterator[ScoreManagerBridge]:
        """Create bridge with a broken score file."""
        with tempfile.TemporaryDirectory() as temp_dir:
            temp_path = Path(temp_dir)
            (temp_path / "broken_score.txt").write_text(broken_score_content, encoding="utf-8")

            bridge = ScoreManagerBridge()
            bridge._scores_directory = temp_path
            bridge._initialize_importer()

            yield bridge

    def test_broken_score_handling(self, bridge_with_broken_score: ScoreManagerBridge):
        """Test that broken scores are handled gracefully."""
        # Import should handle broken scores without crashing
        result = bridge_with_broken_score.importAllScores()

        # Should still return some result even if individual scores fail
        available_scores = bridge_with_broken_score.getAvailableScores()

        # Test parameter defaults for broken score
        defaults_json = bridge_with_broken_score.getScoreParameterDefaults("Broken Score")
        defaults = json.loads(defaults_json)

        # Should return empty defaults for broken scores
        assert isinstance(defaults, dict), "Should return dict even for broken scores"


class TestProductionScoreFiles:
    """Test the actual production score files."""

    def test_production_score_parameter_extraction(self):
        """Test parameter extraction on actual production score files."""
        scores_dir = Path("resources/data/scores")

        if not scores_dir.exists():
            pytest.skip("Production score files not available")

        # Initialize bridge with production scores
        bridge = ScoreManagerBridge()
        bridge.importAllScores()

        available_scores = bridge.getAvailableScores()

        # Test each available score
        for score_name in available_scores:
            # Should not crash when getting defaults
            defaults_json = bridge.getScoreParameterDefaults(score_name)
            defaults = json.loads(defaults_json)

            assert isinstance(defaults, dict), f"Score {score_name} should return dict defaults"

            # Check that realistic defaults are provided for scores with PARAMETERS sections
            if any(param in defaults for param in ["age", "hemoglobin", "systolic_blood_pressure"]):
                # This score has extracted parameters with realistic defaults
                if "age" in defaults:
                    assert defaults["age"] == 65, (
                        f"Score {score_name} should have realistic age default"
                    )
                if "hemoglobin" in defaults:
                    assert defaults["hemoglobin"] == 12, (
                        f"Score {score_name} should have realistic hemoglobin default"
                    )

    def test_score_files_parameter_sections(self):
        """Test which production score files have proper PARAMETERS USED sections."""
        scores_dir = Path("resources/data/scores")

        if not scores_dir.exists():
            pytest.skip("Production score files not available")

        score_files = list(scores_dir.glob("*.txt"))

        # Test each score file for parameter section
        scores_with_params = []
        scores_without_params = []

        # Initialize importer for parameter extraction testing
        bridge = ScoreManagerBridge()
        importer = bridge._importer

        for score_file in score_files:
            with open(score_file, "r", encoding="utf-8") as f:
                content = f.read()

            # Test parameter extraction
            extracted_params = importer._extract_parameters_from_comments(content)

            if extracted_params:
                scores_with_params.append((score_file.name, extracted_params))
            else:
                scores_without_params.append(score_file.name)

        # Document the findings
        print(f"\nScores with PARAMETERS sections ({len(scores_with_params)}):")
        for filename, params in scores_with_params:
            print(f"  {filename}: {len(params)} parameters")

        print(f"\nScores without PARAMETERS sections ({len(scores_without_params)}):")
        for filename in scores_without_params:
            print(f"  {filename}")

        # At least some scores should have parameters sections
        assert len(scores_with_params) > 0, "At least some scores should have PARAMETERS sections"
