"""Translation bridge for the GUI.

This module contains the bridge for translating text in the UI.
"""

import logging
from types import NoneType
from typing import Optional

from PySide6.QtCore import QObject, Signal, Slot

from .. import translate
from .core import Bridge


class TranslationBridge(Bridge, QObject):
    """The bridge for translating text."""

    languageChanged = Signal()

    def __init__(
        self, /, parent: QObject | NoneType = None, *, objectName: Optional[str] = None
    ) -> NoneType:
        super().__init__(parent, objectName=objectName)

    @Slot(str, result=str)  # type: ignore
    def tr(self, key: str) -> str:  # type: ignore
        """Translate the text based on the key."""
        return translate.translate_text(key)

    @Slot(str, result=str)  # type: ignore
    def key(self, key: str) -> str:
        """Return the key."""
        return translate.translate_text(f"k_{key}")

    @Slot(str, result=str)  # type: ignore
    def phrase(self, key: str) -> str:
        """Return the phrase."""
        return translate.translate_phrase(f"{key}")

    @Slot(str, result=str)  # type: ignore
    def tooltip(self, key: str) -> str:
        """Return the tooltip."""
        return translate.translate_tooltip(f"{key}")

    @Slot(str)  # type: ignore
    def setLanguage(self, language: str) -> None:
        """Set the language of the program."""
        with translate.TranslationTable.instance() as tt:
            if language not in translate.get_available_languages():
                raise ValueError(f"Language `{language}` not available.")
            tt.language = translate.Language(language)
        self.languageChanged.emit()
        logging.debug("Language set to %s", tt.language)

    @Slot(result=str)  # type: ignore
    def getLanguage(self) -> str:
        """Return the language of the program."""
        with translate.TranslationTable.instance() as tt:
            return tt.language.value

    @Slot(result=list)  # type: ignore
    def getLanguages(self) -> list:
        """Return the available languages."""
        return translate.get_available_languages()  # type: ignore

    @Slot(result=str)  # type: ignore
    def getLocale(self) -> str:
        """Convert the language string to have the correct format for qml."""
        with translate.TranslationTable.instance() as tt:
            return str(tt.language.value).replace("_", "-")

    @Slot(result="QStringList")  # type: ignore
    def getMonths(self) -> list:
        """Return the months in the current language."""
        with translate.TranslationTable.instance() as tt:
            return [tt.search_key(f"k_month_{i}") for i in range(1, 13)]

    @Slot(result="QStringList")  # type: ignore
    def getWeekdays(self) -> list:
        """Return the weekdays in the current language."""
        with translate.TranslationTable.instance() as tt:
            return [tt.search_key(f"k_weekday_{i}") for i in range(1, 8)]

    @Slot(result="QStringList")  # type: ignore
    def getWeekdaysShort(self) -> list:
        """Return the short weekdays in the current language."""
        with translate.TranslationTable.instance() as tt:
            return [tt.search_key(f"k_weekday_{i}_short") for i in range(1, 8)]
