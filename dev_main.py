import sys
from pathlib import Path

# Add the project root to sys.path to allow importing from the 'cadicalc' package
project_root = Path(__file__).resolve().parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from PySide6.QtCore import QCoreApplication, QFileSystemWatcher, Qt, QUrl, Slot
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine, qmlRegisterSingletonType
from PySide6.QtQuickControls2 import QQuickStyle

# Attempt to import TranslationBridge from the cadicalc package
try:
    from cadicalc.config import Config  # Import Config
    from cadicalc.gui import MainBridge, PatientDataModel, ScoreManagerBridge, TranslationBridge
    from cadicalc.resource import Resource, ResourceManager  # Import ResourceManager and Resource
except ImportError as e:
    print(f"Error: Could not import required bridges: {e}", file=sys.stderr)
    print(
        "Ensure dev_main.py is in the project root and cadicalc package is accessible.",
        file=sys.stderr,
    )
    sys.exit(-1)

# --- Globals to hold references needed by the reload slot ---
engine_ref = None
main_qml_url_ref = None
# Store watcher globally to prevent it from being garbage collected
watcher_ref = None
# ---


@Slot(str)
def handle_file_changed(path):
    """Slot to handle file change notifications from QFileSystemWatcher."""
    print(f"File changed: {path}. Reloading QML...")
    if engine_ref:
        engine_ref.clearComponentCache()

        # Remove old root objects to prevent duplication or old states
        # QQmlApplicationEngine.rootObjects() returns a list of QObject*
        # We need to copy this list before iterating if objects are deleted,
        # but Python's list copy handles this fine.
        root_objects = engine_ref.rootObjects()
        for obj in root_objects:
            obj.deleteLater()  # Schedule for deletion

        # Process pending events to ensure objects are deleted before reload
        QCoreApplication.processEvents()

        if main_qml_url_ref:
            engine_ref.load(main_qml_url_ref)
            if not engine_ref.rootObjects():
                print("Error: No root objects after reload. Check dev_main.qml.", file=sys.stderr)
        else:
            print("Error: main_qml_url_ref is not set.", file=sys.stderr)

    else:
        print("Error: engine_ref is not set.", file=sys.stderr)


def main():
    global engine_ref, main_qml_url_ref, watcher_ref

    # Ensure that the application handles high DPI scaling correctly
    QCoreApplication.setAttribute(Qt.AA_EnableHighDpiScaling)

    app = QGuiApplication(sys.argv)

    # --- Initialize ResourceManager and add default Config ---
    # This needs to be done before TranslationBridge or other parts
    # of cadicalc that might rely on config are initialized.
    rm = ResourceManager.instance()
    default_config = Config()
    rm.add_resource("config", Resource(default_config))
    # ---

    # Set a specific Qt Quick Controls style (e.g., Basic, Fusion, Material)
    # This helps in avoiding issues with native styles not supporting certain customizations
    # and ensures consistency with how app.py might set it.
    QQuickStyle.setStyle("Basic")

    engine_ref = QQmlApplicationEngine()

    # --- Path Setup ---
    # Directory of the current script (dev_main.py)
    # e.g., d:\masterarbeit_acribis\cadicalc
    script_dir = Path(__file__).resolve().parent

    # Path to Report.qml
    # e.g., d:\masterarbeit_acribis\cadicalc\resources\gui\Report.qml
    report_qml_file_path = script_dir / "resources" / "gui" / "Report2.qml"

    # Path to the main QML file for this test runner (dev_main.qml)
    # e.g., d:\masterarbeit_acribis\cadicalc\dev_main.qml
    main_qml_file_path = script_dir / "dev_main.qml"
    main_qml_url_ref = QUrl.fromLocalFile(str(main_qml_file_path))

    # --- QML Import Paths ---
    # The qmldir for "Gui 1.0" is in "resources/gui/"
    # So, "resources/" should be an import path.
    engine_ref.addImportPath(str(script_dir / "resources"))

    # --- Register Singletons and Context Properties ---
    # Register Style.qml as a singleton type for the "Gui" module
    style_qml_path = script_dir / "resources" / "gui" / "Style" / "Style.qml"
    qmlRegisterSingletonType(QUrl.fromLocalFile(str(style_qml_path)), "Gui", 1, 0, "Style")

    # Instantiate and register TranslationBridge
    translation_bridge = TranslationBridge()
    engine_ref.rootContext().setContextProperty("translate", translation_bridge)

    # Instantiate and register MainBridge (needed for Report.qml)
    main_bridge = MainBridge()
    engine_ref.rootContext().setContextProperty("mainBridge", main_bridge)

    # --- Initial Load ---
    engine_ref.load(main_qml_url_ref)
    if not engine_ref.rootObjects():
        print("Error: Could not load dev_main.qml or no root objects created.", file=sys.stderr)
        sys.exit(-1)

    # --- File Watcher for Hot Reloading ---
    watcher_ref = QFileSystemWatcher()
    if not report_qml_file_path.exists():
        print(
            f"Warning: Report.qml not found at {report_qml_file_path}. Hot reloading will not work for it.",
            file=sys.stderr,
        )
    else:
        watcher_ref.addPath(str(report_qml_file_path))
        watcher_ref.fileChanged.connect(handle_file_changed)
        print(f"Watching {report_qml_file_path} for changes...")

    exit_code = app.exec()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
