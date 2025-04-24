"""Functions for translating text and keys."""

import logging
from enum import Enum
from functools import lru_cache as cache

import ujson

from . import resource as res

CACHE_SIZE = 16


class Language(Enum):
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
        with res.ResourceManager.instance() as rm:
            config = rm["config"]
            assert config is not None
            if isinstance(config.language, Language):  # type: ignore
                self.language = config.language  # type: ignore

            else:
                self.language = Language(
                    config.language  # type: ignore
                )
        self._table: dict = get_translation_table()  # type: ignore
        assert isinstance(self._table, dict)
        self.language: Language = Language.English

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
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        if language is None:
            language = self.language

        if category is None:
            translated_text = self._table[language.value].get(key)
        else:
            translated_text = self._table.get(category, {}).get(language.value).get(key, {})

        if translated_text is None:
            logging.error("Translation not found for key `%s` in language `%s`", key, language)
            return key
        return translated_text

    def search_error(self, error: str, language: Language | None = None) -> dict:
        if language is None:
            language = self.language
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return self._table["errors"][error][language]

    def search_phrase(self, phrase: str, language: Language | None = None) -> str:
        if language is None:
            language = self.language
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        tranlsated_phrase = self._table["phrases"][language.value].get(phrase)
        if tranlsated_phrase is None:
            logging.error(
                "Translation not found for phrase `%s` in language `%s`", phrase, language
            )
            return phrase
        return tranlsated_phrase

    def search_tooltip(self, tooltip: str, language: Language | None = None) -> str:
        if language is None:
            language = self.language
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return self._table["tooltips"][language.value].get(tooltip, tooltip)

    def __len__(self) -> int:
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return len(self._table)

    def __delitem__(self, key: str) -> None:
        raise RuntimeError("Translation table is read-only.")

    def __setitem__(self, key: str, value: str) -> None:
        raise RuntimeError("Translation table is read-only.")

    def __iter__(self):
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return iter(self._table)

    def __enter__(self):
        # self._table = get_translation_table()  # type: ignore
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """No exit actions needed."""
        pass


def load_keys() -> dict:
    """Load the static keys from class definitions."""
    from . import parameters as p

    param_keys = {k: {} for k in p.Parameters.__dataclass_fields__}

    keys = param_keys
    return keys


def load_translation_file() -> dict:
    with open("resources/data/translation/translation.json", "r", encoding="utf-8") as tfile:
        with res.ResourceManager.instance() as rm:
            data: dict = ujson.loads(tfile.read())
    return data


def get_translation_table():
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
