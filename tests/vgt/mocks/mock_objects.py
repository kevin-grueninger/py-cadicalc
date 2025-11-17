"""Mock utilities for VGT testing."""

from typing import Optional

from PySide6.QtCore import Property, QObject, Signal, Slot


class MockTableStyle(QObject):
    """Mock table style for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Table background color."""
        return "#FFFFFF"


class MockFieldStyle(QObject):
    """Mock field style for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Field background color."""
        return "#FFFFFF"


class MockTranslate(QObject):
    """Mock translate object for testing."""

    languageChanged = Signal()

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Slot(str, result=str)  # type: ignore[misc]
    def tr(self, key: str) -> str:
        """Mock translation function."""
        translations = {
            "k_na": "N/A",
            "k_yes": "Yes",
            "k_no": "No",
            "k_unknown": "Unknown",
            "k_add_section": "Add Section",
        }
        return translations.get(key, key)

    @Slot(str, result=str)  # type: ignore[misc]
    def tooltip(self, key: str) -> str:
        """Mock tooltip translation function."""
        tooltip_translations = {
            "k_t_rule_identifier": "Rule Identifier Tooltip",
            "k_t_rule_expression": "Rule Expression Tooltip",
            "k_t_select_language": "Select Language Tooltip",
        }
        return tooltip_translations.get(key, key)


class MockValueLoader(QObject):
    """Mock value loader for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._value = {"value": "test_value"}
        self._item = "test_item"

    @Property("QVariant", constant=False)  # type: ignore[misc]
    def value(self) -> dict:
        """Value property."""
        return self._value

    @value.setter  # type: ignore[misc]
    def value(self, val: dict) -> None:
        """Set value."""
        self._value = val

    @Property("QVariant", constant=False)  # type: ignore[misc]
    def item(self) -> str:
        """Item property."""
        return self._item

    @item.setter  # type: ignore[misc]
    def item(self, val: str) -> None:
        """Set item."""
        self._item = val


class MockTableItemDelegate(QObject):
    """Mock table item delegate for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._clickable = True

    @Property(bool, constant=False)  # type: ignore[misc]
    def clickable(self) -> bool:
        """Clickable property."""
        return self._clickable

    @clickable.setter  # type: ignore[misc]
    def clickable(self, val: bool) -> None:
        """Set clickable."""
        self._clickable = val


