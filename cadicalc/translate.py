"""Functions for translating text and keys."""

import logging
from enum import Enum
from functools import lru_cache
from typing import Any

import ujson

from . import resource as res

CACHE_SIZE = 16


class Language(Enum):
    """Supported languages for the application (locale)."""

    English = "en-gb"
    German = "de-de"

    def __str__(self) -> str:
        return self.value


class TranslationTable:
    """Singleton class for managing the translation table."""

    _instance = None

    def __init__(self):
        if TranslationTable._instance is not None:
            raise RuntimeError("TranslationTable is a singleton.")
        # instantiate a new instance of the TranslationTable
        TranslationTable._instance = self

        # Initialize default values first
        self.language: Language = Language.English
        self._table: dict = {}

        try:
            with res.ResourceManager.instance() as rm:
                config = rm["config"]
                if config is not None:
                    if isinstance(config.language, Language):  # type: ignore
                        self.language = config.language  # type: ignore
                    else:
                        self.language = Language(config.language)  # type: ignore
        except Exception as e:
            logging.warning("Could not load config for translation, using default language: %s", e)

        try:
            self._table = get_translation_table()  # type: ignore
            if not isinstance(self._table, dict):
                self._table = {}
        except Exception as e:
            logging.warning("Could not load translation table, using empty table: %s", e)
            self._table = {}

    @staticmethod
    def instance() -> "TranslationTable":
        """Return the singleton instance of the TranslationTable."""
        if TranslationTable._instance is None:
            TranslationTable._instance = TranslationTable()
        return TranslationTable._instance

    def __getitem__(self, item: tuple[str | None, Language | None] | str) -> str:
        if isinstance(item, str):
            key, language = item, self.language  # default to current language
        else:
            key, language = item
            language = language or self.language  # default to current language
            if key is None:
                raise ValueError("Key must not be None.")
        return self.search_key(key, language)

    def search_key(
        self, key: str, language: Language | None = None, category: str | None = None
    ) -> str:
        if self._table is None or not self._table:
            logging.warning("Translation table not loaded, returning key: %s", key)
            return key
        if language is None:
            language = self.language

        if category is None:
            translated_text = self._table.get(language.value, {}).get(key)
        else:
            category_data = self._table.get(category, {})
            if isinstance(category_data, dict):
                translated_text = category_data.get(language.value, {}).get(key)
            else:
                translated_text = None

        if translated_text is None:
            logging.warning("Translation not found for key `%s` in language `%s`", key, language)
            return key
        return translated_text

    @lru_cache(maxsize=512)
    def _cached_search_key(self, key: str, language_value: str, category: str | None = None) -> str:
        """Cached version of translation lookup."""
        if category is None:
            translated_text = self._table.get(language_value, {}).get(key)
        else:
            category_data = self._table.get(category, {})
            if isinstance(category_data, dict):
                translated_text = category_data.get(language_value, {}).get(key)
            else:
                translated_text = None

        return translated_text if translated_text is not None else key

    def search_error(self, error: str, language: Language | None = None) -> dict:
        if language is None:
            language = self.language
        if self._table is None or not self._table:
            logging.warning("Translation table not loaded, returning empty dict")
            return {}
        return self._table.get("errors", {}).get(error, {}).get(language.value, {})

    def search_phrase(self, phrase: str, language: Language | None = None) -> str:
        if language is None:
            language = self.language
        if self._table is None or not self._table:
            logging.warning("Translation table not loaded, returning phrase: %s", phrase)
            return phrase
        translated_phrase = self._table.get("phrases", {}).get(language.value, {}).get(phrase)
        if translated_phrase is None:
            logging.warning(
                "Translation not found for phrase `%s` in language `%s`", phrase, language
            )
            return phrase
        return translated_phrase

    def search_tooltip(self, tooltip: str, language: Language | None = None) -> str:
        if language is None:
            language = self.language
        if self._table is None or not self._table:
            logging.warning("Translation table not loaded, returning tooltip: %s", tooltip)
            return tooltip
        return self._table.get("tooltips", {}).get(language.value, {}).get(tooltip, tooltip)

    def __len__(self) -> int:
        if self._table is None or not self._table:
            return 0
        return len(self._table)

    def __delitem__(self, key: str) -> None:
        raise RuntimeError("Translation table is read-only.")

    def __setitem__(self, key: str, value: str) -> None:
        raise RuntimeError("Translation table is read-only.")

    def __iter__(self):
        if self._table is None or not self._table:
            return iter({})
        return iter(self._table)

    def __enter__(self):
        # self._table = get_translation_table()  # type: ignore
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """No exit actions needed."""
        pass


def load_keys() -> dict:
    """Load the static keys from class definitions."""
    from .patient import parameters as p

    param_keys = {k: {} for k in p.Parameters.__dataclass_fields__}  # pylint: disable=no-member # false positive

    keys = param_keys
    return keys


def load_translation_file() -> dict:
    """Load the translation file from the default path."""
    import os

    current_dir = os.getcwd()
    logging.info("Current working directory: %s", current_dir)

    # Try different potential paths
    translation_file_path = "resources/data/translation/translation.json"

    try:
        logging.info("Trying to load translation file from: %s", translation_file_path)
        with open(translation_file_path, "r", encoding="utf-8") as tfile:
            translation_table: dict = ujson.loads(tfile.read())
            logging.info("Successfully loaded translation file from: %s", translation_file_path)
            return translation_table
    except FileNotFoundError:
        logging.warning("Translation file not found at: %s", translation_file_path)
    except Exception as e:
        logging.error("Error loading translation file from %s: %s", translation_file_path, e)

    return {}


def get_translation_table() -> dict[str, Any]:
    """Get the translation table, loading it if necessary."""
    # check wether the translation table has already been loaded
    with res.ResourceManager.instance() as rm:
        translation_table = rm["translation"]
        if translation_table is None:
            # try to load it if not yet done so
            translation_table = load_translation_file()
            if translation_table is None:
                raise RuntimeError("Could not load translation file.")
            translation_table["keys"] = load_keys()
            rm["translation"] = res.Resource(translation_table)
    assert isinstance(translation_table, dict), "Translation table must be a dictionary."
    return translation_table


def translate_text(text: str, language: Language | None = None, category: str | None = None) -> str:
    with TranslationTable.instance() as tt:
        text = tt[text, language]

    return text


def translate_by_key(key: str, language: Language | None = None) -> str:
    with TranslationTable.instance() as tt:
        text = tt[key, language]
    return text


def translate_phrase(phrase: str, language: Language | None = None) -> str:
    with TranslationTable.instance() as tt:
        return tt.search_phrase(phrase, language)


def translate_tooltip(key: str, language: Language | None = None) -> str:
    with TranslationTable.instance() as tt:
        return tt.search_key(key, language, category="tooltips")


def get_available_languages() -> list[str]:
    """Get the available languages."""
    return [lang.value for lang in Language.__members__.values()]
