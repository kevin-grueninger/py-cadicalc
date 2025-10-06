"""Score management bridge for GUI integration."""

import logging
from pathlib import Path
from typing import List, Optional

from PySide6.QtCore import QObject, QThread, Signal, Slot
from PySide6.QtQml import qmlRegisterType

from ..score.importer import ScoreImporter
from .core import Bridge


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

    @Slot(result=bool)
    def importAllScores(self) -> bool:
        """Import all scores from the scores directory using background loading.

        Returns:
            True if background loading was started successfully
        """
        if self._is_loading:
            logging.warning("Score loading already in progress")
            return False

        if not self._importer:
            logging.error("Score importer not initialized")
            return False

        # Check if scores are already loaded
        try:
            available_scores = self._importer.get_available_scores()
            if available_scores:
                logging.info(
                    f"Scores already loaded ({len(available_scores)} scores), "
                    "skipping background loading"
                )
                # Still emit signals to update UI
                self.scoresChanged.emit()
                return True
        except Exception as e:
            logging.debug(f"Could not check existing scores: {e}")

        return self._start_background_loading()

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
            # Find the score file
            score_files = list(self._scores_directory.glob("*.txt"))
            for file_path in score_files:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                metadata = self._importer._parse_metadata_from_comments(content, file_path)
                if metadata.name == score_name:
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
            metadata = self._importer.get_score_metadata(score_name)
            if metadata:
                import json

                return json.dumps(metadata.to_dict(), indent=2)
            return ""
        except Exception as e:
            logging.error(f"Failed to get metadata for score {score_name}: {e}")
            return ""

    @Slot(str, result=list)
    def getScoreParameters(self, score_name: str) -> List[str]:
        """Get required input parameters for a specific score.

        This returns the actual input parameters that must be provided by the user,
        not all rule identifiers. Input parameters are variables that are referenced
        in the score rules but never defined (assigned) within the rules.

        Args:
            score_name: Name of the score

        Returns:
            List of input parameter names that must be provided
        """
        if not self._importer:
            return []

        try:
            score = self._importer.get_score(score_name)
            if score:
                # Use the new method to get only the actual input parameters
                return score.get_input_parameters()
            return []
        except Exception as e:
            logging.error(f"Failed to get parameters for score {score_name}: {e}")
            return []

    @Slot(str, result=str)
    def getScoreParameterDefaults(self, score_name: str) -> str:
        """Get default values for score parameters as JSON string.

        Args:
            score_name: Name of the score

        Returns:
            JSON string with default parameter values
        """
        if not self._importer:
            return "{}"

        try:
            # Get the score object
            score = self._importer.get_score(score_name)
            if not score:
                return "{}"

            # Get the actual input parameters (those that need to be provided by user)
            # This uses the new get_input_parameters() method which finds unresolved variables
            param_list = score.get_input_parameters()

            # Generate realistic default values only for actual input parameters
            defaults = {}
            for param_name in param_list:
                if param_name == "age":
                    defaults[param_name] = 65
                elif param_name in ["sex", "male"]:
                    defaults[param_name] = 1
                elif param_name in ["systolic_bp", "systolic_blood_pressure"]:
                    defaults[param_name] = 140
                elif param_name == "hemoglobin":
                    defaults[param_name] = 12
                elif param_name == "creatinine":
                    defaults[param_name] = 1.2
                elif param_name == "egfr":
                    defaults[param_name] = 60
                elif param_name == "hdl_cholesterol":
                    defaults[param_name] = 1.2
                elif param_name == "total_cholesterol":
                    defaults[param_name] = 5.0
                elif param_name == "cholesterol_total":
                    defaults[param_name] = 5.0
                elif param_name == "bmi":
                    defaults[param_name] = 25
                elif param_name == "hs_crp":
                    defaults[param_name] = 3.0
                elif param_name == "ln_troponin_t":
                    defaults[param_name] = 2.0
                elif param_name == "ln_gdf_15":
                    defaults[param_name] = 8.0
                elif param_name == "hf_duration":
                    defaults[param_name] = 12
                elif param_name == "nyha_stage":
                    defaults[param_name] = 2
                elif param_name == "geographic_region":
                    defaults[param_name] = 0
                elif (
                    param_name.startswith("previous_")
                    or param_name.startswith("history_")
                    or param_name.endswith("_treatment")
                ):
                    # Boolean parameters: previous conditions, treatments, etc.
                    defaults[param_name] = 0
                else:
                    # Default value for unknown parameters
                    defaults[param_name] = 0

            import json

            return json.dumps(defaults, indent=2)
        except Exception as e:
            logging.error(f"Failed to get parameter defaults for score {score_name}: {e}")
            return "{}"

    @Slot(result=dict)
    def getSelectedScoreDefaults(self) -> dict:
        """Get the selected score parameter defaults as a Python dict."""
        return self._selected_score_defaults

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
            import json

            # Get the score
            score = self._importer.get_score(score_name)
            if not score:
                return f'{{"error": "Score not found: {score_name}"}}'

            # Parse parameters
            try:
                parameters = json.loads(parameters_json)
            except json.JSONDecodeError as e:
                return f'{{"error": "Invalid JSON parameters: {e}"}}'

            # Calculate score (make a copy to avoid mutation)
            results = score.evaluate(parameters.copy())

            # Return results as JSON (score.evaluate now returns native Python types)
            return json.dumps(
                {
                    "success": True,
                    "score_name": score_name,
                    "results": results,
                    "parameters": parameters,
                },
                indent=2,
            )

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

    def _convert_to_serializable(self, obj: any) -> any:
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
            # Find the score file
            score_files = list(self._scores_directory.glob("*.txt"))
            for file_path in score_files:
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()
                metadata = self._importer._parse_metadata_from_comments(content, file_path)
                if metadata.name == score_name:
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
            success = self._importer.reload_score(score_name)
            if success:
                self.scoreImported.emit(score_name)
                self.scoresChanged.emit()
            return success
        except Exception as e:
            logging.error(f"Failed to reload score {score_name}: {e}")
            return False


def register_score_manager_bridge() -> None:
    """Register the ScoreManagerBridge with QML."""
    qmlRegisterType(ScoreManagerBridge, "Gui", 1, 0, "ScoreManagerBridge")
