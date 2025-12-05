"""Score import functionality for loading scores from text files."""

import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Union

from .core import Score, score_from_text


@dataclass
class ScoreMetadata:
    """Metadata for a score."""

    name: str
    description: Optional[str] = None
    output_description: Optional[str] = None
    version: Optional[str] = None
    author: Optional[str] = None
    reference: Optional[str] = None
    online_calculator: Optional[str] = None
    parameters: Optional[List[str]] = None
    file_path: Optional[str] = None

    def to_dict(self) -> Dict[str, str | List[str] | None]:
        """Convert metadata to dictionary for JSON serialization."""
        return {
            "name": self.name,
            "description": self.description,
            "output_description": self.output_description,
            "version": self.version,
            "author": self.author,
            "reference": self.reference,
            "online_calculator": self.online_calculator,
            "parameters": self.parameters,
            "file_path": self.file_path,
        }


class ScoreImportError(Exception):
    """Exception raised during score import."""

    pass


class ScoreValidationError(ScoreImportError):
    """Exception raised during score validation."""

    pass


class ScoreImporter:
    """Class responsible for importing scores from text files."""

    def __init__(self, scores_directory: Union[str, Path]):
        """Initialize the score importer.

        Args:
            scores_directory: Path to the directory containing score files
        """
        self.scores_directory = Path(scores_directory)
        self._validate_directory()
        self._imported_scores: Dict[str, Tuple[Score, ScoreMetadata]] = {}
        self._scores_cache: Dict[str, Tuple[Score, ScoreMetadata]] = {}  # For test compatibility

    def _validate_directory(self) -> None:
        """Validate that the scores directory exists and is accessible."""
        if not self.scores_directory.exists():
            raise FileNotFoundError(f"Scores directory not found: {self.scores_directory}")
        if not self.scores_directory.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {self.scores_directory}")

    def _parse_metadata_from_comments(
        self, content: str, file_path: Optional[Path] = None
    ) -> ScoreMetadata:
        """Parse metadata from comments in the score file.

        Args:
            content: The content of the score file
            file_path: Optional path to the score file

        Returns:
            ScoreMetadata object with parsed metadata
        """
        lines = content.split("\n")
        metadata = {}

        # Extract title from first non-empty comment line if no explicit name
        title_line = self._extract_title_line(lines)
        description_line = self._extract_description_line(lines, title_line)

        for line in lines:
            line = line.strip()
            if not line.startswith("#"):
                continue

            # Remove the '#' and strip whitespace
            comment = line[1:].strip()

            # Skip empty comments
            if not comment:
                continue

            # Parse metadata patterns
            self._parse_metadata_pattern(comment, metadata)

        # Use title line as name if no explicit name found
        if "name" not in metadata and title_line:
            metadata["name"] = title_line

        # Use description line as description if no explicit description found
        if "description" not in metadata and description_line:
            metadata["description"] = description_line

        # Use filename as fallback name if not provided
        if "name" not in metadata:
            if file_path:
                metadata["name"] = file_path.stem.replace("_", " ").title()
            else:
                metadata["name"] = "Unknown Score"

        # Add file path
        if file_path:
            metadata["file_path"] = str(file_path)

        return ScoreMetadata(**metadata)

    def _extract_title_line(self, lines: List[str]) -> Optional[str]:
        """Extract title from first non-empty comment line."""
        metadata_keywords = [
            "Score:",
            "Name:",
            "Description:",
            "Version:",
            "Author:",
            "Reference:",
            "Online calculator:",
            "Output:",
            "Output description:",
            "PARAMETERS USED IN THIS SCORE:",
            "SCORE_OUTPUT:",
            "SCORE_OUTPUT_DESCRIPTION:",
            "OUTPUT_DESCRIPTION:",
        ]

        for line in lines:
            line = line.strip()
            if not line.startswith("#"):
                continue

            comment = line[1:].strip()
            if not comment:
                continue

            # Skip metadata keywords
            if any(comment.startswith(key) for key in metadata_keywords):
                continue

            # Skip parameter definitions (lines with type annotations like "age: int")
            if ":" in comment and any(
                type_hint in comment.lower() for type_hint in ["int", "float", "bool", "str"]
            ):
                continue

            # Skip lines that look like sections or parameter lists
            if comment.lower().startswith(("parameter validation", "individual", "rules:")):
                continue

            # This looks like a potential title
            return comment

        return None

    def _extract_description_line(
        self, lines: List[str], title_line: Optional[str]
    ) -> Optional[str]:
        """Extract description from second meaningful comment line after title."""
        if not title_line:
            return None

        metadata_keywords = [
            "Score:",
            "Name:",
            "Description:",
            "Version:",
            "Author:",
            "Reference:",
            "Online calculator:",
            "Output:",
            "Output description:",
            "PARAMETERS USED IN THIS SCORE:",
            "SCORE_OUTPUT:",
            "SCORE_OUTPUT_DESCRIPTION:",
            "OUTPUT_DESCRIPTION:",
        ]

        found_title = False
        for line in lines:
            line = line.strip()
            if not line.startswith("#"):
                continue

            comment = line[1:].strip()
            if not comment:
                continue

            # Skip metadata keywords
            if any(comment.startswith(key) for key in metadata_keywords):
                continue

            # Skip parameter definitions (lines with type annotations like "age: int")
            if ":" in comment and any(
                type_hint in comment.lower() for type_hint in ["int", "float", "bool", "str"]
            ):
                continue

            # Skip lines that look like sections or parameter lists
            if comment.lower().startswith(("parameter validation", "individual", "rules:")):
                continue

            # If this is the title line, mark that we found it and continue
            if comment == title_line:
                found_title = True
                continue

            # If we found the title and this is another meaningful line, use it as description
            if found_title:
                return comment

        return None

    def _parse_metadata_pattern(self, comment: str, metadata: Dict[str, str]) -> None:
        """Parse a single metadata pattern from comment."""
        upper_comment = comment.upper()

        if (
            comment.startswith("Score:")
            or comment.startswith("Name:")
            or upper_comment.startswith("SCORE_NAME:")
        ):
            metadata["name"] = comment.split(":", 1)[1].strip()
        elif comment.startswith("Description:") or upper_comment.startswith("SCORE_DESCRIPTION:"):
            metadata["description"] = comment.split(":", 1)[1].strip()
        elif (
            comment.startswith("Output:")
            or comment.startswith("Output description:")
            or upper_comment.startswith("SCORE_OUTPUT_DESCRIPTION:")
            or upper_comment.startswith("OUTPUT_DESCRIPTION:")
            or upper_comment.startswith("SCORE_OUTPUT:")
        ):
            metadata["output_description"] = comment.split(":", 1)[1].strip()
        elif comment.startswith("Version:") or upper_comment.startswith("SCORE_VERSION:"):
            metadata["version"] = comment.split(":", 1)[1].strip()
        elif comment.startswith("Author:") or upper_comment.startswith("SCORE_AUTHOR:"):
            metadata["author"] = comment.split(":", 1)[1].strip()
        elif comment.startswith("Reference:") or upper_comment.startswith("SCORE_REFERENCE:"):
            metadata["reference"] = comment.split(":", 1)[1].strip()
        elif comment.startswith("Online calculator:") or upper_comment.startswith(
            "SCORE_ONLINE_CALCULATOR:"
        ):
            metadata["online_calculator"] = comment.split(":", 1)[1].strip()

    def _extract_parameters_from_comments(self, content: str) -> List[str]:
        """Extract parameter information from comments.

        Args:
            content: The content of the score file

        Returns:
            List of parameter names found in comments
        """
        lines = content.split("\n")
        parameters = []
        in_parameters_section = False

        for line in lines:
            line = line.strip()
            if not line.startswith("#"):
                continue

            comment = line[1:].strip()

            # Check if we're entering parameters section
            if comment.startswith("PARAMETERS USED IN THIS SCORE:"):
                in_parameters_section = True
                continue

            # If we're in parameters section and hit another section, stop
            if in_parameters_section and comment.startswith(
                ("Individual", "Parameter validation", "H -", "A -", "S -")
            ):
                in_parameters_section = False
                continue

            # Extract parameter information
            if in_parameters_section and ":" in comment:
                param_name = comment.split(":")[0].strip()
                if param_name and not param_name.startswith("#"):
                    parameters.append(param_name)

        return parameters

    def _clean_content(self, content: str) -> str:
        """Clean the content by removing metadata comments but keeping rule comments.

        Args:
            content: Raw file content

        Returns:
            Cleaned content with only rule definitions
        """
        lines = content.split("\n")
        cleaned_lines = []

        metadata_keywords = [
            "Score:",
            "Name:",
            "Description:",
            "Version:",
            "Author:",
            "Reference:",
            "Online calculator:",
            "Output:",
            "Output description:",
            "PARAMETERS USED IN THIS SCORE:",
            "SCORE_OUTPUT:",
            "SCORE_OUTPUT_DESCRIPTION:",
            "OUTPUT_DESCRIPTION:",
        ]

        for line in lines:
            stripped = line.strip()

            # Skip empty lines
            if not stripped:
                continue

            # Skip metadata comment lines
            if stripped.startswith("#"):
                comment_content = stripped[1:].strip()
                if any(comment_content.startswith(keyword) for keyword in metadata_keywords):
                    continue

            cleaned_lines.append(line)

        return "\n".join(cleaned_lines)

    def _validate_score(self, score: Score, metadata: ScoreMetadata) -> None:
        """Validate a parsed score object."""
        try:
            self._ensure_score_structure(score, metadata)
            dummy_context = self._build_dummy_context(score)
            try:
                score.evaluate(dummy_context)
                logging.debug("Score '%s' validation passed", metadata.name)
            except Exception as exc:
                logging.warning("Score '%s' evaluation test failed: %s", metadata.name, exc)
        except Exception as exc:
            raise ScoreValidationError(
                f"Score validation failed for '{metadata.name}': {exc}"
            ) from exc

    @staticmethod
    def _ensure_score_structure(score: Score, metadata: ScoreMetadata) -> None:
        if not score.functions:
            raise ScoreValidationError(f"Score '{metadata.name}' has no functions")

        if not score.required_parameters:
            raise ScoreValidationError(f"Score '{metadata.name}' has no required parameters")

        if not score.get_input_parameters():
            logging.debug(
                "Score '%s' exposes no unresolved input parameters; using rule identifiers instead",
                metadata.name,
            )

    def _build_dummy_context(self, score: Score) -> Dict[str, float]:
        input_params = score.get_input_parameters()
        if not input_params:
            input_params = [name for name, _ in score.required_parameters]

        return {param: self._dummy_value_for_parameter(param) for param in input_params}

    @staticmethod
    def _dummy_value_for_parameter(param_name: str) -> float:
        name = param_name.lower()

        numeric_defaults = {
            "age": 55.0,
            "systolic_bp": 125.0,
            "diastolic_bp": 80.0,
            "sodium": 140.0,
            "creatinine": 85.0,
            "egfr": 90.0,
            "hemoglobin": 13.5,
            "hdl_cholesterol": 55.0,
            "total_cholesterol": 200.0,
            "cholesterol_total": 200.0,
            "hs_crp": 2.0,
            "ntprobnp": 500.0,
            "nt_probnp": 500.0,
            "st2": 35.0,
            "troponin_t": 0.05,
            "ln_troponin_t": 0.5,
            "ln_gdf_15": 1.5,
            "ln_nt_probnp": 1.5,
            "ln_ntprobnp": 1.5,
            "hf_duration": 12.0,
            "weight": 75.0,
            "height": 175.0,
            "bmi": 26.0,
            "geographic_region": 0.0,
        }

        boolean_defaults = (
            "female",
            "male",
            "smoking",
            "diabetes",
            "diabetes_mellitus",
            "previous_bleeding",
            "congestive",
            "stroke",
            "tia",
            "vascular",
            "atrial",
            "nyha",
            "antithrombotic",
            "doac",
            "vitamin_k",
            "aspirin",
            "clopidogrel",
            "statin",
            "betablocker",
            "arni",
            "icd",
            "crt",
            "hospitalization",
        )

        if any(token in name for token in boolean_defaults):
            return 1.0

        if name in numeric_defaults:
            return numeric_defaults[name]

        if name.startswith("ln_"):
            return 1.0

        return 1.0

    def _generate_dummy_context(self, parameter_names: List[str]) -> Dict[str, object]:
        """Generate a dummy context with realistic medical values for testing.

        Args:
            parameter_names: List of parameter names to generate values for

        Returns:
            Dictionary with parameter names as keys and Number objects as values
        """
        from cadicalc.parsers.parser_definitions import Number

        dummy_context = {}

        # Realistic medical parameter values
        realistic_values = {
            "age": 50,
            "systolic_bp": 120,
            "diastolic_bp": 80,
            "bmi": 25,
            "weight": 70,
            "height": 170,
            "creatinine": 80,
            "egfr": 90,
            "sodium": 140,
            "hemoglobin": 140,
            "hdl_cholesterol": 60,
            "ldl_cholesterol": 100,
            "total_cholesterol": 200,
            "hs_crp": 2.0,
            "troponin": 0.1,
            "nt_probnp": 125,
            "glucose": 100,
            "hba1c": 5.5,
            "lvef": 55,
            "nyha_stage": 1,
            "male": 1,
            "female": 0,
            "smoking": 0,
            "diabetes_mellitus": 0,
            "hypertension": 0,
            "heart_failure": 0,
            "stroke": 0,
            "vascular_disease": 0,
        }

        for param_name in parameter_names:
            if param_name in realistic_values:
                value = realistic_values[param_name]
            else:
                # Default values for unknown parameters
                if "age" in param_name.lower():
                    value = 50
                elif any(term in param_name.lower() for term in ["bp", "pressure"]):
                    value = 120
                elif "bmi" in param_name.lower():
                    value = 25
                elif any(term in param_name.lower() for term in ["cholesterol", "lipid"]):
                    value = 150
                elif param_name.lower().endswith(("_score", "_points")):
                    value = 1
                else:
                    value = 1

            dummy_context[param_name] = Number(float(value), None)

        return dummy_context

    def _create_dummy_context_for_validation(self) -> dict:
        """Create a dummy context for validation with realistic medical values.

        This is an alias for _generate_dummy_context for backward compatibility.
        """
        # Common medical parameters for validation
        common_params = [
            "age",
            "systolic_bp",
            "diastolic_bp",
            "bmi",
            "weight",
            "height",
            "creatinine",
            "egfr",
            "sodium",
            "hemoglobin",
            "hdl_cholesterol",
            "ldl_cholesterol",
            "total_cholesterol",
            "hs_crp",
            "male",
            "smoking",
            "diabetes_mellitus",
            "hypertension",
            "heart_failure",
            "stroke",
        ]
        return self._generate_dummy_context(common_params)

    def import_score_from_file(self, file_path: Path) -> Tuple[Score, ScoreMetadata]:
        """Import a single score from a file.

        Args:
            file_path: Path to the score file

        Returns:
            Tuple of (Score object, ScoreMetadata object)

        Raises:
            FileNotFoundError: If the file doesn't exist
            ScoreImportError: If the file contains invalid score syntax
        """
        if not file_path.exists():
            raise FileNotFoundError(f"Score file not found: {file_path}")

        logging.debug(f"Importing score from file: {file_path}")

        try:
            # Read file content
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Parse metadata
            metadata = self._parse_metadata_from_comments(content, file_path)

            # Extract parameters from comments
            parameters = self._extract_parameters_from_comments(content)
            if parameters:
                metadata.parameters = parameters

            # Clean content for score parsing
            cleaned_content = self._clean_content(content)

            # Create score object
            score = score_from_text(cleaned_content, description=metadata.description)

            # Validate the score
            self._validate_score(score, metadata)

            logging.debug(f"Successfully imported score: {metadata.name}")
            return score, metadata

        except Exception as e:
            logging.error(f"Failed to import score from {file_path}: {e}")
            raise ScoreImportError(f"Invalid score format in {file_path}: {e}") from e

    def import_all_scores(
        self, force_reload: bool = False
    ) -> Dict[str, Tuple[Score, ScoreMetadata]]:
        """Import all scores from the scores directory.

        Args:
            force_reload: If True, reload all scores even if already imported

        Returns:
            Dictionary mapping score names to (Score, ScoreMetadata) tuples
        """
        if not force_reload and self._imported_scores:
            return self._imported_scores

        scores = {}

        # Find all .txt files in the scores directory
        score_files = list(self.scores_directory.glob("*.txt"))

        if not score_files:
            logging.warning(f"No score files found in {self.scores_directory}")
            return scores

        logging.info(f"Found {len(score_files)} score files to import")

        for file_path in score_files:
            try:
                score, metadata = self.import_score_from_file(file_path)
                scores[metadata.name] = (score, metadata)
                logging.debug(f"Imported score: {metadata.name}")
            except Exception as e:
                logging.error(f"Failed to import score from {file_path}: {e}")
                continue

        self._imported_scores = scores
        self._scores_cache = scores  # Keep cache in sync
        logging.info(f"Successfully imported {len(scores)} scores")
        return scores

    def validate_score_file(self, file_path: Path) -> Tuple[bool, Optional[str]]:
        """Validate a score file without importing it.

        Args:
            file_path: Path to the score file

        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            self.import_score_from_file(file_path)
            return True, None
        except Exception as e:
            return False, str(e)

    def get_available_scores(self) -> List[str]:
        """Get list of available score names in the directory.

        Returns:
            List of score names
        """
        if self._imported_scores:
            return list(self._imported_scores.keys())

        score_files = list(self.scores_directory.glob("*.txt"))
        score_names = []

        for file_path in score_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                metadata = self._parse_metadata_from_comments(content, file_path)
                score_names.append(metadata.name)
            except Exception as e:
                logging.warning(f"Could not read score name from {file_path}: {e}")
                score_names.append(file_path.stem)

        return score_names

    def get_score_metadata(self, score_name: str) -> Optional[ScoreMetadata]:
        """Get metadata for a specific score.

        Args:
            score_name: Name of the score

        Returns:
            ScoreMetadata object or None if not found
        """
        if not self._imported_scores:
            self.import_all_scores()

        if score_name in self._imported_scores:
            return self._imported_scores[score_name][1]

        return None

    def get_score(self, score_name: str) -> Optional[Score]:
        """Get a specific score by name.

        Args:
            score_name: Name of the score

        Returns:
            Score object or None if not found
        """
        if not self._imported_scores:
            self.import_all_scores()

        if score_name in self._imported_scores:
            return self._imported_scores[score_name][0]

        return None

    def reload_score(self, score_name: str, force: bool = False) -> bool:
        """Reload a specific score from its file.

        Args:
            score_name: Name of the score to reload
            force: If True, forces reload even if score is already loaded

        Returns:
            True if successfully reloaded, False otherwise
        """
        if score_name not in self._imported_scores and not force:
            return False

        metadata = self._imported_scores[score_name][1]
        if not metadata.file_path:
            return False

        try:
            file_path = Path(metadata.file_path)
            score, new_metadata = self.import_score_from_file(file_path)
            self._imported_scores[score_name] = (score, new_metadata)
            logging.info(f"Successfully reloaded score: {score_name}")
            return True
        except Exception as e:
            logging.error(f"Failed to reload score {score_name}: {e}")
            return False
