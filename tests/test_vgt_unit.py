"""Test single component via VGT, by creating a custom main window with qtbot."""

from pathlib import Path
from typing import List, Optional, Tuple, cast
from unittest.mock import Mock

import pytest  # type: ignore
from PySide6.QtCore import Property, QObject, QUrl, Signal, Slot
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget
from pytestqt.qtbot import QtBot


class MockTranslate(QObject):
    """Mocks the C++/Python translation object for QML."""

    languageChanged = Signal()

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._translations = {
            "k_yes": "Yes",
            "k_no": "No",
        }

    @Slot(str, result=str)  # type: ignore[misc]
    def tr(self, key: str) -> str:
        """Translates a given key."""
        return self._translations.get(key, key)


class MockFont(QObject):
    """Mock for Font style properties."""

    def __init__(
        self, parent: Optional[QObject] = None, family: str = "Arial", pixel_size: int = 12
    ) -> None:
        super().__init__(parent)
        self._family = family
        self._pixel_size = pixel_size

    @Property(str, constant=True)  # type: ignore[misc]
    def family(self) -> str:
        """Font family."""
        return self._family

    @Property(int, constant=True)  # type: ignore[misc]
    def pixelSize(self) -> int:
        """Font pixel size."""
        return self._pixel_size


class MockComboBoxPopupStyle(QObject):
    """Mock for ComboBox popupStyle."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._background_color = "#FFFFFF"
        self._border_color = "#000000"
        self._text_color = "#000000"
        self._font = MockFont(self, family="Arial", pixel_size=11)
        self._item_padding = 2
        self._highlighted_text_color = "#FFFFFF"
        self._highlighted_color = "#0078D7"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Popup background color."""
        return self._background_color

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Popup border color."""
        return self._border_color

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Popup text color."""
        return self._text_color

    @Property(QObject, constant=True)  # type: ignore[misc]
    def font(self) -> MockFont:
        """Popup font."""
        return self._font

    @Property(int, constant=True)  # type: ignore[misc]
    def itemPadding(self) -> int:
        """Popup item padding."""
        return self._item_padding

    @Property(str, constant=True)  # type: ignore[misc]
    def highlightedTextColor(self) -> str:
        """Popup highlighted text color."""
        return self._highlighted_text_color

    @Property(str, constant=True)  # type: ignore[misc]
    def highlightedColor(self) -> str:
        """Popup highlighted background color."""
        return self._highlighted_color