class MockTableRow(QObject):
    """Mock table row for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Slot(str)  # type: ignore[misc]
    def clicked(self, row: str) -> None:
        """Mock clicked handler."""
        pass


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
    """Mock for ComboBox popup style."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._font = MockFont(self)

    @Property(MockFont, constant=True)  # type: ignore[misc]
    def font(self) -> MockFont:
        """Font for popup."""
        return self._font

    @Property(int, constant=True)  # type: ignore[misc]
    def fontSize(self) -> int:
        """Font size for popup."""
        return 10

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Background color."""
        return "#FFFFFF"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Text color."""
        return "#10000"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Border color."""
        return "#CCCCCC"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Border width."""
        return 1

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Border radius."""
        return 4

    @Property(int, constant=True)  # type: ignore[misc]
    def padding(self) -> int:
        """Padding."""
        return 5


class MockComboBoxStyle(QObject):
    """Mock for ComboBox style."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)
        self._font = MockFont(self)
        self._popup = MockComboBoxPopupStyle(self)

    @Property(MockFont, constant=True)  # type: ignore[misc]
    def font(self) -> MockFont:
        """Font for combobox."""
        return self._font

    @Property(MockComboBoxPopupStyle, constant=True)  # type: ignore[misc]
    def popup(self) -> MockComboBoxPopupStyle:
        """Popup style."""
        return self._popup

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Background color."""
        return "#F0F0F0"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Border color."""
        return "#AAAAAA"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Border width."""
        return 1

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Border radius."""
        return 3

    @Property(int, constant=True)  # type: ignore[misc]
    def padding(self) -> int:
        """Padding."""
        return 3

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorDisabled(self) -> str:
        """Background color when disabled."""
        return "#F8F8F8"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorFocus(self) -> str:
        """Border color when focused."""
        return "#0078D4"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorDisabled(self) -> str:
        """Border color when disabled."""
        return "#CCCCCC"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Text color."""
        return "#10000"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColorDisabled(self) -> str:
        """Text color when disabled."""
        return "#888888"


class MockButtonStyle(QObject):
    """Mock for Button style properties."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Property(int, constant=True)  # type: ignore[misc]
    def height(self) -> int:
        """Button height."""
        return 32

    @Property(int, constant=True)  # type: ignore[misc]
    def minWidth(self) -> int:
        """Button minimum width."""
        return 80

    @Property(int, constant=True)  # type: ignore[misc]
    def padding(self) -> int:
        """Button padding."""
        return 8

    @Property(int, constant=True)  # type: ignore[misc]
    def fontWeight(self) -> int:
        """Button font weight."""
        return 400

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Button background color."""
        return "#E0E0E0"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorHover(self) -> str:
        """Button background color when hovered."""
        return "#D0D0D0"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorPressed(self) -> str:
        """Button background color when pressed."""
        return "#C0C0C0"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorDisabled(self) -> str:
        """Button background color when disabled."""
        return "#F0F0F0"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Button text color."""
        return "#10000"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColorDisabled(self) -> str:
        """Button text color when disabled."""
        return "#888888"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Button border color."""
        return "#AAAAAA"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorHover(self) -> str:
        """Button border color when hovered."""
        return "#999999"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorPressed(self) -> str:
        """Button border color when pressed."""
        return "#888888"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorDisabled(self) -> str:
        """Button border color when disabled."""
        return "#CCCCCC"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Button border width."""
        return 1

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Button border radius."""
        return 4

    @Property(str, constant=True)  # type: ignore[misc]
    def rippleColor(self) -> str:
        """Button ripple effect color."""
        return "#1000030"


class MockPanelStyle(QObject):
    """Mock for Panel style properties."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Panel background color."""
        return "#F8F8F8"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Panel border color."""
        return "#DDDDDD"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Panel border width."""
        return 1

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Panel border radius."""
        return 4


class MockCheckBoxStyle(QObject):
    """Mock for CheckBox style properties."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Property(int, constant=True)  # type: ignore[misc]
    def size(self) -> int:
        """CheckBox size."""
        return 20

    @Property(int, constant=True)  # type: ignore[misc]
    def labelSpacing(self) -> int:
        """Label spacing."""
        return 8

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Background color."""
        return "#FFFFFF"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorChecked(self) -> str:
        """Background color when checked."""
        return "#0078D4"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorDisabled(self) -> str:
        """Background color when disabled."""
        return "#F0F0F0"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColorCheckedDisabled(self) -> str:
        """Background color when checked and disabled."""
        return "#CCCCCC"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Border color."""
        return "#AAAAAA"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorHover(self) -> str:
        """Border color when hovered."""
        return "#999999"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorFocus(self) -> str:
        """Border color when focused."""
        return "#0078D4"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorDisabled(self) -> str:
        """Border color when disabled."""
        return "#CCCCCC"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Border width."""
        return 1

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Border radius."""
        return 3

    @Property(str, constant=True)  # type: ignore[misc]
    def checkmarkColor(self) -> str:
        """Checkmark color."""
        return "#FFFFFF"

    @Property(str, constant=True)  # type: ignore[misc]
    def labelColor(self) -> str:
        """Label color."""
        return "#10000"

    @Property(str, constant=True)  # type: ignore[misc]
    def labelColorDisabled(self) -> str:
        """Label color when disabled."""
        return "#888888"

    @Property(str, constant=True)  # type: ignore[misc]
    def rippleColor(self) -> str:
        """Ripple effect color."""
        return "#1000030"


