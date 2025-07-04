from _typeshed import Incomplete
from PySide6.QtCore import QObject

from .. import translate as translate
from .core import Bridge as Bridge

class TranslationBridge(Bridge, QObject):
    """The bridge for translating text."""

    languageChanged: Incomplete
    def __init__(
        self, /, parent: QObject | None = None, *, objectName: str | None = None
    ) -> None: ...
    def tr(self, key: str) -> str:
        """Translate the text based on the key."""
    def key(self, key: str) -> str:
        """Return the key."""
    def phrase(self, key: str) -> str:
        """Return the phrase."""
    def tooltip(self, key: str) -> str:
        """Return the tooltip."""
    def setLanguage(self, language: str) -> None:
        """Set the language of the program."""
    def getLanguage(self) -> str:
        """Return the language of the program."""
    def getLanguages(self) -> list:
        """Return the available languages."""
    def getLocale(self) -> str:
        """Convert the language string to have the correct format for qml."""
    def getMonths(self) -> list:
        """Return the months in the current language."""
    def getWeekdays(self) -> list:
        """Return the weekdays in the current language."""
    def getWeekdaysShort(self) -> list:
        """Return the short weekdays in the current language."""
