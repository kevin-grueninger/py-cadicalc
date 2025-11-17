"""Score management bridge for GUI integration."""

import json
import logging
from pathlib import Path
from typing import ClassVar, Dict, Iterable, List, Literal, Optional, Set, Tuple, cast

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtQml import qmlRegisterType

from .. import logic
from ..score.core import Score as RuleScore
from ..score.importer import ScoreImporter, ScoreMetadata
from .core import Bridge

BcnNumeric = float | int
ModelLiteral = Literal[1, 2, 3, 4, 5, 6, 7, 8]
YearLiteral = Literal[1, 2, 3]


class ScoreLoadingWorker(QObject):
    """Worker object for loading scores in background thread."""

    finished = Signal()
    error = Signal(str)
    progress = Signal(str)  # progress message

    def __init__(self, scores_directory: Path):
        super().__init__()
        self.scores_directory = scores_directory
        self.importer = None

    def run(self) -> None:
        """Load scores in background thread."""
        try:
            self.progress.emit("Initializing score importer...")
            self.importer = ScoreImporter(self.scores_directory)

            self.progress.emit("Loading score files...")
            scores = self.importer.import_all_scores(force_reload=True)

            self.progress.emit(f"Successfully loaded {len(scores)} scores")
            logging.info(f"Background loading completed: {len(scores)} scores")
            self.finished.emit()

        except Exception as e:
            logging.error(f"Background score loading failed: {e}")
            self.error.emit(str(e))