class MockStyle(QObject):
    """Unified mock style object for all VGT tests."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._font = MockFont(self)
        self._combobox = MockComboBoxStyle(self)
        self._button = MockButtonStyle(self)
        self._panel = MockPanelStyle(self)
        self._checkbox = MockCheckBoxStyle(self)
        self._table = MockTableStyle(self)

    # Common style properties used across different components
    @Property(int, constant=True)  # type: ignore[misc]
    def defaultMargin(self) -> int:
        """Returns the default margin value."""
        return 10

    @Property(int, constant=True)  # type: ignore[misc]
    def defaultPadding(self) -> int:
        """Returns the default padding value."""
        return 8

    @Property(int, constant=True)  # type: ignore[misc]
    def smallButtonHeight(self) -> int:
        """Returns the small button height."""
        return 24 @ Property(int, constant=True)  # type: ignore[misc]

    def bigButtonHeight(self) -> int:
        """Returns the big button height."""
        return 40

    @Property(int, constant=True)  # type: ignore[misc]
    def defaultSpacing(self) -> int:
        """Returns the default spacing."""
        return 6

    @Property(int, constant=True)  # type: ignore[misc]
    def smallMargin(self) -> int:
        """Returns the small margin value."""
        return 4

    @Property(int, constant=True)  # type: ignore[misc]
    def smallPadding(self) -> int:
        """Returns the small padding value."""
        return 4

    @Property(int, constant=True)  # type: ignore[misc]
    def minRowWidth(self) -> int:
        """Returns the minimum row width."""
        return 120

    @Property(str, constant=True)  # type: ignore[misc]
    def primaryColor(self) -> str:
        """Primary color."""
        return "#0078D4"

    @Property(str, constant=True)  # type: ignore[misc]
    def secondaryColor(self) -> str:
        """Secondary color."""
        return "#F3F2F1"

    @Property(str, constant=True)  # type: ignore[misc]
    def textColor(self) -> str:
        """Text color."""
        return "#323130"

    @Property(str, constant=True)  # type: ignore[misc]
    def backgroundColor(self) -> str:
        """Background color."""
        return "#FFFFFF"

    @Property(MockFont, constant=True)  # type: ignore[misc]
    def font(self) -> MockFont:
        """Font object."""
        return self._font @ Property(MockComboBoxStyle, constant=True)  # type: ignore[misc]

    def comboBox(self) -> MockComboBoxStyle:
        """ComboBox style."""
        return self._combobox

    @Property(MockButtonStyle, constant=True)  # type: ignore[misc]
    def button(self) -> MockButtonStyle:
        """Button style."""
        return self._button

    @Property(MockPanelStyle, constant=True)  # type: ignore[misc]
    def panel(self) -> MockPanelStyle:
        """Panel style."""
        return self._panel

    @Property(str, constant=True)  # type: ignore[misc]
    def fontFamily(self) -> str:
        """Font family."""
        return "Arial"

    @Property(int, constant=True)  # type: ignore[misc]
    def fontSizeDefault(self) -> int:
        """Default font size."""
        return 12

    @Property(MockButtonStyle, constant=True)  # type: ignore[misc]
    def primaryButton(self) -> MockButtonStyle:
        """Primary button style (same as button for now)."""
        return self._button

    @Property(int, constant=True)  # type: ignore[misc]
    def inputFieldHeight(self) -> int:
        """Input field height."""
        return 32

    @Property(str, constant=True)  # type: ignore[misc]
    def textColorDisabled(self) -> str:
        """Disabled text color."""
        return "#888888"

    @Property(str, constant=True)  # type: ignore[misc]
    def highlightColor(self) -> str:
        """Highlight color."""
        return "#0078D4"

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundColor(self) -> str:
        """Field background color."""
        return "#FFFFFF"

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundColorDisabled(self) -> str:
        """Field background color when disabled."""
        return "#F0F0F0"

    @Property(str, constant=True)  # type: ignore[misc]
    def fieldBackgroundPressedColor(self) -> str:
        """Field background color when pressed."""
        return "#F8F8F8"

    @Property(int, constant=True)  # type: ignore[misc]
    def borderRadius(self) -> int:
        """Border radius."""
        return 4

    @Property(int, constant=True)  # type: ignore[misc]
    def borderWidth(self) -> int:
        """Border width."""
        return 1

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColor(self) -> str:
        """Border color."""
        return "#AAAAAA"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorError(self) -> str:
        """Border color for error state."""
        return "#FF100"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorDisabled(self) -> str:
        """Border color when disabled."""
        return "#CCCCCC"

    @Property(str, constant=True)  # type: ignore[misc]
    def borderColorFocus(self) -> str:
        """Border color when focused."""
        return "#0078D4"

    @Property(MockCheckBoxStyle, constant=True)  # type: ignore[misc]
    def checkbox(self) -> MockCheckBoxStyle:
        """CheckBox style."""
        return self._checkbox

    @Property(MockTableStyle, constant=True)  # type: ignore[misc]
    def table(self) -> MockTableStyle:
        """Table style."""
        return self._table


class MockMainBridge(QObject):
    """Mock for main bridge functionality."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)
        self._patient_keys = [
            "age",
            "weight",
            "height",
            "bmi",
            "systolic_bp",
            "diastolic_bp",
            "heart_rate",
            "cholesterol",
            "glucose",
            "hemoglobin",
        ]

    @Slot(result=list)  # type: ignore[misc]
    def get_patient_keys(self) -> list[str]:
        """Return mock patient keys."""
        return self._patient_keys.copy()