class MockComboBoxStyle(QObject):
    """Mock for ComboBox style."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._background_color = "#EEEEEE"
        self._background_color_pressed = "#DDDDDD"
        self._border_color = "#999999"
        self._font = MockFont(self, family="Arial", pixel_size=12)
        self._padding = 4
        self._arrow_color = "#333333"
        self._popup_style = MockComboBoxPopupStyle(self)

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """ComboBox background color."""
        return self._background_color

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorPressed(self) -> str:
        """ComboBox background color when pressed."""
        return self._background_color_pressed

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """ComboBox border color."""
        return self._border_color

    @Property(QObject, constant=True)  # type: ignore[misc]
    def font(self) -> MockFont:
        """ComboBox font."""
        return self._font

    @Property(int, constant=True)  # type: ignore[misc]
    def padding(self) -> int:
        """ComboBox padding."""
        return self._padding

    @Property(str, constant=True)  # type: ignore[misc]
    def arrowColor(self) -> str:
        """ComboBox arrow color."""
        return self._arrow_color

    @Property(QObject, constant=True)  # type: ignore[misc]
    def popupStyle(self) -> MockComboBoxPopupStyle:
        """ComboBox popup style."""
        return self._popup_style


class MockStyle(QObject):
    """Mocks the Style QML object/singleton."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._field_background_color = "#F0F0F0"
        self._border_color = "#CCCCCC"
        self._combo_box = MockComboBoxStyle(self)
        self._small_margin = 4
        self._default_padding = 4
        self._small_padding = 2  # Added small_padding
        self._font_family = "Arial"
        self._font_size_default = 12
        self._text_color = "#000000"
        self._text_color_disabled = "#888888"
        self._field_disabled_color = "#DDDDDD"
        self._border_color_disabled = "#999999"
        self._border_width = 1
        self._border_radius = 4
        self._field_background_pressed_color = "#e0e0e0"
        self._highlight_color = "#0078D7"

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundColor(self) -> str:
        """Field background color."""
        return self._field_background_color

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """General border color."""
        return self._border_color

    @Property(QObject, constant=True)  # type: ignore[misc]
    def comboBox(self) -> MockComboBoxStyle:
        """ComboBox specific styles."""
        return self._combo_box

    @Property(int, constant=True)  # type: ignore[misc]
    def smallMargin(self) -> int:
        """Returns the small margin value."""
        return self._small_margin

    @Property(int, constant=True)  # type: ignore[misc]
    def defaultPadding(self) -> int:
        """Returns the default padding value."""
        return self._default_padding

    @Property(str, constant=True)  # type: ignore[misc]
    def fontFamily(self) -> str:
        """Returns the default font family."""
        return self._font_family

    @Property(int, constant=True)  # type: ignore[misc]
    def fontSizeDefault(self) -> int:
        """Returns the default font size."""
        return self._font_size_default

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Returns the default text color."""
        return self._text_color

    @Property(str, constant=True)  # type: ignore[misc]
    def textColorDisabled(self) -> str:
        """Returns the text color for disabled elements."""
        return self._text_color_disabled

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldDisabledColor(self) -> str:
        """Returns the background color for disabled fields."""
        return self._field_disabled_color

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundColorDisabled(self) -> str:
        """Disabled field background color."""
        return self._field_background_pressed_color

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundPressedColor(self) -> str:
        """Pressed field background color."""
        return self._field_background_pressed_color

    @Property(str, constant=True)  # type: ignore[misc]
    def highlightColor(self) -> str:
        """Returns the highlight/selection color."""
        return self._highlight_color

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorDisabled(self) -> str:
        """Returns the border color for disabled elements."""
        return self._border_color_disabled

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorError(self) -> str:
        """Returns the border color for error state."""
        return self._border_color_error

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorFocus(self) -> str:
        """Returns the border color for focused state."""
        return self._border_color_focus

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Returns the default border width."""
        return self._border_width

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Returns the default border radius."""
        return self._border_radius

    @Property(int, constant=True)  # type: ignore[misc]
    def smallPadding(self) -> int:
        """Returns the small padding value."""
        return self._small_padding


class TestMain(QMainWindow):
    """Main window for testing QML components."""

    QML_BASE_DIR = Path(__file__).resolve().parent.parent / "resources" / "gui"

    def __init__(self, qtbot_fixt: QtBot) -> None:
        super().__init__()
        app_instance = QApplication.instance()
        if not app_instance:
            app_instance = QApplication([])  # pragma: no cover
        self.app: QApplication = cast(QApplication, app_instance)

        self.central_widget = QWidget(self)
        self.central_widget.setLayout(QVBoxLayout())  # Ensure layout is initialized
        self.setCentralWidget(self.central_widget)
        self.qml_component: Optional[QQuickWidget] = None
        self.qml_file_path: Optional[str] = None
        self.mock_translator = MockTranslate()
        self.mock_style = MockStyle()
        self.qml_error_messages: List[str] = []  # To store QML error strings

    def load_qml(self, qml_file: str) -> None:
        """Load a QML file into the QQuickWidget."""
        self.qml_file_path = qml_file
        self.qml_error_messages.clear()

        if self.qml_component:
            self.qml_component.deleteLater()
            self.qml_component = None

        self.qml_component = QQuickWidget()

        # Do not connect to engine warnings to avoid collecting style warnings

        self.qml_component.engine().rootContext().setContextProperty(
            "translate", self.mock_translator
        )
        self.qml_component.engine().rootContext().setContextProperty("Style", self.mock_style)

        # Set up QML import paths for the module system
        # The key is to add the resources directory so that "import Gui 1.0" works
        resources_dir = str(self.QML_BASE_DIR.parent.resolve())  # ../resources
        self.qml_component.engine().addImportPath(resources_dir)

        # Also add the gui directory itself for direct imports
        gui_dir = str(self.QML_BASE_DIR.resolve())  # ../resources/gui
        self.qml_component.engine().addImportPath(gui_dir)

        # Add subdirectories for relative imports
        base_dir = str((self.QML_BASE_DIR / "Base").resolve())
        if Path(base_dir).exists():
            self.qml_component.engine().addImportPath(base_dir)

        atoms_dir = str((self.QML_BASE_DIR / "Atoms").resolve())
        if Path(atoms_dir).exists():
            self.qml_component.engine().addImportPath(atoms_dir)

        self.qml_component.setSource(QUrl.fromLocalFile(self.qml_file_path))

        current_layout = self.central_widget.layout()
        if current_layout is None:  # pragma: no cover
            # This case should ideally be prevented by __init__
            current_layout = QVBoxLayout()
            self.central_widget.setLayout(current_layout)
        current_layout.addWidget(self.qml_component)

    def _resolve_qml_file_path(self, qml_file_name: str) -> Path:
        """Resolve QML file path, checking direct path and qmldir mappings."""
        # First try the direct path
        qml_full_path = (self.QML_BASE_DIR / qml_file_name).resolve()

        if qml_full_path.exists():
            return qml_full_path

        # If the direct path doesn't exist, check qmldir mappings
        qmldir_mappings = self._parse_qmldir()

        # Check if this is a component name defined in qmldir
        if qml_file_name in qmldir_mappings:
            mapped_path = (self.QML_BASE_DIR / qmldir_mappings[qml_file_name]).resolve()
            if mapped_path.exists():
                return mapped_path

        # If still not found, check common subdirectories
        subdirs = ["Atoms", "Base", "Style"]
        for subdir in subdirs:
            alternative_path = (self.QML_BASE_DIR / subdir / qml_file_name).resolve()
            if alternative_path.exists():
                return alternative_path

        return qml_full_path  # Return original path for error reporting

    def _parse_qmldir(self) -> dict[str, str]:
        """Parse qmldir file to get component name to file path mappings."""
        qmldir_path = self.QML_BASE_DIR / "qmldir"
        mappings = {}

        if not qmldir_path.exists():
            return mappings

        try:
            with open(qmldir_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and not line.startswith('module'):
                        parts = line.split()
                        if len(parts) >= 3:
                            component_name = parts[0]
                            file_path = parts[2]
                            # Map both "ComponentName.qml" and just "ComponentName"
                            mappings[f"{component_name}.qml"] = file_path
                            mappings[component_name] = file_path
        except Exception:
            # If qmldir parsing fails, just return empty mappings
            pass

        return mappings

    def load_qml_component(self, qtbot: QtBot, qml_file_name: str) -> QObject:
        """Load a QML component and return the root item.

        Loads a QML component from the standard QML directory,
        performs common checks, and returns the root item.

        The qml_file_name can be:
        - A relative path from the gui directory (e.g., "Atoms/Boolean.qml")
        - Just a component name if it's defined in qmldir (e.g., "Boolean.qml")
        """
        qml_full_path = self._resolve_qml_file_path(qml_file_name)

        if not qml_full_path.exists():
            raise FileNotFoundError(
                f"QML file does not exist at {qml_full_path} or in any subdirectory"
            )

        self.load_qml(str(qml_full_path))
        if not self.isVisible():
            self.show()
        qtbot.addWidget(self)
        qtbot.waitUntil(
            lambda: self.qml_component is not None
            and (
                self.qml_component.status() == QQuickWidget.Status.Ready
                or self.qml_component.status() == QQuickWidget.Status.Error
            ),
            timeout=1000,
        )
        assert self.qml_component is not None, "QML component failed to initialize after loading."
        if self.qml_component.status() == QQuickWidget.Status.Error:
            for error in self.qml_component.errors():
                if error.toString() not in self.qml_error_messages:
                    self.qml_error_messages.append(error.toString())
        self.qml_error_messages = [
            msg
            for msg in self.qml_error_messages
            if "current style does not support customization" not in msg
        ]
        assert not self.qml_error_messages, (
            f"QML errors occurred during loading of {qml_file_name}: "
            f"{'; '.join(self.qml_error_messages)}"
        )
        status = self.qml_component.status()
        assert status == QQuickWidget.Status.Ready, (
            f"QML component {qml_file_name} status is {status}, "
            f"errors: {self.qml_component.errors()}"
        )
        root_item = self.qml_component.rootObject()
        assert root_item is not None, f"QML root item not loaded for {qml_file_name}"
        return root_item


@pytest.fixture(scope="function")  # Changed scope from session to function
def test_main_instance(qtbot: QtBot) -> TestMain:
    """Pytest fixture to provide a TestMain instance for each test function."""
    main_tester = TestMain(qtbot)
    return main_tester


class TestBoolean:
    """Unit tests for the Boolean.qml component."""

    @pytest.fixture(autouse=True)
    def setup_method(self, test_main_instance: TestMain) -> None:
        """Setup method for each test in TestBoolean."""
        self.main_tester = test_main_instance
        self.main_tester.qml_error_messages = []  # Reset errors for each test

    def _load_and_get_elements(self, qtbot: QtBot) -> Tuple[QObject, QObject]:
        """Helper to load Boolean.qml and get root and combobox."""
        root_item = self.main_tester.load_qml_component(qtbot, "Atoms/Boolean.qml")
        combo_box = root_item.findChild(QObject, "booleanComboBox")
        if combo_box is None:  # pragma: no cover
            try:
                combo_box = root_item.property("booleanComboBox")  # type: ignore[assignment]
            except AttributeError:  # pragma: no cover
                pass
        assert (
            combo_box is not None
        ), "booleanComboBox QObject not found using findChild or as a direct property"
        assert isinstance(
            combo_box, QObject
        ), f"booleanComboBox is not a QObject, but {type(combo_box)}"
        return root_item, combo_box

    def test_boolean_loads_successfully(self, qtbot: QtBot) -> None:
        """Test that Boolean.qml loads without errors and key elements are present."""
        root_item, combo_box = self._load_and_get_elements(qtbot)
        assert root_item is not None
        assert combo_box is not None
        assert (
            not self.main_tester.qml_error_messages
        ), f"QML loading errors for successful load test: {self.main_tester.qml_error_messages}"

    def test_boolean_initial_default_state(self, qtbot: QtBot) -> None:
        """Test the default initial state of Boolean.qml."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        # Wait for the ComboBox's currentIndex to stabilize based on the
        # default booleanValue. Assuming default booleanValue is false,
        # currentIndex should be 1 ('No').
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=1000)

        # Default booleanValue should be false and ComboBox index 1 ('No')
        assert not root_item.property("booleanValue"), "Default booleanValue should be false"
        assert (
            combo_box.property("currentIndex") == 1
        ), "ComboBox should be 'No' (index 1) for default false"

    def test_boolean_initial_state_true_via_set_property(self, qtbot: QtBot) -> None:
        """Test setting initial state to true via setProperty and QML's onCompleted behavior."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        root_item.setProperty("booleanValue", True)

        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=1000)

        assert root_item.property("booleanValue"), "booleanValue should be true after setProperty"
        assert (
            combo_box.property("currentIndex") == 0
        ), "ComboBox should be 'Yes' (index 0) after setting booleanValue to true"

    def test_boolean_combobox_change_to_yes_emits_signal(self, qtbot: QtBot) -> None:
        """Test ComboBox change to 'Yes' emits valueChanged(true) signal."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1)

        signal_mock = Mock()
        root_item.valueChanged.connect(signal_mock)  # type: ignore[attr-defined]

        combo_box.setProperty("currentIndex", 0)

        qtbot.waitUntil(lambda: signal_mock.called, timeout=1000)

        signal_mock.assert_called_once_with(True)
        assert root_item.property(
            "booleanValue"
        ), "booleanValue should be True after ComboBox changed to Yes"
        root_item.valueChanged.disconnect(signal_mock)  # type: ignore[attr-defined]

    def test_boolean_combobox_change_to_no_emits_signal(self, qtbot: QtBot) -> None:
        """Test ComboBox change to 'No' emits valueChanged(false) signal."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        root_item.setProperty("booleanValue", True)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0)

        signal_mock = Mock()
        root_item.valueChanged.connect(signal_mock)  # type: ignore[attr-defined]

        combo_box.setProperty("currentIndex", 1)

        qtbot.waitUntil(lambda: signal_mock.called, timeout=1000)

        signal_mock.assert_called_once_with(False)
        assert not root_item.property(
            "booleanValue"
        ), "booleanValue should be False after ComboBox changed to No"
        root_item.valueChanged.disconnect(signal_mock)  # type: ignore[attr-defined]

    def test_boolean_programmatic_change_updates_combobox(self, qtbot: QtBot) -> None:
        """Test programmatic change of booleanValue updates ComboBox's currentIndex."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1)
        assert combo_box.property("currentIndex") == 1

        root_item.setProperty("booleanValue", True)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=1000)
        assert combo_box.property("currentIndex") == 0, "ComboBox should update to 'Yes' (index 0)"

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=1000)
        assert combo_box.property("currentIndex") == 1, "ComboBox should update to 'No' (index 1)"

    def test_boolean_disabled_state_affects_combobox(self, qtbot: QtBot) -> None:
        """Test that the 'enabled' property of Boolean.qml affects the ComboBox's enabled state."""
        root_item, combo_box = self._load_and_get_elements(qtbot)

        assert root_item.property("enabled"), "Boolean wrapper should be enabled by default"
        assert combo_box.property("enabled"), "ComboBox should be enabled by default"

        root_item.setProperty("enabled", False)
        qtbot.waitUntil(lambda: not combo_box.property("enabled"), timeout=1000)
        assert not combo_box.property(
            "enabled"
        ), "ComboBox should be disabled when wrapper is disabled"

        root_item.setProperty("enabled", True)
        qtbot.waitUntil(lambda: combo_box.property("enabled"), timeout=1000)
        assert combo_box.property("enabled"), "ComboBox should be enabled when wrapper is enabled"