class ScoreManagerBridge(Bridge, QObject):
    """Bridge for managing imported scores in the GUI."""

    _SCORE_ALIASES: ClassVar[Dict[str, str]] = {
        "BCN Bio-HF": "BCN Bio-HF",
        "BCN-BIO Score Calculation Rules - Version 2 (2018)": "BCN Bio-HF",
        "BCN_BIO": "BCN Bio-HF",
        "SMART": "SMART",
        "SMART Score Calculation Rules": "SMART",
        "SMART-REACH": "SMART-REACH",
        "SMART-REACH Score Calculation Rules": "SMART-REACH",
        "ABC-AF Bleeding": "ABC-AF Bleeding",
        "ABC-AF Bleeding Score Calculation Rules": "ABC-AF Bleeding",
        "ABC-AF Stroke": "ABC-AF Stroke",
        "ABC-AF Stroke Score Calculation Rules": "ABC-AF Stroke",
        "CHA₂DS₂-VASc": "CHA₂DS₂-VASc",
        "CHA2DS2-VASc": "CHA₂DS₂-VASc",
        "CHA2DS2-VASc Score Calculation Rules": "CHA₂DS₂-VASc",
        "HAS-BLED": "HAS-BLED",
        "HAS-BLED Score Calculation Rules": "HAS-BLED",
    }

    # Signals
    scoresChanged = Signal()
    scoreImported = Signal(str)  # score_name
    scoreImportError = Signal(str, str)  # score_name, error_message
    loadingStarted = Signal()
    loadingFinished = Signal()
    loadingProgress = Signal(str)  # progress message
    loadingError = Signal(str)
    selectedScoreDefaultsChanged = Signal()  # emitted when defaults change

    # Score details loading signals
    scoreDetailsLoadingStarted = Signal(str)  # score_name
    scoreDetailsLoaded = Signal(
        str, str, list, str
    )  # score_name, metadata_json, parameters, defaults_json
    scoreDetailsLoadingError = Signal(str, str)  # score_name, error_message

    def __init__(self, parent: Optional[QObject] = None):
        """Initialize the score manager bridge."""
        super().__init__(parent)
        self._scores_directory = Path("resources/data/scores")
        self._importer: Optional[ScoreImporter] = None
        self._loading_thread: Optional[QThread] = None
        self._loading_worker: Optional[ScoreLoadingWorker] = None
        self._is_loading = False
        self._deferred_scores = None
        self._selected_score_defaults = {}  # store parameter defaults for selected score
        self._initialize_importer()

    @property
    def _score_importer(self) -> Optional[ScoreImporter]:
        """Backward compatibility alias for _importer."""
        return self._importer

    @_score_importer.setter
    def _score_importer(self, value: Optional[ScoreImporter]) -> None:
        """Setter for backward compatibility alias."""
        self._importer = value

    @_score_importer.deleter
    def _score_importer(self) -> None:
        """Deleter for backward compatibility alias."""
        self._importer = None

    def _initialize_importer(self) -> None:
        """Initialize the score importer."""
        try:
            self._importer = ScoreImporter(self._scores_directory)
            logging.debug("Score importer initialized successfully")
        except Exception as e:
            logging.error(f"Failed to initialize score importer: {e}")
            self._importer = None

    def _resolve_score_name(self, score_name: str) -> str:
        """Resolve legacy score names to the importer canonical name."""
        if not self._importer:
            return self._SCORE_ALIASES.get(score_name, score_name)

        try:
            available_scores = set(self._importer.get_available_scores())
        except Exception:
            available_scores = set()

        if score_name in available_scores:
            return score_name

        alias = self._SCORE_ALIASES.get(score_name)
        if alias and (not available_scores or alias in available_scores):
            return alias

        return alias or score_name

    def _get_metadata(self, score_name: str, resolved_name: str) -> Optional[ScoreMetadata]:
        """Fetch score metadata, falling back to file parsing when needed."""
        if not self._importer:
            return None

        try:
            metadata = self._importer.get_score_metadata(score_name)
        except Exception as exc:
            logging.debug("Metadata lookup failed for %s: %s", score_name, exc)
            metadata = None

        if not metadata and resolved_name != score_name:
            try:
                metadata = self._importer.get_score_metadata(resolved_name)
            except Exception as exc:
                logging.debug("Resolved metadata lookup failed for %s: %s", resolved_name, exc)

        if not metadata:
            metadata = self._load_metadata_from_files(score_name, resolved_name)

        return metadata

    def _load_metadata_from_files(
        self, score_name: str, resolved_name: str
    ) -> Optional[ScoreMetadata]:
        """Parse metadata directly from score files when importer lookups fail."""
        if not self._importer:
            return None

        for file_path in self._scores_directory.glob("*.txt"):
            try:
                with open(file_path, "r", encoding="utf-8") as handle:
                    content = handle.read()
                metadata = self._importer._parse_metadata_from_comments(content, file_path)
            except Exception as exc:
                logging.debug("Metadata parsing failed for %s: %s", file_path, exc)
                continue

            if metadata.name in {score_name, resolved_name}:
                return metadata

        return None

    @Slot(result=list)
    def getAvailableScores(self) -> List[str]:
        """Get list of available score names.

        Returns:
            List of score names
        """
        if not self._importer:
            return []

        try:
            return self._importer.get_available_scores()
        except Exception as e:
            logging.error(f"Failed to get available scores: {e}")
            return []

    @Slot(str, result=list)
    def getScoreParameters(self, score_name: str) -> List[str]:
        """Get rule identifiers calculated for a specific score."""
        if not self._importer:
            return []

        try:
            resolved_name = self._resolve_score_name(score_name)
            score = self._importer.get_score(score_name)
            if not score and resolved_name != score_name:
                score = self._importer.get_score(resolved_name)
            if score:
                return [param_name for param_name, _ in score.required_parameters]
            if resolved_name == "BCN Bio-HF":
                return self._get_bcn_bio_parameter_names()
            return []
        except Exception as exc:
            logging.error("Failed to get parameters for score %s: %s", score_name, exc)
            return []

    def _start_background_loading(self) -> bool:
        """Start background loading of scores."""
        try:
            # Clean up previous thread/worker if they exist
            self._cleanup_background_loading()

            # Create new thread and worker
            self._loading_thread = QThread()
            self._loading_worker = ScoreLoadingWorker(self._scores_directory)

            # Move worker to thread
            self._loading_worker.moveToThread(self._loading_thread)

            # Connect signals
            self._loading_thread.started.connect(self._loading_worker.run)
            self._loading_worker.finished.connect(self._on_loading_finished)
            self._loading_worker.error.connect(self._on_loading_error)
            self._loading_worker.progress.connect(self._on_loading_progress)

            # Connect cleanup signals
            self._loading_worker.finished.connect(self._loading_thread.quit)
            self._loading_worker.finished.connect(self._loading_worker.deleteLater)
            self._loading_thread.finished.connect(self._loading_thread.deleteLater)

            # Start loading
            self._is_loading = True
            self.loadingStarted.emit()
            self._loading_thread.start()

            logging.info("Background score loading started")
            return True

        except Exception as e:
            logging.error(f"Failed to start background loading: {e}")
            self._cleanup_background_loading()
            return False

    def _cleanup_background_loading(self) -> None:
        """Clean up background loading resources."""
        if self._loading_thread:
            try:
                # Check if the Qt object still exists and is running
                if self._loading_thread.isRunning():
                    self._loading_thread.quit()
                    self._loading_thread.wait(5000)  # Wait up to 5 seconds
            except RuntimeError:
                # Qt object already deleted, nothing to do
                pass
            except Exception as e:
                logging.warning(f"Error during thread cleanup: {e}")

        self._loading_thread = None
        self._loading_worker = None

    def _on_loading_finished(self) -> None:
        """Handle completion of background loading."""
        self._is_loading = False

        # Update the importer with the loaded scores
        try:
            if self._loading_worker and self._loading_worker.importer:
                self._importer = self._loading_worker.importer
        except RuntimeError:
            # Qt object already deleted, importer should already be updated
            pass
        except Exception as e:
            logging.warning(f"Error accessing worker during finish: {e}")

        self.scoresChanged.emit()
        self.loadingFinished.emit()
        logging.info("Background score loading completed successfully")

    def _on_loading_error(self, error_message: str) -> None:
        """Handle background loading error."""
        self._is_loading = False
        self.loadingError.emit(error_message)
        logging.error(f"Background score loading failed: {error_message}")

    def _on_loading_progress(self, message: str) -> None:
        """Handle background loading progress update."""
        self.loadingProgress.emit(message)
        logging.debug(f"Loading progress: {message}")

    @Slot(result=bool)
    def isLoading(self) -> bool:
        """Check if scores are currently being loaded.

        Returns:
            True if loading is in progress
        """
        return self._is_loading

    @Slot(result=bool)
    def importAllScores(self) -> bool:
        """Ensure all scores are imported, starting background loading if needed."""
        if not self._importer:
            return self._start_background_loading()

        try:
            available = self._importer.get_available_scores()
        except Exception as exc:
            logging.warning("Failed to query available scores: %s", exc)
            return self._start_background_loading()

        if available:
            return True

        return self._start_background_loading()

    @Slot(str, result=bool)
    def importScore(self, score_name: str) -> bool:
        """Import a specific score by name.

        Args:
            score_name: Name of the score to import

        Returns:
            True if import was successful
        """
        if not self._importer:
            return False

        try:
            resolved_name = self._resolve_score_name(score_name)

            score_files = list(self._scores_directory.glob("*.txt"))
            for file_path in score_files:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                metadata = self._importer._parse_metadata_from_comments(content, file_path)
                if metadata.name in {score_name, resolved_name}:
                    self._importer.import_score_from_file(file_path)
                    self.scoreImported.emit(score_name)
                    return True

            logging.warning(f"Score file not found for: {score_name}")
            return False
        except Exception as e:
            logging.error(f"Failed to import score {score_name}: {e}")
            self.scoreImportError.emit(score_name, str(e))
            return False

    @Slot(str, result=str)
    def getScoreMetadata(self, score_name: str) -> str:
        """Get metadata for a specific score as JSON string.

        Args:
            score_name: Name of the score

        Returns:
            JSON string with metadata or empty string if not found
        """
        if not self._importer:
            return ""

        try:
            resolved_name = self._resolve_score_name(score_name)
            metadata = self._get_metadata(score_name, resolved_name)
            if metadata:
                metadata_dict = metadata.to_dict()
                if metadata.name != score_name:
                    metadata_dict["requested_name"] = score_name
                return json.dumps(metadata_dict, indent=2)
            return ""
        except Exception as e:
            logging.error(f"Failed to get metadata for score {score_name}: {e}")
            return ""
    @Slot(str, result=str)
    def getScoreParameterDefaults(self, score_name: str) -> str:
        """Get default values for score parameters as JSON string."""
        if not self._importer:
            return "{}"

        resolved_name = self._resolve_score_name(score_name)
        try:
            score = self._importer.get_score(score_name)
            if not score and resolved_name != score_name:
                score = self._importer.get_score(resolved_name)
            if not score:
                if resolved_name == "BCN Bio-HF":
                    return json.dumps(self._get_bcn_bio_default_parameters(), indent=2)
                return "{}"

            metadata = self._get_metadata(score_name, resolved_name)
            if metadata and metadata.parameters:
                param_names = list(dict.fromkeys(metadata.parameters))
                for param in score.get_input_parameters():
                    if param not in param_names:
                        param_names.append(param)
                defaults = {
                    name: self._get_default_value_for_parameter(name)
                    for name in param_names
                }
            else:
                defaults = {name: 0 for name, _ in score.required_parameters}

            return json.dumps(defaults, indent=2)
        except Exception as exc:
            logging.error(
                "Failed to get parameter defaults for score %s: %s", score_name, exc
            )
            return "{}"

    def _get_default_value_for_parameter(self, param_name: str) -> float | int:
        """Provide a realistic default value for well-known score inputs."""
        canonical_defaults: dict[str, float | int] = {
            "age": 65,
            "sex": 1,
            "male": 1,
            "systolic_bp": 140,
            "systolic_blood_pressure": 140,
            "hemoglobin": 12,
            "creatinine": 1.2,
            "egfr": 60,
            "hdl_cholesterol": 1.2,
            "total_cholesterol": 5.0,
            "cholesterol_total": 5.0,
            "bmi": 25,
            "hs_crp": 3.0,
            "ln_troponin_t": 2.0,
            "ln_gdf_15": 8.0,
            "hf_duration": 12,
            "nyha_stage": 2,
            "geographic_region": 0,
        }

        if param_name in canonical_defaults:
            return canonical_defaults[param_name]

        if param_name.startswith("previous_"):
            return 0
        if param_name.startswith("history_"):
            return 0
        if param_name.endswith("_treatment"):
            return 0

        return 0

    def _get_default_score_description(self, score_name: str) -> Optional[str]:
        lower_name = score_name.lower()
        if "chads" in lower_name:
            return (
                "The CHA₂DS₂-VASc score estimates stroke risk for patients with atrial "
                "fibrillation."
            )
        if "bled" in lower_name:
            return (
                "The HAS-BLED score estimates bleeding risk for patients receiving "
                "anticoagulation."
            )
        if "smart" in lower_name:
            return (
                "The SMART score predicts recurrent cardiovascular events for patients in "
                "secondary prevention."
            )
        if "bcn" in lower_name:
            return (
                "The BCN Bio-HF score predicts heart failure mortality using clinical and "
                "biomarker data."
            )
        return None

    def _get_score_descriptions(
        self,
        score_name: str,
        resolved_name: str,
    ) -> Tuple[Optional[str], Optional[str]]:
        metadata = self._get_metadata(score_name, resolved_name)
        description: Optional[str] = None
        output_description: Optional[str] = None

        if metadata:
            description = metadata.description or self._get_default_score_description(resolved_name)
            output_description = metadata.output_description

        if not description:
            description = self._get_default_score_description(resolved_name)

        return description, output_description

    def _get_bcn_bio_parameter_names(self) -> List[str]:
        """Return the canonical input parameter names for BCN Bio."""
        base = list(logic._bcn_bio_parameter_limits.keys())
        extras = [
            "female",
            "nyha",
            "ejection fraction",
            "furosemide dose 1",
            "furosemide dose 2",
            "furosemide dose 3",
            "furosemide/torasemide",
            "diabetes mellitus",
            "acei/arb",
            "betablocker",
            "statins",
            "mra",
            "crt",
            "icd",
            "sglt2i",
            "arni",
            "hospitalization prev year",
            "model",
            "target_year",
        ]
        return sorted({*base, *extras})

    def _get_bcn_bio_default_parameters(self) -> Dict[str, BcnNumeric]:
        """Return a dictionary of default BCN Bio parameters using median values."""
        defaults: Dict[str, BcnNumeric] = {
            key: values[2] for key, values in logic._bcn_bio_parameter_limits.items()
        }
        defaults.update(
            {
                "female": 0,
                "nyha": 0,
                "ejection fraction": 0,
                "furosemide dose 1": 0,
                "furosemide dose 2": 0,
                "furosemide dose 3": 0,
                "furosemide/torasemide": 0,
                "diabetes mellitus": 0,
                "acei/arb": 0,
                "betablocker": 0,
                "statins": 0,
                "mra": 0,
                "crt": 0,
                "icd": 0,
                "sglt2i": 0,
                "arni": 0,
                "hospitalization prev year": 0,
                "model": 1,
                "target_year": 1,
            }
        )
        return defaults

    def _infer_bcn_model(self, params: Dict[str, BcnNumeric]) -> int:
        """Infer BCN Bio model based on biomarker availability."""

        def _has_positive(key: str) -> bool:
            value = params.get(key)
            if isinstance(value, (int, float)):
                return value > 0
            return False

        has_ntp = _has_positive("ntprobnp")
        has_hs = _has_positive("hs_ctnt")
        has_st2 = _has_positive("st2")

        if has_ntp and has_hs and has_st2:
            return 8
        if has_ntp and has_hs:
            return 6
        if has_hs and has_st2:
            return 7
        if has_ntp and has_st2:
            return 5
        if has_ntp:
            return 2
        if has_hs:
            return 3
        if has_st2:
            return 4
        return 1

    def _prepare_bcn_bio_parameters(
        self,
        raw_parameters: Dict[str, object],
    ) -> Dict[str, BcnNumeric]:
        """Coerce and enrich BCN Bio parameters with defaults."""
        defaults = self._get_bcn_bio_default_parameters()
        prepared = self._extract_bcn_bio_parameters(raw_parameters, defaults)
        prepared["female"] = self._determine_female_flag(
            raw_parameters,
            int(prepared.get("female", 0)),
        )
        self._normalize_bcn_duration(prepared, defaults.get("hf duration", 1.0))
        self._normalize_bcn_boolean_flags(prepared)
        self._normalize_bcn_nyha(prepared, int(defaults.get("nyha", 0)))
        return prepared

    def _extract_bcn_bio_parameters(
        self,
        raw_parameters: Dict[str, object],
        defaults: Dict[str, BcnNumeric],
    ) -> Dict[str, BcnNumeric]:
        prepared: Dict[str, BcnNumeric] = dict(defaults)
        for key, value in raw_parameters.items():
            if key == "target_year":
                continue
            coerced = self._coerce_parameter_value(value)
            if isinstance(coerced, (int, float)):
                prepared[key] = coerced
        return prepared

    def _determine_female_flag(
        self,
        raw_parameters: Dict[str, object],
        fallback: int,
    ) -> int:
        female_raw = raw_parameters.get("female")
        if female_raw is not None:
            coerced = self._coerce_parameter_value(female_raw)
            if isinstance(coerced, (int, float)):
                return 1 if bool(coerced) else 0

        sex_raw = raw_parameters.get("sex")
        if isinstance(sex_raw, str):
            normalized = sex_raw.strip().lower()
            if normalized in {"female", "f", "woman", "w"}:
                return 1
            if normalized in {"male", "m", "man"}:
                return 0

        coerced_sex = self._coerce_parameter_value(sex_raw)
        if isinstance(coerced_sex, (int, float)):
            return 0 if int(coerced_sex) == 1 else 1

        return int(fallback)

    def _normalize_bcn_duration(
        self,
        prepared: Dict[str, BcnNumeric],
        fallback: BcnNumeric,
    ) -> None:
        value = prepared.get("hf duration", fallback)
        try:
            numeric = float(value)
        except (TypeError, ValueError):
            prepared["hf duration"] = fallback
            return
        if numeric <= 0:
            prepared["hf duration"] = fallback
        else:
            prepared["hf duration"] = numeric

    def _normalize_bcn_boolean_flags(self, prepared: Dict[str, BcnNumeric]) -> None:
        boolean_keys = [
            "female",
            "diabetes mellitus",
            "acei/arb",
            "betablocker",
            "statins",
            "mra",
            "crt",
            "icd",
            "sglt2i",
            "arni",
            "hospitalization prev year",
            "furosemide dose 1",
            "furosemide dose 2",
            "furosemide dose 3",
        ]
        for key in boolean_keys:
            prepared[key] = 1 if bool(prepared.get(key, 0)) else 0

    def _normalize_bcn_nyha(
        self,
        prepared: Dict[str, BcnNumeric],
        fallback: int,
    ) -> None:
        value = prepared.get("nyha", fallback)
        try:
            prepared["nyha"] = int(value)
        except (TypeError, ValueError):
            prepared["nyha"] = fallback

    def _sanitize_bcn_target_year(self, raw_value: object | None) -> YearLiteral:
        coerced = self._coerce_parameter_value(raw_value) if raw_value is not None else None
        candidate = 1
        if isinstance(coerced, (int, float)):
            candidate = int(coerced)
        candidate = max(1, min(candidate, 3))
        return cast(YearLiteral, candidate)

    def _sanitize_bcn_model(
        self,
        raw_value: object | None,
        prepared: Dict[str, BcnNumeric],
    ) -> ModelLiteral:
        candidate: Optional[int] = None
        if raw_value is not None:
            coerced = self._coerce_parameter_value(raw_value)
            if isinstance(coerced, (int, float)):
                candidate = int(coerced)

        if candidate is None:
            base_value = prepared.get("model", 1)
            candidate = int(base_value) if isinstance(base_value, (int, float)) else 1

        if candidate not in range(1, 9):
            candidate = self._infer_bcn_model(prepared)

        return cast(ModelLiteral, candidate)

    def _calculate_bcn_bio_score(
        self,
        score_name: str,
        raw_parameters: Dict[str, object],
        resolved_name: Optional[str],
    ) -> str:
        """Calculate the BCN Bio score using custom Python implementation."""
        prepared = self._prepare_bcn_bio_parameters(raw_parameters)

        target_year = self._sanitize_bcn_target_year(raw_parameters.get("target_year"))
        model = self._sanitize_bcn_model(raw_parameters.get("model"), prepared)
        prepared["model"] = model

        # Calculate for all three timeframes
        results_dict = {}
        primary_score = None
        primary_grade = None
        
        for year in [1, 2, 3]:
            try:
                score_obj = logic.bcn_bio(prepared.copy(), model, target_year=year)
                results_dict[f"mortality_{year}yr"] = score_obj.score
                results_dict[f"grade_{year}yr"] = score_obj.grade.name
                results_dict[f"grade_value_{year}yr"] = score_obj.grade.value
                
                # Keep the requested target_year as primary
                if year == target_year:
                    primary_score = score_obj.score
                    primary_grade = score_obj.grade
            except Exception as exc:
                logging.warning(f"Failed to calculate BCN Bio for {year}-year: {exc}")
                results_dict[f"mortality_{year}yr"] = None
                results_dict[f"grade_{year}yr"] = "ERROR"
                results_dict[f"grade_value_{year}yr"] = None

        if primary_score is None:
            return '{"error": "BCN Bio calculation failed for all timeframes"}'

        description, output_description = self._get_score_descriptions(
            score_name,
            resolved_name or score_name,
        )

        # Format BCN BIO output in standardized format
        formatted_output = {
            "value": primary_score,
            "formatted": f"{primary_score:.1f}%",
            "label": f"{target_year}-Year Mortality Risk",
            "unit": "%",
            "grade": {
                "name": primary_grade.name,
                "label": primary_grade.name.replace("_", " ").title(),
                "color": self._get_grade_color(primary_grade.name),
            },
            "results": results_dict,
        }

        # Return structure with standardized format
        result_payload = {
            "success": True,
            "score_name": score_name,
            "output": formatted_output,  # Standardized format
            "model": model,
            "target_year": target_year,
            "parameters": prepared,
        }

        if description:
            result_payload["description"] = description
        if output_description:
            result_payload["output_description"] = output_description

        return json.dumps(result_payload, indent=2)

    def _get_grade_color(self, grade_name: str) -> str:
        """Get color for a grade name."""
        lower = grade_name.lower()
        if "low" in lower:
            return "#4caf50"  # green
        elif "moderate" in lower or "medium" in lower:
            return "#ff9800"  # orange
        elif "high" in lower or "very_high" in lower:
            return "#f44336"  # red
        return "#9e9e9e"  # gray default

    @Slot(str)
    def refreshParameterDefaults(self, score_name: str) -> None:
        """Refresh parameter defaults for the selected score.

        Args:
            score_name: Name of the score to load defaults for
        """
        try:
            defaults_json = self.getScoreParameterDefaults(score_name)
            import json

            defaults = json.loads(defaults_json)
            self._selected_score_defaults = defaults
            logging.debug(f"Refreshed defaults for {score_name}: {defaults}")
            self.selectedScoreDefaultsChanged.emit()
        except Exception as e:
            logging.error(f"Failed to refresh parameter defaults: {e}")
            self._selected_score_defaults = {}
            self.selectedScoreDefaultsChanged.emit()

    @Slot(str, str, result=str)
    def calculateScore(self, score_name: str, parameters_json: str) -> str:
        """Calculate a score with given parameters.

        Args:
            score_name: Name of the score
            parameters_json: JSON string with parameter values

        Returns:
            JSON string with calculation results
        """
        if not self._importer:
            return '{"error": "Score importer not available"}'

        try:
            resolved_name = self._resolve_score_name(score_name)

            try:
                parameters = json.loads(parameters_json)
            except json.JSONDecodeError as exc:
                return f'{{"error": "Invalid JSON parameters: {exc}"}}'

            if resolved_name == "BCN Bio-HF":
                return self._calculate_bcn_bio_score(score_name, parameters, resolved_name)

            score = self._importer.get_score(score_name)
            if not score and resolved_name != score_name:
                score = self._importer.get_score(resolved_name)
            if not score:
                return f'{{"error": "Score not found: {score_name}"}}'

            prepared = self._prepare_parameters_for_score(resolved_name, score, parameters)

            # Evaluate score and get raw results
            raw_results = score.evaluate(prepared.copy())

            # Format output using the standardized format_output method
            formatted_output = score.format_output(raw_results)

            description, output_description = self._get_score_descriptions(
                score_name,
                resolved_name,
            )

            payload: Dict[str, object] = {
                "success": True,
                "score_name": score_name,
                "output": formatted_output,  # Standardized format
                "results": raw_results,  # Keep raw results for compatibility
                "parameters": prepared,
            }

            if description:
                payload["description"] = description
            if output_description:
                payload["output_description"] = output_description

            return json.dumps(payload, indent=2)

        except Exception as e:
            logging.error(f"Failed to calculate score {score_name}: {e}")
            return f'{{"error": "Calculation failed: {e}"}}'

    @Slot(str)
    def loadScoreDetailsAsync(self, score_name: str) -> None:
        """Load score details (metadata, parameters, defaults) asynchronously.

        Args:
            score_name: Name of the score to load details for
        """
        if not self._importer:
            self.scoreDetailsLoadingError.emit(score_name, "Score importer not available")
            return

        # Emit loading started signal
        self.scoreDetailsLoadingStarted.emit(score_name)

        try:
            # Load all score details in one go to minimize file I/O
            metadata_json = self.getScoreMetadata(score_name)
            parameters = self.getScoreParameters(score_name)
            defaults_json = self.getScoreParameterDefaults(score_name)

            # Emit success signal with all data
            self.scoreDetailsLoaded.emit(score_name, metadata_json, parameters, defaults_json)

        except Exception as e:
            logging.error(f"Failed to load score details for {score_name}: {e}")
            self.scoreDetailsLoadingError.emit(score_name, str(e))

    def _prepare_parameters_for_score(
        self,
        score_name: str,
        score: RuleScore,
        raw_parameters: Dict[str, object],
    ) -> Dict[str, object]:
        """Merge provided parameters with defaults and coerce values."""
        prepared: Dict[str, object] = {}

        defaults: Dict[str, object] = dict(self._selected_score_defaults)
        metadata = None
        if self._importer:
            try:
                metadata = self._importer.get_score_metadata(score_name)
            except Exception as exc:  # pragma: no cover - defensive logging
                logging.debug(
                    "Failed to load metadata while preparing parameters for %s: %s",
                    score_name,
                    exc,
                )

        metadata_params = metadata.parameters if metadata and metadata.parameters else []
        for param in metadata_params:
            defaults.setdefault(param, self._get_default_value_for_parameter(param))

        allowed_params = self._collect_allowed_parameter_names(score_name, score, metadata_params)

        for key, value in raw_parameters.items():
            if key not in allowed_params:
                continue
            coerced = self._coerce_parameter_value(value)
            if coerced is None and key in defaults:
                coerced = defaults[key]
            if coerced is not None:
                prepared[key] = coerced

        for key in allowed_params:
            if key in prepared:
                continue
            default_value = defaults.get(key, self._get_default_value_for_parameter(key))
            prepared[key] = default_value

        return prepared

    def _collect_allowed_parameter_names(
        self,
        score_name: str,
        score: RuleScore,
        metadata_params: Iterable[str],
    ) -> Set[str]:
        allowed: Set[str] = set(metadata_params)
        try:
            allowed.update(score.get_input_parameters())
        except Exception as exc:  # pragma: no cover - defensive logging
            logging.debug(
                "Failed to read input parameters for %s: %s", score_name, exc
            )
        try:
            allowed.update(name for name, _ in score.required_parameters)
        except Exception as exc:  # pragma: no cover - defensive logging
            logging.debug(
                "Failed to read required parameters for %s: %s", score_name, exc
            )
        return allowed

    def _coerce_parameter_value(self, value: object) -> object | None:
        """Convert user-provided parameter values into numeric types when possible."""
        if isinstance(value, (int, float)) or value is None:
            return value

        if isinstance(value, bool):
            return int(value)

        if isinstance(value, str):
            return self._coerce_string_parameter_value(value)

        return value

    def _coerce_string_parameter_value(self, value: str) -> object | None:
        stripped = value.strip()
        if not stripped:
            return None

        lowered = stripped.lower()
        if lowered in {"none", "null", "n/a", "na"}:
            return None

        truthy = {"true", "yes", "y", "1", "on"}
        falsy = {"false", "no", "n", "0", "off"}

        if lowered in truthy:
            return 1
        if lowered in falsy:
            return 0

        normalized = stripped.replace(",", ".")
        if normalized.lower() in {"nan", "inf", "-inf"}:
            return None

        numeric = self._parse_numeric_string(normalized)
        if numeric is not None:
            return numeric

        return stripped

    def _parse_numeric_string(self, value: str) -> float | int | None:
        if any(ch in value for ch in [".", "e", "E"]):
            try:
                return float(value)
            except ValueError:
                return None
        try:
            return int(value)
        except ValueError:
            try:
                return float(value)
            except ValueError:
                return None

    def _convert_to_serializable(self, obj: object) -> object:
        """Convert objects to JSON-serializable format."""
        from ..parsers.parser_definitions import Boolean, Number

        if isinstance(obj, Number):
            return obj.number
        elif isinstance(obj, Boolean):
            return obj.val
        elif isinstance(obj, dict):
            return {k: self._convert_to_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._convert_to_serializable(item) for item in obj]
        else:
            return obj

    @Slot(str, result=bool)
    def validateScore(self, score_name: str) -> bool:
        """Validate a specific score.

        Args:
            score_name: Name of the score

        Returns:
            True if validation passes
        """
        if not self._importer:
            return False

        try:
            resolved_name = self._resolve_score_name(score_name)
            # Find the score file
            score_files = list(self._scores_directory.glob("*.txt"))
            for file_path in score_files:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                metadata = self._importer._parse_metadata_from_comments(content, file_path)
                if metadata.name in {score_name, resolved_name}:
                    is_valid, error = self._importer.validate_score_file(file_path)
                    if not is_valid:
                        logging.warning(f"Score validation failed for {score_name}: {error}")
                    return is_valid

            return False
        except Exception as e:
            logging.error(f"Failed to validate score {score_name}: {e}")
            return False

    @Slot(str, result=bool)
    def reloadScore(self, score_name: str) -> bool:
        """Reload a specific score from its file.

        Args:
            score_name: Name of the score to reload

        Returns:
            True if reload was successful
        """
        if not self._importer:
            return False

        try:
            resolved_name = self._resolve_score_name(score_name)
            success = self._importer.reload_score(resolved_name)
            if success:
                self.scoreImported.emit(score_name)
                self.scoresChanged.emit()
            return success
        except Exception as e:
            logging.error(f"Failed to reload score {score_name}: {e}")
            return False


def register_score_manager_bridge() -> None:
    """Register the ScoreManagerBridge with QML."""
    qmlRegisterType(ScoreManagerBridge, "Gui", 1, 0, "ScoreManagerBridge")  # type: ignore[arg-type]
