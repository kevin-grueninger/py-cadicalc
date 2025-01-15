"""Functions for translating text and keys."""

import logging
from dataclasses import dataclass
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


@dataclass
class TranslationTable:
    _table: dict | None = None

    def __getitem__(self, item: tuple[str | None, Language] | str) -> str:
        if isinstance(item, str):
            key, language = item, Language.English
        else:
            key, language = item
            if key is None:
                raise ValueError("Key must not be None.")
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        translated_text = self._table[language.value].get(key)
        if translated_text is None:
            logging.error("Translation not found for key `%s` in language `%s`", key, language)
            return key
        return translated_text

    def search_key(self, key: str, language: Language = Language.English) -> dict:
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return self._table["keys"][key][language]

    def search_error(self, error: str, language: Language = Language.English) -> dict:
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return self._table["errors"][error][language]

    def search_phrase(self, phrase: str, language: Language = Language.English) -> str:
        if self._table is None:
            raise RuntimeError("Translation table not loaded.")
        return self._table["phrases"][language.value].get(phrase, phrase)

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
        self._table = get_translation_table()  # type: ignore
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
            rm.add_resource("translation", res.Resource(data))
    return data


@cache(maxsize=1)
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


@cache(maxsize=CACHE_SIZE)
def translate_text(text: str, language: Language = Language.English) -> str:
    with TranslationTable() as tt:
        text = tt[text, language]

    return text


@cache(maxsize=CACHE_SIZE)
def translate_by_key(key: str, language: Language = Language.English) -> str:
    with TranslationTable() as tt:
        text = tt[key, language]
    return text


@cache(maxsize=CACHE_SIZE)
def translate_phrase(phrase: str, language: Language = Language.English) -> str:
    with TranslationTable() as tt:
        text = tt.search_phrase(phrase, language)
    return text
