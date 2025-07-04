from enum import Enum
from typing import Any

from _typeshed import Incomplete

CACHE_SIZE: int

class Language(Enum):
    """Supported languages for the application (locale)."""

    English: str
    German: str

class TranslationTable:
    """Singleton class for managing the translation table."""

    language: Incomplete
    def __init__(self) -> None: ...
    @staticmethod
    def instance() -> TranslationTable:
        """Return the singleton instance of the TranslationTable."""
    def __getitem__(self, item: tuple[str | None, Language | None] | str) -> str: ...
    def search_key(
        self, key: str, language: Language | None = None, category: str | None = None
    ) -> str: ...
    def search_error(self, error: str, language: Language | None = None) -> dict: ...
    def search_phrase(self, phrase: str, language: Language | None = None) -> str: ...
    def search_tooltip(self, tooltip: str, language: Language | None = None) -> str: ...
    def __len__(self) -> int: ...
    def __delitem__(self, key: str) -> None: ...
    def __setitem__(self, key: str, value: str) -> None: ...
    def __iter__(self): ...
    def __enter__(self): ...
    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: types.TracebackType | None,
    ) -> None:
        """No exit actions needed."""

def load_keys() -> dict:
    """Load the static keys from class definitions."""

def load_translation_file() -> dict:
    """Load the translation file from the default path."""

def get_translation_table() -> dict[str, Any]:
    """Get the translation table, loading it if necessary."""

def translate_text(
    text: str, language: Language | None = None, category: str | None = None
) -> str: ...
def translate_by_key(key: str, language: Language | None = None) -> str: ...
def translate_phrase(phrase: str, language: Language | None = None) -> str: ...
def translate_tooltip(key: str, language: Language | None = None) -> str: ...
def get_available_languages() -> list[str]:
    """Get the available languages."""