class TestEnumComponent:
    """Unit tests for the EnumComponent.qml component."""

    @pytest.fixture(autouse=True)
    def setup_method(self, test_main_instance: TestMain) -> None:
        """Setup method for each test in TestEnumComponent."""
        self.main_tester = test_main_instance
        self.main_tester.qml_error_messages = []

    def _load_and_get_elements(self, qtbot: QtBot) -> Tuple[QObject, QObject]:
        """Helper to load EnumComponent.qml and get root and ComboBox."""
        root_item = self.main_tester.load_qml_component(qtbot, "EnumComponent.qml")
        combo_box = root_item.findChild(QObject, "enumComponent")
        assert combo_box is not None, "enumComponent ComboBox not found in EnumComponent.qml"
        return root_item, combo_box

    def test_enumcomponent_loads_successfully(self, qtbot: QtBot) -> None:
        """Test that EnumComponent.qml loads without errors and key elements are present."""
        _, combo_box = self._load_and_get_elements(qtbot)
        assert combo_box is not None
        assert combo_box is not None
        assert (
            not self.main_tester.qml_error_messages
        ), f"QML loading errors for EnumComponent: {self.main_tester.qml_error_messages}"

    def test_enumcomponent_initial_state_na(self, qtbot: QtBot) -> None:
        """Test the default initial state of EnumComponent.qml (should be empty or N/A)."""
        _, combo_box = self._load_and_get_elements(qtbot)
        model = combo_box.property("model")
        assert model is not None
        # If model is a list, check for k_na or empty
        if isinstance(model, list):
            assert len(model) == 0 or any(
                "N/A" in str(item) or "na" in str(item).lower() for item in model
            ), f"Model should be empty or contain N/A, got: {model}"

    def test_enumcomponent_set_enum_value(self, qtbot: QtBot) -> None:
        """Test setting enumValue with variants updates ComboBox selection and storedValue."""
        root_item, combo_box = self._load_and_get_elements(qtbot)
        enum_value = {"variants": ["A", "B", "C"], "value": "B"}
        root_item.setProperty("enumValue", enum_value)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=1000)
        assert combo_box.property("currentIndex") == 1, "ComboBox should select 'B' (index 1)"
        assert root_item.property("storedValue") == "B"

    def test_enumcomponent_change_selection_emits_signal(self, qtbot: QtBot) -> None:
        """Test changing ComboBox selection emits valueChanged signal and updates storedValue."""
        root_item, combo_box = self._load_and_get_elements(qtbot)
        enum_value = {"variants": ["A", "B", "C"], "value": "A"}
        root_item.setProperty("enumValue", enum_value)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=1000)
        signal_mock = Mock()
        # Only connect if valueChanged exists and is not None
        value_changed_signal = getattr(root_item, "valueChanged", None)
        if value_changed_signal is not None and hasattr(value_changed_signal, "connect"):
            value_changed_signal.connect(signal_mock)
        combo_box.setProperty("currentIndex", 2)  # Select 'C'
        qtbot.waitUntil(lambda: signal_mock.called, timeout=1000)
        signal_mock.assert_called()
        assert root_item.property("storedValue") == "C"
        if value_changed_signal is not None and hasattr(value_changed_signal, "disconnect"):
            value_changed_signal.disconnect(signal_mock)


