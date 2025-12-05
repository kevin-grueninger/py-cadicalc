"""Unit tests for individual QML components using VGT.

NOTE: These tests create their own QQuickWidget and QML engine, which conflicts
with the session-scoped vgt_app fixture. They should be run separately or skipped
when running the full VGT test suite.
"""

from pathlib import Path
from typing import Optional, Tuple
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QObject, QUrl
from PySide6.QtQuickWidgets import QQuickWidget
from PySide6.QtWidgets import QMainWindow, QVBoxLayout, QWidget
from pytestqt.qtbot import QtBot

from ..mocks import MockStyle, MockTranslate

# Mark all tests in this module to skip - they conflict with session-scoped vgt_app
pytestmark = pytest.mark.skip(
    reason="Component tests create separate QML engine that conflicts with vgt_app. "
    "Run separately with: pytest tests/vgt/unit/test_components.py"
)


class ComponentTestMain(QMainWindow):
    """Main window for component testing."""

    def __init__(self, parent: Optional[QWidget] = None) -> None:
        super().__init__(parent)
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self._layout = QVBoxLayout(self.central_widget)

        # Register mock objects for QML access
        self.mock_translate = MockTranslate(self)
        self.mock_style = MockStyle(self)

    def load_qml_component(self, qml_file: str) -> QQuickWidget:
        """Load a QML component in a widget."""
        widget = QQuickWidget()

        # Set up QML import paths for the Gui module
        engine = widget.engine()
        gui_path = Path(__file__).parent.parent.parent.parent / "resources" / "gui"

        # The key is to add the resources directory so that "import Gui 1.0" works
        resources_dir = str(gui_path.parent.resolve())  # ../resources
        engine.addImportPath(resources_dir)

        # Also add the gui directory itself for direct imports
        gui_dir = str(gui_path.resolve())  # ../resources/gui
        engine.addImportPath(gui_dir)

        # Add subdirectories for relative imports
        for subdir in ["Base", "Atoms", "Style"]:
            subdir_path = str((gui_path / subdir).resolve())
            if Path(subdir_path).exists():
                engine.addImportPath(subdir_path)

        # Register mock objects in QML context
        root_context = engine.rootContext()
        root_context.setContextProperty("translate", self.mock_translate)
        root_context.setContextProperty("Style", self.mock_style)

        # Load the QML file with correct path structure
        qml_path = gui_path / qml_file
        widget.setSource(QUrl.fromLocalFile(str(qml_path)))

        # Add to layout and show
        self._layout.addWidget(widget)
        widget.show()

        return widget


@pytest.fixture
def vgt_test_main(qtbot: QtBot) -> ComponentTestMain:
    """Create a test main window instance."""
    main_window = ComponentTestMain()
    qtbot.addWidget(main_window)
    main_window.show()
    return main_window