class MockPatientDataModel(QObject):
    """Mock for patient data model."""

    def __init__(self, parent: QObject | None = None) -> None:
        super().__init__(parent)

    @Property(bool, constant=True)  # type: ignore[misc]
    def is_loaded(self) -> bool:
        """Mock is_loaded property - default to True for most tests."""
        return True

    @Slot(list, result=list)  # type: ignore[misc]
    def get_graph_data(self, keys: list[str]) -> list[dict]:
        """Return mock graph data for the given keys."""
        result = []
        for i, key in enumerate(keys):
            # Create more realistic test data with some edge cases
            if key == "age":
                current_value = 0.65  # 65 years normalized to 0-1 range
            elif key == "weight":
                current_value = 0.75  # 75kg normalized
            elif key == "cholesterol":
                current_value = 1.1  # This will trigger the normalization assertion
            else:
                current_value = 0.5 + (i * 0.1) % 0.6  # Varied values

            result.append(
                {
                    "param": key,
                    "currentValue": current_value,
                    "lowerBound": 0.0,
                    "upperBound": 1.0,
                    "isWithinBounds": 0.0 <= current_value <= 1.0,
                }
            )
        return result


class MockScoreManagerBridge(QObject):
    """Mock score manager bridge for testing."""

    def __init__(self, parent: Optional[QObject] = None) -> None:
        super().__init__(parent)

    @Slot(result=list)  # type: ignore[misc]
    def getAvailableScores(self) -> list:
        """Mock get available scores."""
        return ["CHADS2-VASc", "HAS-BLED", "CHA2DS2-VASc"]

    @Slot(str, result=str)  # type: ignore[misc]
    def getScoreMetadata(self, score_name: str) -> str:
        """Mock get score metadata."""
        import json

        metadata = {
            "name": score_name,
            "description": f"Mock description for {score_name}",
            "output_description": f"Mock output meaning for {score_name}",
            "version": "1.0",
            "author": "Test Author",
            "reference": "Test Reference",
            "parameters": ["age", "sex", "diabetes"],
        }
        return json.dumps(metadata)

    @Slot(str, str, result=str)  # type: ignore[misc]
    def calculateScore(self, score_name: str, parameters_json: str) -> str:
        """Mock calculate score."""
        import json

        try:
            params = json.loads(parameters_json)
            results = {
                "success": True,
                "score_name": score_name,
                "results": {"total_score": 2, "risk_level": "moderate"},
                "parameters": params,
            }
            return json.dumps(results)
        except Exception:
            return json.dumps({"error": "Calculation failed"})

    @Slot(str, result=bool)  # type: ignore[misc]
    def validateScore(self, score_name: str) -> bool:
        """Mock validate score."""
        return True