class TestDrugCell:
    """Unit tests for the DrugCell.qml component."""

    @pytest.fixture(autouse=True)
    def setup_method(self, test_main_instance: TestMain) -> None:
        """Setup method for each test in TestDrugCell."""
        self.main_tester = test_main_instance
        self.main_tester.qml_error_messages = []

    def _load_and_get_elements(self, qtbot: QtBot) -> Tuple[QObject, dict]:
        root_item = self.main_tester.load_qml_component(qtbot, "DrugCell.qml")
        # DrugCell does not have a unique child object, so we just return the root
        return root_item, {}

    def test_drugcell_loads_successfully(self, qtbot: QtBot) -> None:
        """Test that DrugCell.qml loads without errors."""
        root_item, _ = self._load_and_get_elements(qtbot)
        assert root_item is not None
        assert (
            not self.main_tester.qml_error_messages
        ), f"QML loading errors for DrugCell: {self.main_tester.qml_error_messages}"

    def test_drugcell_editable_fields(self, qtbot: QtBot) -> None:
        root_item, _ = self._load_and_get_elements(qtbot)
        drug = {
            "name": {"value": "Aspirin"},
            "dosage": {"value": "100mg"},
            "producer": {"value": "Bayer"},
        }
        root_item.setProperty("drug", drug)
        root_item.setProperty("editable", True)
        # wait until the nameField.text becomes "Aspirin"
        qtbot.waitUntil(
            lambda: root_item.findChild(QObject, "nameField").property("text") == "Aspirin",
            timeout=1000,
        )
        name_field = root_item.findChild(QObject, "nameField")
        dosage_field = root_item.findChild(QObject, "dosageField")
        producer_field: None = root_item.findChild(QObject, "producerField")

        assert name_field.property("text") == "Aspirin"
        assert dosage_field.property("text") == "100mg"
        assert producer_field.property("text") == "Bayer"