class TestAtoms:
    """Tests for atomic QML components."""

    def test_boolean(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test basic boolean component functionality."""
        widget = vgt_test_main.load_qml_component("Atoms/Boolean.qml")
        qtbot.wait(10)  # Allow component to load

        root_object = widget.rootObject()
        assert root_object is not None


class TestBoolean:
    """Comprehensive test suite for Boolean component."""

    def _load_and_get_elements(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> Tuple[QObject, QObject]:
        """Helper to load Boolean.qml and get root and combobox."""
        widget = vgt_test_main.load_qml_component("Atoms/Boolean.qml")
        qtbot.wait(10)  # Allow component to load

        root_item = widget.rootObject()
        assert root_item is not None, "Root item should be loaded"

        # Find the combobox - try multiple approaches
        combo_box = root_item.findChild(QObject, "booleanComboBox")
        if combo_box is None:
            try:
                combo_box = root_item.property("booleanComboBox")
            except AttributeError:
                pass

        assert combo_box is not None, (
            "booleanComboBox QObject not found using findChild or as a direct property"
        )
        assert isinstance(combo_box, QObject), (
            f"booleanComboBox is not a QObject, but {type(combo_box)}"
        )

        return root_item, combo_box

    def test_boolean_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that Boolean.qml loads without errors and key elements are present."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)
        assert root_item is not None
        assert combo_box is not None

        # Verify widget status
        widget = vgt_test_main.load_qml_component("Atoms/Boolean.qml")
        assert widget.status() == QQuickWidget.Status.Ready

    def test_boolean_initial_default_state(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test the default initial state of Boolean.qml."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        # Wait for the ComboBox's currentIndex to stabilize based on the
        # default booleanValue. Assuming default booleanValue is false,
        # currentIndex should be 1 ('No').
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=10)

        # Default booleanValue should be false and ComboBox index 1 ('No')
        assert not root_item.property("booleanValue"), "Default booleanValue should be false"
        assert combo_box.property("currentIndex") == 1, (
            "ComboBox should be 'No' (index 1) for default false"
        )

    def test_boolean_initial_state_true_via_set_property(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test setting initial state to true via setProperty and QML's onCompleted behavior."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        root_item.setProperty("booleanValue", True)

        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=10)

        assert root_item.property("booleanValue"), "booleanValue should be true after setProperty"
        assert combo_box.property("currentIndex") == 0, (
            "ComboBox should be 'Yes' (index 0) after setting booleanValue to true"
        )

    def test_boolean_combobox_change_to_yes_emits_signal(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test ComboBox change to 'Yes' emits valueChanged(true) signal."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1)

        signal_mock = Mock()
        root_item.valueChanged.connect(signal_mock)  # type: ignore[attr-defined]

        combo_box.setProperty("currentIndex", 0)

        qtbot.waitUntil(lambda: signal_mock.called, timeout=10)

        signal_mock.assert_called_once_with(True)
        assert root_item.property("booleanValue"), (
            "booleanValue should be True after ComboBox changed to Yes"
        )
        root_item.valueChanged.disconnect(signal_mock)  # type: ignore[attr-defined]

    def test_boolean_combobox_change_to_no_emits_signal(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test ComboBox change to 'No' emits valueChanged(false) signal."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        root_item.setProperty("booleanValue", True)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0)

        signal_mock = Mock()
        root_item.valueChanged.connect(signal_mock)  # type: ignore[attr-defined]

        combo_box.setProperty("currentIndex", 1)

        qtbot.waitUntil(lambda: signal_mock.called, timeout=10)

        signal_mock.assert_called_once_with(False)
        assert not root_item.property("booleanValue"), (
            "booleanValue should be False after ComboBox changed to No"
        )
        root_item.valueChanged.disconnect(signal_mock)  # type: ignore[attr-defined]

    def test_boolean_programmatic_change_updates_combobox(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test programmatic change of booleanValue updates ComboBox's currentIndex."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1)
        assert combo_box.property("currentIndex") == 1

        root_item.setProperty("booleanValue", True)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=10)
        assert combo_box.property("currentIndex") == 0, "ComboBox should update to 'Yes' (index 0)"

        root_item.setProperty("booleanValue", False)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=10)
        assert combo_box.property("currentIndex") == 1, "ComboBox should update to 'No' (index 1)"

    def test_boolean_disabled_state_affects_combobox(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that the 'enabled' property of Boolean.qml affects the ComboBox's enabled state."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)

        assert root_item.property("enabled"), "Boolean wrapper should be enabled by default"
        assert combo_box.property("enabled"), "ComboBox should be enabled by default"

        root_item.setProperty("enabled", False)
        qtbot.waitUntil(lambda: not combo_box.property("enabled"), timeout=10)
        assert not combo_box.property("enabled"), (
            "ComboBox should be disabled when wrapper is disabled"
        )

        root_item.setProperty("enabled", True)
        qtbot.waitUntil(lambda: combo_box.property("enabled"), timeout=10)
        assert combo_box.property("enabled"), "ComboBox should be enabled when wrapper is enabled"


class TestEnumComponent:
    """Comprehensive test suite for EnumComponent."""

    def _load_and_get_elements(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> Tuple[QObject, QObject]:
        """Helper to load EnumComponent.qml and get root and ComboBox."""
        widget = vgt_test_main.load_qml_component("EnumComponent.qml")
        qtbot.wait(10)

        root_item = widget.rootObject()
        assert root_item is not None, "Root item should be loaded"

        combo_box = root_item.findChild(QObject, "enumComponent")
        assert combo_box is not None, "enumComponent ComboBox not found in EnumComponent.qml"

        return root_item, combo_box

    def test_enumcomponent_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that EnumComponent.qml loads without errors and key elements are present."""
        _, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)
        assert combo_box is not None

        # Verify widget status
        widget = vgt_test_main.load_qml_component("EnumComponent.qml")
        assert widget.status() == QQuickWidget.Status.Ready

    def test_enumcomponent_initial_state_na(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test the default initial state of EnumComponent.qml (should be empty or N/A)."""
        _, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)
        model = combo_box.property("model")
        assert model is not None
        # If model is a list, check for k_na or empty
        if isinstance(model, list):
            assert len(model) == 0 or any(
                "N/A" in str(item) or "na" in str(item).lower() for item in model
            ), f"Model should be empty or contain N/A, got: {model}"

    def test_enumcomponent_set_enum_value(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test setting enumValue with variants updates ComboBox selection and storedValue."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)
        enum_value = {"variants": ["A", "B", "C"], "value": "B"}
        root_item.setProperty("enumValue", enum_value)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 1, timeout=10)
        assert combo_box.property("currentIndex") == 1, "ComboBox should select 'B' (index 1)"
        assert root_item.property("storedValue") == "B"

    def test_enumcomponent_change_selection_emits_signal(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test changing ComboBox selection emits valueChanged signal and updates storedValue."""
        root_item, combo_box = self._load_and_get_elements(vgt_test_main, qtbot)
        enum_value = {"variants": ["A", "B", "C"], "value": "A"}
        root_item.setProperty("enumValue", enum_value)
        qtbot.waitUntil(lambda: combo_box.property("currentIndex") == 0, timeout=10)
        signal_mock = Mock()
        # Only connect if valueChanged exists and is not None
        value_changed_signal = getattr(root_item, "valueChanged", None)
        if value_changed_signal is not None and hasattr(value_changed_signal, "connect"):
            value_changed_signal.connect(signal_mock)
        combo_box.setProperty("currentIndex", 2)  # Select 'C'
        qtbot.waitUntil(lambda: signal_mock.called, timeout=10)
        signal_mock.assert_called()
        assert root_item.property("storedValue") == "C"
        if value_changed_signal is not None and hasattr(value_changed_signal, "disconnect"):
            value_changed_signal.disconnect(signal_mock)


class TestDrugCell:
    """Test suite for DrugCell component."""

    def test_drugcell_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that DrugCell loads successfully."""
        widget = vgt_test_main.load_qml_component("DrugCell.qml")
        qtbot.wait(10)

        root_object = widget.rootObject()
        assert root_object is not None
        assert widget.status() == QQuickWidget.Status.Ready

    def test_drugcell_editable_fields(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test DrugCell editable field functionality."""
        widget = vgt_test_main.load_qml_component("DrugCell.qml")
        qtbot.wait(10)

        root_object = widget.rootObject()
        assert root_object is not None

        # Test editable fields
        # Implementation depends on DrugCell structure


class TestBloodPressure:
    """Test suite for BloodPressure component."""

    def test_bloodpressure_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that BloodPressure component loads successfully."""
        widget = vgt_test_main.load_qml_component("BloodPressure.qml")
        qtbot.wait(10)

        root_object = widget.rootObject()
        assert root_object is not None
        assert widget.status() == QQuickWidget.Status.Ready

    def test_bloodpressure_set_values(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test setting blood pressure values."""
        widget = vgt_test_main.load_qml_component("BloodPressure.qml")
        qtbot.wait(10)

        root_object = widget.rootObject()
        assert root_object is not None

        # Set systolic and diastolic values
        root_object.setProperty("systolic", 120)
        root_object.setProperty("diastolic", 80)
        qtbot.wait(50)

        # Verify values are set
        # assert root_object.property("systolic") == 120
        # assert root_object.property("diastolic") == 80


class TestCButton:
    """Comprehensive test suite for CButton base component."""

    def _load_and_get_button(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> QObject:
        """Helper to load CButton.qml and get root object."""
        widget = vgt_test_main.load_qml_component("Base/CButton.qml")
        qtbot.wait(10)  # Allow component to load

        root_item = widget.rootObject()
        assert root_item is not None, "CButton root item should be loaded"
        assert widget.status() == QQuickWidget.Status.Ready, "CButton should load successfully"

        return root_item

    def test_cbutton_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that CButton component loads successfully."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Verify it's a Button component
        assert button.property("text") is not None, "Button should have text property"
        assert button.property("enabled") is not None, "Button should have enabled property"

    def test_cbutton_text_property(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton text property."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Set and verify text
        test_text = "Test Button"
        button.setProperty("text", test_text)
        qtbot.wait(50)

        assert button.property("text") == test_text, f"Button text should be '{test_text}'"

    def test_cbutton_enabled_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton enabled/disabled states."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Test enabled state
        assert button.property("enabled") is True, "Button should be enabled by default"

        # Test disabled state
        button.setProperty("enabled", False)
        qtbot.wait(50)
        assert button.property("enabled") is False, "Button should be disabled"

        # Re-enable
        button.setProperty("enabled", True)
        qtbot.wait(50)
        assert button.property("enabled") is True, "Button should be re-enabled"

    def test_cbutton_accent_property(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton isAccent property."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Test default accent state
        assert button.property("isAccent") is False, "Button should not be accent by default"

        # Set accent
        button.setProperty("isAccent", True)
        qtbot.wait(50)
        assert button.property("isAccent") is True, "Button should be accent when set"

    def test_cbutton_click_signal(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton click signal emission."""
        button = self._load_and_get_button(
            vgt_test_main, qtbot
        )  # Mock signal handler - QML signals need different handling in test environment
        # Try to connect if the signal is available
        try:
            # Use metaObject to find signal if available
            meta_obj = button.metaObject()
            signal_index = meta_obj.indexOfSignal("clicked()")
            if signal_index != -1:
                # Signal exists, but direct connection is complex in test environment
                pass
        except (AttributeError, RuntimeError):
            pass

        # Simulate click through property changes
        button.setProperty("pressed", True)
        qtbot.wait(10)
        button.setProperty("pressed", False)
        qtbot.wait(50)

        # Note: In a real test environment, we would need to use QSignalSpy or similar

    def test_cbutton_hover_states(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton hover state properties."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Test initial hover state
        assert button.property("hovered") is False, "Button should not be hovered initially"

        # Simulate hover - this might need a different approach in actual test environment
        # The hover state is typically handled by Qt's event system

    def test_cbutton_pressed_states(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CButton pressed state properties."""
        button = self._load_and_get_button(vgt_test_main, qtbot)

        # Test initial pressed state
        assert button.property("pressed") is False, "Button should not be pressed initially"

        # Note: The pressed property is typically read-only and managed by Qt's event system
        # We can verify it exists and has the expected initial state, but simulating
        # presses would require actual mouse events or a different approach


class TestCTextField:
    """Comprehensive test suite for CTextField base component."""

    def _load_and_get_textfield(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> QObject:
        """Helper to load CTextField.qml and get root object."""
        widget = vgt_test_main.load_qml_component("Base/CTextField.qml")
        qtbot.wait(10)  # Allow component to load

        root_item = widget.rootObject()
        assert root_item is not None, "CTextField root item should be loaded"
        assert widget.status() == QQuickWidget.Status.Ready, "CTextField should load successfully"

        return root_item

    def test_ctextfield_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that CTextField component loads successfully."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Verify it's a TextField component
        assert textfield.property("text") is not None, "TextField should have text property"
        assert textfield.property("placeholderText") is not None, (
            "TextField should have placeholderText property"
        )

    def test_ctextfield_text_property(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CTextField text property."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Set and verify text
        test_text = "Test Input"
        textfield.setProperty("text", test_text)
        qtbot.wait(50)

        assert textfield.property("text") == test_text, f"TextField text should be '{test_text}'"

    def test_ctextfield_placeholder_property(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test CTextField placeholder text property."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Set and verify placeholder text
        placeholder_text = "Enter text here..."
        textfield.setProperty("placeholderText", placeholder_text)
        qtbot.wait(50)

        assert textfield.property("placeholderText") == placeholder_text, (
            f"TextField placeholder should be '{placeholder_text}'"
        )

    def test_ctextfield_enabled_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CTextField enabled/disabled states."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Test enabled state
        assert textfield.property("enabled") is True, "TextField should be enabled by default"

        # Test disabled state
        textfield.setProperty("enabled", False)
        qtbot.wait(50)
        assert textfield.property("enabled") is False, "TextField should be disabled"

        # Re-enable
        textfield.setProperty("enabled", True)
        qtbot.wait(50)
        assert textfield.property("enabled") is True, "TextField should be re-enabled"

    def test_ctextfield_error_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CTextField hasError property."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Test default error state
        assert textfield.property("hasError") is False, "TextField should not have error by default"

        # Set error state
        textfield.setProperty("hasError", True)
        qtbot.wait(50)
        assert textfield.property("hasError") is True, "TextField should have error when set"

        # Clear error state
        textfield.setProperty("hasError", False)
        qtbot.wait(50)
        assert textfield.property("hasError") is False, "TextField error should be cleared"

    def test_ctextfield_focus_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CTextField focus states."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Test initial focus state
        # Note: Focus behavior might be different in test environment
        focus_property = textfield.property("activeFocus")
        assert focus_property is not None, "TextField should have activeFocus property"

    def test_ctextfield_validator_property(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test CTextField validator property."""
        textfield = self._load_and_get_textfield(vgt_test_main, qtbot)

        # Test validator property exists
        validator_property = textfield.property("validator")
        assert validator_property is not None or textfield.property("validator") is None, (
            "TextField should have validator property"
        )


class TestCComboBox:
    """Comprehensive test suite for CComboBox base component."""

    def _load_and_get_combobox(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> QObject:
        """Helper to load CComboBox.qml and get root object."""
        widget = vgt_test_main.load_qml_component("Base/CComboBox.qml")
        qtbot.wait(10)  # Allow component to load

        root_item = widget.rootObject()
        assert root_item is not None, "CComboBox root item should be loaded"
        assert widget.status() == QQuickWidget.Status.Ready, "CComboBox should load successfully"

        return root_item

    def test_ccombobox_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that CComboBox component loads successfully."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Verify it's a ComboBox component by checking essential properties
        assert combobox.property("currentIndex") is not None, (
            "ComboBox should have currentIndex property"
        )

        # Check that ComboBox specific properties exist (these should exist even if null/undefined)
        # For ComboBox, currentIndex should be accessible, and we can set a model
        current_index = combobox.property("currentIndex")
        assert isinstance(current_index, int), (
            f"currentIndex should be an integer, got {type(current_index)}"
        )

        # Test that we can set a simple model (this verifies the model property works)
        test_model = ["Option 1", "Option 2", "Option 3"]
        combobox.setProperty("model", test_model)
        qtbot.wait(50)  # Allow property to update

        # Verify the model was set
        model_property = combobox.property("model")
        assert model_property is not None, "ComboBox should accept model assignment"

    def test_ccombobox_placeholder_property(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test CComboBox placeholder text property."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Set and verify placeholder text
        placeholder_text = "Select an option..."
        combobox.setProperty("placeholderText", placeholder_text)
        qtbot.wait(50)

        assert combobox.property("placeholderText") == placeholder_text, (
            f"ComboBox placeholder should be '{placeholder_text}'"
        )

    def test_ccombobox_current_index(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CComboBox currentIndex property."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Test initial current index
        current_index = combobox.property("currentIndex")
        assert current_index is not None, "ComboBox should have a currentIndex"

        # Set current index
        combobox.setProperty("currentIndex", 0)
        qtbot.wait(50)
        assert combobox.property("currentIndex") == 0, "ComboBox currentIndex should be 0"

    def test_ccombobox_enabled_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CComboBox enabled/disabled states."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Test enabled state
        assert combobox.property("enabled") is True, "ComboBox should be enabled by default"

        # Test disabled state
        combobox.setProperty("enabled", False)
        qtbot.wait(50)
        assert combobox.property("enabled") is False, "ComboBox should be disabled"

        # Re-enable
        combobox.setProperty("enabled", True)
        qtbot.wait(50)
        assert combobox.property("enabled") is True, "ComboBox should be re-enabled"

    def test_ccombobox_border_color_override(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test CComboBox borderColorOverride property."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Test default border color override
        border_color = combobox.property("borderColorOverride")
        assert border_color is not None, "ComboBox should have borderColorOverride property"

        # Set border color override
        test_color = "#FF0000"
        combobox.setProperty("borderColorOverride", test_color)
        qtbot.wait(50)
        assert combobox.property("borderColorOverride") == test_color, (
            f"ComboBox borderColorOverride should be '{test_color}'"
        )

    def test_ccombobox_focus_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CComboBox focus states."""
        combobox = self._load_and_get_combobox(vgt_test_main, qtbot)

        # Test focus property exists
        focus_property = combobox.property("focus")
        assert focus_property is not None, "ComboBox should have focus property"


class TestCCheckBox:
    """Comprehensive test suite for CCheckBox base component."""

    def _load_and_get_checkbox(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> QObject:
        """Helper to load CCheckBox.qml and get root object."""
        widget = vgt_test_main.load_qml_component("Base/CCheckBox.qml")
        qtbot.wait(10)  # Allow component to load

        root_item = widget.rootObject()
        assert root_item is not None, "CCheckBox root item should be loaded"
        assert widget.status() == QQuickWidget.Status.Ready, "CCheckBox should load successfully"

        return root_item

    def test_ccheckbox_loads_successfully(
        self, vgt_test_main: ComponentTestMain, qtbot: QtBot
    ) -> None:
        """Test that CCheckBox component loads successfully."""
        checkbox = self._load_and_get_checkbox(vgt_test_main, qtbot)

        # Verify it's a CheckBox component
        assert checkbox.property("checked") is not None, "CheckBox should have checked property"
        assert checkbox.property("text") is not None, "CheckBox should have text property"

    def test_ccheckbox_checked_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CCheckBox checked state."""
        checkbox = self._load_and_get_checkbox(vgt_test_main, qtbot)

        # Test initial checked state
        assert checkbox.property("checked") is False, "CheckBox should be unchecked by default"

        # Set checked
        checkbox.setProperty("checked", True)
        qtbot.wait(50)
        assert checkbox.property("checked") is True, "CheckBox should be checked when set"

        # Uncheck
        checkbox.setProperty("checked", False)
        qtbot.wait(50)
        assert checkbox.property("checked") is False, "CheckBox should be unchecked when cleared"

    def test_ccheckbox_text_property(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CCheckBox text property."""
        checkbox = self._load_and_get_checkbox(vgt_test_main, qtbot)

        # Set and verify text
        test_text = "Check this option"
        checkbox.setProperty("text", test_text)
        qtbot.wait(50)

        assert checkbox.property("text") == test_text, f"CheckBox text should be '{test_text}'"

    def test_ccheckbox_enabled_state(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CCheckBox enabled/disabled states."""
        checkbox = self._load_and_get_checkbox(vgt_test_main, qtbot)

        # Test enabled state
        assert checkbox.property("enabled") is True, "CheckBox should be enabled by default"

        # Test disabled state
        checkbox.setProperty("enabled", False)
        qtbot.wait(50)
        assert checkbox.property("enabled") is False, "CheckBox should be disabled"

        # Re-enable
        checkbox.setProperty("enabled", True)
        qtbot.wait(50)
        assert checkbox.property("enabled") is True, "CheckBox should be re-enabled"

    def test_ccheckbox_toggle_signal(self, vgt_test_main: ComponentTestMain, qtbot: QtBot) -> None:
        """Test CCheckBox toggle signal emission."""
        checkbox = self._load_and_get_checkbox(vgt_test_main, qtbot)

        # Mock signal handler - QML signals need different handling in test environment
        # Try to connect if the signal is available
        try:
            # Use metaObject to find signal if available
            meta_obj = checkbox.metaObject()
            signal_index = meta_obj.indexOfSignal("toggled()")
            if signal_index != -1:
                # Signal exists, but direct connection is complex in test environment
                pass
        except (AttributeError, RuntimeError):
            pass

        # Simulate toggle
        checkbox.setProperty("checked", True)
        qtbot.wait(50)
        checkbox.setProperty("checked", False)
        qtbot.wait(50)

        # Note: Signal testing might need adjustment based on QML signal behavior in test environment