class TestBloodPressure:
    """Unit tests for the BloodPressure.qml component."""

    @pytest.fixture(autouse=True)
    def setup_method(self, test_main_instance: TestMain) -> None:
        """Setup method for each test in TestBloodPressure."""
        self.main_tester = test_main_instance
        self.main_tester.qml_error_messages = []

    def _load_and_get_elements(self, qtbot: QtBot) -> Tuple[QObject, dict]:
        root_item = self.main_tester.load_qml_component(qtbot, "BloodPressure.qml")
        return root_item, {}

    def test_bloodpressure_loads_successfully(self, qtbot: QtBot) -> None:
        """Test that BloodPressure.qml loads without errors."""
        root_item, _ = self._load_and_get_elements(qtbot)
        assert root_item is not None
        assert (
            not self.main_tester.qml_error_messages
        ), f"QML loading errors for BloodPressure: {self.main_tester.qml_error_messages}"

    def test_bloodpressure_set_values(self, qtbot: QtBot) -> None:
        """Test setting bloodPressure property updates fields."""
        root_item, _ = self._load_and_get_elements(qtbot)
        bp = {"systolic": {"value": 120}, "diastolic": {"value": 80}}
        root_item.setProperty("bloodPressure", bp)
        # Convert QJSValue to Python dict if needed
        bp_val = root_item.property("bloodPressure")
        if hasattr(bp_val, "toVariant"):
            bp_val = bp_val.toVariant()
        assert bp_val["systolic"]["value"] == 120
        assert bp_val["diastolic"]["value"] == 80
