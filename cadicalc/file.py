"""Module for importing data from files and parsing."""

import csv
import logging
import os
import re
import threading
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from os import PathLike
from pathlib import Path
from types import NoneType
from typing import (
    Any,
    Callable,
    Literal,
    MutableMapping,
    NewType,
    Optional,
    ValuesView,
    cast,
)

import tomlkit
import tomlkit.items
import ujson as json

from . import config, patient, resource, util
from .parsers import Boolean, Number, rules
from .score.core import score_from_text
from .score.importer import ScoreImporter
from .translate import translate_by_key
from .validators import register_validator


def to_toml_item(value: util.TomlConvertibleType) -> util.TomlType:
    """Convert a value to a toml item."""
    return tomlkit.item(value)


class FileFormat(Enum):
    """Supported file formats."""

    TOML = "toml"
    XLSX = "xlsx"
    CSV = "csv"

    @staticmethod
    def from_str(fmt: str) -> "FileFormat | ValueError":
        """Return the file format from a string."""
        # Check if the format matches any of the enum values
        for file_format in FileFormat:
            if file_format.value == fmt.lower():
                return file_format
        return ValueError(f"Invalid file format `{fmt}`.")


def file_formats() -> ValuesView[FileFormat]:
    """Return a list of supported file formats."""
    return FileFormat.__members__.values()


# TODO implement Table data format
class XslxData:
    """Class for handling data from an XSLX file."""

    @staticmethod
    def import_xslx(filename: PathLike[str]) -> "XslxData | None":
        """Import data from an XSLX file."""


CSV_TRUE_VALUES = {"yes", "true", "1", "y", "ja", "si", "oui", "on"}
CSV_FALSE_VALUES = {"no", "false", "0", "n", "nein", "off"}
CSV_UNKNOWN_VALUES = {
    "",
    "unknown",
    "unbekannt",
    "na",
    "n/a",
    "none",
    "null",
    "-",
}
DATE_INPUT_FORMATS = ("%Y-%m-%d", "%d.%m.%Y", "%d/%m/%Y", "%d-%m-%Y", "%Y/%m/%d")
_ANTIPLATELET_KEYS = (
    "aspirin_plus_dual_antiplatelet",
    "aspirin_plus_low_dose_doac",
    "aspirin",
    "marcumar_falithrom",
)
_DIURETIC_KEYS = ("torasemide", "furosemide", "thiazide_diuretics")
_DRUG_FIELD_NAMES = (
    "ace_inhibitor",
    "angiotensin_receptor_blocker",
    "mineralocorticoid_receptor_antagonist",
    "sacubitril_valsartan",
    "sglt_inhibitor",
    "beta_blocker",
    "calcium_channel_blocker",
    "pcsk9_inhibitor",
)
_STATIN_KEYS = (
    "fluvastatin",
    "pravastatin",
    "simvastatin",
    "atorvastatin",
    "lovastatin",
    "rosuvastatin",
)
_LAB_INT_FIELDS = (
    "sodium",
    "creatinine",
    "egfr",
    "cystatin_c",
    "gdf_15",
    "total_bilirubin",
    "alt",
    "ast",
    "troponin_t_hs_ctnt",
    "nt_probnp",
    "st2",
    "hs_crp",
    "hemoglobin",
)


def _normalize_csv_header(header: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", header.strip().lower()).strip("_")


def _clean_value(value: str) -> str:
    return value.strip()


def _is_unknown(value: str) -> bool:
    return _clean_value(value).lower() in CSV_UNKNOWN_VALUES


def _parse_required_str(value: str) -> str:
    cleaned = _clean_value(value)
    if not cleaned:
        raise ValueError("value must not be empty")
    return cleaned


def _parse_optional_str(value: str) -> str | None:
    if not value:
        return None
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return None
    return cleaned


def _parse_bool_token(value: str) -> Optional[bool]:
    cleaned = _clean_value(value)
    if not cleaned:
        return None
    lowered = cleaned.lower()
    if lowered in CSV_UNKNOWN_VALUES:
        return None
    if lowered in CSV_TRUE_VALUES:
        return True
    if lowered in CSV_FALSE_VALUES:
        return False
    raise ValueError(f"invalid boolean value '{value}'")


def _parse_optional_bool(value: str) -> Optional[bool]:
    return _parse_bool_token(value)


def _parse_bool_default_false(value: str) -> bool:
    result = _parse_bool_token(value)
    return bool(result)


def _parse_int_like(value: str) -> int:
    cleaned = _clean_value(value)
    if not cleaned:
        raise ValueError("integer value required")
    cleaned = cleaned.replace(",", ".")
    try:
        if "." in cleaned:
            return int(round(float(cleaned)))
        return int(cleaned)
    except ValueError as exc:
        raise ValueError(f"invalid integer value '{value}'") from exc


def _parse_optional_int(value: str) -> Optional[int]:
    cleaned = _clean_value(value)
    if not cleaned:
        return None
    if _is_unknown(cleaned):
        return None
    return _parse_int_like(cleaned)


def _parse_date(value: str) -> str:
    cleaned = _clean_value(value)
    if not cleaned:
        raise ValueError("date value required")
    for fmt in DATE_INPUT_FORMATS:
        try:
            return datetime.strptime(cleaned, fmt).date().isoformat()
        except ValueError:
            continue
    raise ValueError(
        "date must match one of the supported formats (YYYY-MM-DD, DD.MM.YYYY, DD/MM/YYYY, DD-MM-YYYY, YYYY/MM/DD)"
    )


def _parse_optional_date(value: str) -> Optional[str]:
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return None
    return _parse_date(cleaned)


def _parse_sex(value: str) -> str:
    cleaned = _clean_value(value).lower()
    if not cleaned:
        raise ValueError("biological sex is required")
    mapping = {
        "male": "Male",
        "m": "Male",
        "mann": "Male",
        "female": "Female",
        "f": "Female",
        "frau": "Female",
        "woman": "Female",
        "diverse": "Other",
        "other": "Other",
        "non_binary": "Other",
    }
    if cleaned in mapping:
        return mapping[cleaned]
    raise ValueError(f"unsupported biological sex '{value}'")


def _parse_smoking_status(value: str) -> str:
    cleaned = _clean_value(value).lower()
    if not cleaned:
        raise ValueError("smoking status is required")
    mapping = {
        "never": "Never",
        "non-smoker": "Never",
        "nonsmoker": "Never",
        "no": "Never",
        "former": "Former",
        "ex-smoker": "Former",
        "ex-smoker (>6m)": "Former",
        "ex_smoker": "Former",
        "stopped": "Former",
        "current": "Current",
        "smoker": "Current",
        "yes": "Current",
    }
    if cleaned in mapping:
        return mapping[cleaned]
    raise ValueError(f"unsupported smoking status '{value}'")


def _parse_region(value: str) -> str:
    cleaned = _clean_value(value)
    if not cleaned:
        raise ValueError("region is required")
    normalized = _normalize_csv_header(cleaned)
    mapping = {
        "germany_westeuropa": "Western Europe",
        "germany_western_europe": "Western Europe",
        "germany": "Western Europe",
        "western_europe": "Western Europe",
        "westeuropa": "Western Europe",
        "europe": "Europe",
        "north_america": "North America",
        "nordamerika": "North America",
        "south_america": "South America",
        "latin_america": "Latin America",
        "asia": "Asia",
        "africa": "Africa",
        "oceania": "Oceania",
        "other": "Other",
    }
    if normalized in mapping:
        return mapping[normalized]
    if "(" in cleaned and ")" in cleaned:
        inner = cleaned.split("(")[-1].split(")")[0].strip()
        if inner:
            return _parse_region(inner)
    lowered = cleaned.lower()
    if lowered in {"unknown", "unbekannt"}:
        return "Other"
    return cleaned


def _parse_months_since_event(value: str) -> int:
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return 0
    normalized = cleaned.lower()
    match = re.search(r"[-+]?\d*[.,]?\d+", normalized)
    if not match:
        raise ValueError(f"invalid duration '{value}'")
    amount = float(match.group(0).replace(",", "."))
    if any(marker in normalized for marker in ("year", "yr", "jahr", "y")):
        return int(round(amount * 12))
    return int(round(amount))


def _parse_optional_nyha(value: str) -> Optional[int]:
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return None
    normalized = cleaned.lower().replace(" ", "")
    mapping = {
        "nyhai": 1,
        "i": 1,
        "1": 1,
        "nyhaii": 2,
        "ii": 2,
        "2": 2,
        "nyhaiii": 3,
        "iii": 3,
        "3": 3,
        "nyhaiv": 4,
        "iv": 4,
        "4": 4,
    }
    if normalized in mapping:
        return mapping[normalized]
    raise ValueError(f"invalid NYHA stage '{value}'")


def _parse_optional_drug_name(value: str) -> Optional[dict[str, Any]]:
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return None
    return {"name": cleaned}


def _parse_optional_daily_dose(value: str) -> Optional[dict[str, Any]]:
    cleaned = _clean_value(value)
    if not cleaned or _is_unknown(cleaned):
        return None
    match = re.search(r"[-+]?\d*[.,]?\d+", cleaned)
    if not match:
        return {"name": cleaned}
    amount = float(match.group(0).replace(",", "."))
    return {
        "dosage": {
            "amount": int(round(amount)),
            "unit": "mg",
            "time": "day",
        },
        "name": None,
    }


@dataclass(frozen=True)
class CsvFieldDefinition:
    """Describe a CSV column mapping to a patient parameter."""

    aliases: tuple[str, ...]
    path: str | None
    converter: Callable[[str], object | None]
    required: bool = False
    target: Literal["parameters", "patient", "meta"] = "parameters"
    description: str | None = None

    @property
    def normalized_aliases(self) -> tuple[str, ...]:
        return tuple(_normalize_csv_header(alias) for alias in self.aliases)

    @property
    def primary_alias(self) -> str:
        return self.aliases[0]


CSV_FIELD_DEFINITIONS: tuple[CsvFieldDefinition, ...] = (
    CsvFieldDefinition(("name", "patient_name"), "name", _parse_required_str, True, "patient"),
    CsvFieldDefinition(("date_of_birth", "dob", "birth_date"), "dob", _parse_date, True),
    CsvFieldDefinition(("sex", "biological_sex", "gender"), "sex", _parse_sex, True),
    CsvFieldDefinition(
        ("region", "region_of_residence", "residence_region", "geographic_region"),
        "region",
        _parse_region,
        True,
    ),
    CsvFieldDefinition(("height_cm", "height"), "height", _parse_int_like, True),
    CsvFieldDefinition(("weight_kg", "weight"), "weight", _parse_int_like, True),
    CsvFieldDefinition(("bmi", "body_mass_index"), "bmi", _parse_int_like, True),
    CsvFieldDefinition(("ethnicity", "ethnic_group"), "ethnicity", _parse_optional_str),
    CsvFieldDefinition(
        ("smoking_status", "smoking"), "smoking_status", _parse_smoking_status, True
    ),
    CsvFieldDefinition(
        ("arterial_hypertension", "treated_hypertension"),
        "arterial_hypertension",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("systolic_blood_pressure", "blood_pressure_systolic"),
        "blood_pressure.systolic",
        _parse_int_like,
        True,
    ),
    CsvFieldDefinition(
        ("diastolic_blood_pressure", "blood_pressure_diastolic"),
        "blood_pressure.diastolic",
        _parse_int_like,
        True,
    ),
    CsvFieldDefinition(
        ("diabetes_mellitus", "diabetes"), "diabetes_mellitus", _parse_optional_bool
    ),
    CsvFieldDefinition(
        ("alcohol_consumption", "alcohol_use"), "alcohol_consumption", _parse_optional_bool
    ),
    CsvFieldDefinition(
        (
            "months_since_first_event",
            "time_since_first_event",
            "time_since_first_cardiovascular_event",
            "hf_duration",
        ),
        "time_since_first_event",
        _parse_months_since_event,
    ),
    CsvFieldDefinition(
        ("coronary_heart_disease", "coronary_disease", "khk"),
        "coronary_heart_disease",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("myocardial_infarction", "myokardial_infarction", "mi", "heart_attack"),
        "myokardial_infarction",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("heart_failure", "heart_insufficiency", "hf_presence"),
        "heart_insufficiency_present",
        _parse_optional_bool,
        target="meta",
    ),
    CsvFieldDefinition(
        (
            "heart_failure_first_diagnosis",
            "heart_insufficiency_first_diagnosis",
            "hf_first_diagnosis_date",
        ),
        "heart_insufficiency.first_diagnosis",
        _parse_optional_date,
    ),
    CsvFieldDefinition(
        (
            "heart_failure_hospital_admission_last_12_months",
            "heart_insufficiency_hospitalization",
            "hf_recent_hospitalization",
        ),
        "heart_insufficiency.treatment_in_hospital",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("heart_failure_nyha_stage", "nyha_stage", "hf_nyha_stage"),
        "heart_insufficiency.nyha_stage",
        _parse_optional_nyha,
    ),
    CsvFieldDefinition(
        ("lvef_percent", "lvef", "left_ventricular_ejection_fraction"),
        "lvef",
        _parse_int_like,
        True,
    ),
    CsvFieldDefinition(
        ("atrial_fibrillation", "afib"), "atrial_fibrillation", _parse_optional_bool
    ),
    CsvFieldDefinition(("peripheral_arterial_disease", "pavk"), "pavk", _parse_optional_bool),
    CsvFieldDefinition(
        ("peripheral_embolic_occlusion", "embolic_occlusion_peripheral"),
        "embolic_vascular_occlusion.peripheral",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("cerebrovascular_embolic_occlusion", "embolic_occlusion_cerebrovascular"),
        "embolic_vascular_occlusion.cerebro_vascular",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(("stroke", "ischemic_stroke"), "stroke", _parse_optional_bool),
    CsvFieldDefinition(("tia", "transient_ischemic_attack"), "tia", _parse_optional_bool),
    CsvFieldDefinition(
        ("cerebral_hemorrhage", "intracranial_hemorrhage"),
        "cerebral_hemorrhage",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(("aortic_plaques", "aortic_plaque"), "aortic_plaques", _parse_optional_bool),
    CsvFieldDefinition(
        ("abdominal_aortic_aneurysm", "aaa"), "abdominal_aortic_aneurysm", _parse_optional_bool
    ),
    CsvFieldDefinition(
        ("pulmonary_embolism", "lung_embolism"), "pulmonary_embolism", _parse_optional_bool
    ),
    CsvFieldDefinition(
        ("previous_bleeding", "bleeding_history"), "previous_bleeding", _parse_optional_bool
    ),
    CsvFieldDefinition(
        ("chronic_kidney_insufficiency", "chronic_kidney_disease"),
        "chronic_kidney_insufficiency",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("chronic_lung_disease", "copd"), "chronic_lung_disease", _parse_optional_bool
    ),
    CsvFieldDefinition(
        ("chronic_liver_disease", "chronic_liver_insufficiency"),
        "chronic_liver_disease",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("cardiac_device_implantation", "device_implantation"),
        "cardiac_device_implantation",
        _parse_optional_bool,
    ),
    CsvFieldDefinition(
        ("aspirin_plus_dual_antiplatelet", "dual_antiplatelet"),
        "antiplatelet_therapy.aspirin_plus_dual_antiplatelet",
        _parse_optional_str,
    ),
    CsvFieldDefinition(
        ("aspirin_plus_low_dose_doac", "aspirin_low_dose_doac"),
        "antiplatelet_therapy.aspirin_plus_low_dose_doac",
        _parse_optional_str,
    ),
    CsvFieldDefinition(
        ("aspirin", "aspirin_or_equivalent"), "antiplatelet_therapy.aspirin", _parse_optional_str
    ),
    CsvFieldDefinition(
        ("marcumar_falithrom", "vitamin_k_antagonist"),
        "antiplatelet_therapy.marcumar_falithrom",
        _parse_optional_str,
    ),
    CsvFieldDefinition(("ace_inhibitor", "acei"), "ace_inhibitor", _parse_optional_drug_name),
    CsvFieldDefinition(
        ("angiotensin_receptor_blocker", "arb"),
        "angiotensin_receptor_blocker",
        _parse_optional_drug_name,
    ),
    CsvFieldDefinition(
        ("mineralocorticoid_receptor_antagonist", "mra"),
        "mineralocorticoid_receptor_antagonist",
        _parse_optional_drug_name,
    ),
    CsvFieldDefinition(
        ("sacubitril_valsartan", "arni"), "sacubitril_valsartan", _parse_optional_drug_name
    ),
    CsvFieldDefinition(
        ("sglt2_inhibitor", "sglt_inhibitor"), "sglt_inhibitor", _parse_optional_drug_name
    ),
    CsvFieldDefinition(("beta_blocker", "betablocker"), "beta_blocker", _parse_optional_drug_name),
    CsvFieldDefinition(
        ("loop_diuretics", "diuretics_loop"), "diuretics.loop_diuretics", _parse_bool_default_false
    ),
    CsvFieldDefinition(
        ("torasemide_mg_per_day", "torasemide"), "diuretics.torasemide", _parse_optional_daily_dose
    ),
    CsvFieldDefinition(
        ("furosemide_mg_per_day", "furosemide"), "diuretics.furosemide", _parse_optional_daily_dose
    ),
    CsvFieldDefinition(
        ("thiazide_diuretics", "thiazide"),
        "diuretics.thiazide_diuretics",
        _parse_optional_drug_name,
    ),
    CsvFieldDefinition(
        ("calcium_channel_blocker", "calcium_canal_blocker"),
        "calcium_channel_blocker",
        _parse_optional_drug_name,
    ),
    CsvFieldDefinition(("fluvastatin",), "statins.fluvastatin", _parse_bool_default_false),
    CsvFieldDefinition(("pravastatin",), "statins.pravastatin", _parse_bool_default_false),
    CsvFieldDefinition(("simvastatin",), "statins.simvastatin", _parse_bool_default_false),
    CsvFieldDefinition(("atorvastatin",), "statins.atorvastatin", _parse_bool_default_false),
    CsvFieldDefinition(("lovastatin",), "statins.lovastatin", _parse_bool_default_false),
    CsvFieldDefinition(("rosuvastatin",), "statins.rosuvastatin", _parse_bool_default_false),
    CsvFieldDefinition(("ezetimibe_mg_per_day", "ezetimibe"), "ezetimibe", _parse_optional_int),
    CsvFieldDefinition(("pcsk9_inhibitor", "pcsk9"), "pcsk9_inhibitor", _parse_optional_drug_name),
    CsvFieldDefinition(("sodium_mmol_per_l", "sodium"), "sodium", _parse_int_like, True),
    CsvFieldDefinition(
        ("creatinine_umol_per_l", "creatinine"), "creatinine", _parse_int_like, True
    ),
    CsvFieldDefinition(("egfr_ml_per_min_per_1_73m2", "egfr"), "egfr", _parse_int_like, True),
    CsvFieldDefinition(("cystatin_c_mg_per_l", "cystatin_c"), "cystatin_c", _parse_optional_int),
    CsvFieldDefinition(("gdf_15_ng_per_l", "gdf_15"), "gdf_15", _parse_optional_int),
    CsvFieldDefinition(
        ("total_bilirubin_mg_per_dl", "total_bilirubin"), "total_bilirubin", _parse_optional_int
    ),
    CsvFieldDefinition(("alt_u_per_l", "alt"), "alt", _parse_optional_int),
    CsvFieldDefinition(("ast_u_per_l", "ast"), "ast", _parse_optional_int),
    CsvFieldDefinition(
        ("troponin_t_ng_per_l", "hs_ctnt", "troponin_t_hs_ctnt"),
        "troponin_t_hs_ctnt",
        _parse_optional_int,
    ),
    CsvFieldDefinition(("nt_probnp_ng_per_l", "nt_probnp"), "nt_probnp", _parse_optional_int),
    CsvFieldDefinition(("st2_ng_per_ml", "st2"), "st2", _parse_optional_int),
    CsvFieldDefinition(("hs_crp_mg_per_dl", "hs_crp"), "hs_crp", _parse_optional_int),
    CsvFieldDefinition(
        ("total_cholesterol_mg_per_ml", "total_cholesterol"),
        "cholesterol.total",
        _parse_optional_int,
    ),
    CsvFieldDefinition(
        ("hdl_cholesterol_mg_per_ml", "hdl_cholesterol"), "cholesterol.hdl", _parse_optional_int
    ),
    CsvFieldDefinition(
        ("ldl_cholesterol_mg_per_ml", "ldl_cholesterol"), "cholesterol.ldl", _parse_optional_int
    ),
    CsvFieldDefinition(("hemoglobin_g_per_dl", "hemoglobin"), "hemoglobin", _parse_int_like, True),
)

CSV_FIELD_LOOKUP: dict[str, CsvFieldDefinition] = {
    alias: definition
    for definition in CSV_FIELD_DEFINITIONS
    for alias in definition.normalized_aliases
}


def _assign_nested(container: dict[str, object], path: str, value: object) -> None:
    parts = path.split(".")
    current: MutableMapping[str, object] = container
    for part in parts[:-1]:
        child = current.get(part)
        if not isinstance(child, dict):
            child = {}
            current[part] = child
        current = cast(MutableMapping[str, object], child)
    current[parts[-1]] = value


def _get_nested_value(container: dict[str, object], path: str) -> object | None:
    current: object = container
    for part in path.split("."):
        if not isinstance(current, dict) or part not in current:
            return None
        current = current[part]
    return current


def _value_is_missing(value: object) -> bool:
    if value is None:
        return True
    if isinstance(value, str) and not value.strip():
        return True
    return False


def _dict_all_missing(entries: dict[str, Any]) -> bool:
    return all(_value_is_missing(v) for v in entries.values())


def _safe_int(value: object, default: int = 0) -> int:
    if value is None:
        return default
    if isinstance(value, int):
        return value
    if isinstance(value, float):
        return int(round(value))
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned:
            return default
        cleaned = cleaned.replace(",", ".")
        try:
            if "." in cleaned:
                return int(round(float(cleaned)))
            return int(cleaned)
        except ValueError as exc:
            raise ValueError(f"invalid integer value '{value}'") from exc
    raise ValueError(f"unsupported numeric value '{value}'")


def _ensure_drug_dict(value: object) -> dict[str, object]:
    if value is None:
        return {"name": None, "dosage": None, "producer": None}
    if isinstance(value, dict):
        name = value.get("name")
        dosage = value.get("dosage")
        producer = value.get("producer")
        if dosage is not None and isinstance(dosage, dict):
            dosage.setdefault("unit", "mg")
            dosage.setdefault("time", "day")
            if "amount" in dosage:
                dosage["amount"] = _safe_int(dosage["amount"])
        return {"name": name, "dosage": dosage, "producer": producer}
    if isinstance(value, str):
        cleaned = value.strip()
        if not cleaned or _is_unknown(cleaned):
            return {"name": None, "dosage": None, "producer": None}
        return {"name": cleaned, "dosage": None, "producer": None}
    raise ValueError(f"unsupported drug representation '{value}'")


def _ensure_required_core_fields(parameters_data: dict[str, object], row_number: int) -> None:
    if "dob" not in parameters_data:
        raise ValueError(f"Row {row_number}: missing required date of birth column")

    pressure = parameters_data.get("blood_pressure")
    if not isinstance(pressure, dict):
        raise ValueError(f"Row {row_number}: missing blood pressure data (systolic/diastolic)")

    for key in ("systolic", "diastolic"):
        if key not in pressure:
            raise ValueError(f"Row {row_number}: missing blood pressure value '{key}'")
        pressure[key] = _safe_int(pressure[key])

    for key in ("height", "weight", "bmi", "lvef"):
        if key not in parameters_data:
            raise ValueError(f"Row {row_number}: missing required value '{key}'")
        parameters_data[key] = _safe_int(parameters_data[key])


def _ensure_antiplatelet_defaults(parameters_data: dict[str, object]) -> None:
    therapy = parameters_data.setdefault("antiplatelet_therapy", {})
    if isinstance(therapy, dict):
        for key in _ANTIPLATELET_KEYS:
            therapy[key] = "" if therapy.get(key) is None else str(therapy.get(key))


def _ensure_diuretic_defaults(parameters_data: dict[str, object]) -> None:
    diuretics = parameters_data.setdefault("diuretics", {})
    if isinstance(diuretics, dict):
        diuretics["loop_diuretics"] = bool(diuretics.get("loop_diuretics"))
        for key in _DIURETIC_KEYS:
            diuretics[key] = _ensure_drug_dict(diuretics.get(key))


def _ensure_medication_defaults(parameters_data: dict[str, object]) -> None:
    for field_name in _DRUG_FIELD_NAMES:
        parameters_data[field_name] = _ensure_drug_dict(parameters_data.get(field_name))


def _ensure_cholesterol_defaults(parameters_data: dict[str, object]) -> None:
    cholesterol = parameters_data.setdefault("cholesterol", {})
    if isinstance(cholesterol, dict):
        cholesterol["total"] = _safe_int(cholesterol.get("total", 0))
        cholesterol["hdl"] = _safe_int(cholesterol.get("hdl", 0))
        cholesterol["ldl"] = _safe_int(cholesterol.get("ldl", 0))


def _normalize_embolic_occlusion(parameters_data: dict[str, object]) -> None:
    value = parameters_data.get("embolic_vascular_occlusion")
    if not isinstance(value, dict):
        parameters_data["embolic_vascular_occlusion"] = None
        return

    normalized = {
        "peripheral": value.get("peripheral"),
        "cerebro_vascular": value.get("cerebro_vascular"),
    }
    parameters_data["embolic_vascular_occlusion"] = (
        None if _dict_all_missing(normalized) else normalized
    )


def _normalize_statins_data(parameters_data: dict[str, object]) -> None:
    statins_value = parameters_data.get("statins")
    if not isinstance(statins_value, dict):
        parameters_data["statins"] = None
        return

    flags = {key: bool(statins_value.get(key)) for key in _STATIN_KEYS}
    parameters_data["statins"] = flags if any(flags.values()) else None


def _normalize_heart_insufficiency(
    parameters_data: dict[str, object],
    meta: dict[str, object],
    row_number: int,
) -> None:
    presence = meta.get("heart_insufficiency_present")
    hi_value = parameters_data.get("heart_insufficiency")

    if presence is False:
        parameters_data["heart_insufficiency"] = None
        return

    if not isinstance(hi_value, dict):
        parameters_data["heart_insufficiency"] = None
        return

    cleaned = {
        "first_diagnosis": hi_value.get("first_diagnosis"),
        "treatment_in_hospital": hi_value.get("treatment_in_hospital"),
        "nyha_stage": hi_value.get("nyha_stage"),
    }

    if cleaned["nyha_stage"] is not None:
        cleaned["nyha_stage"] = _safe_int(cleaned["nyha_stage"])
        if cleaned["nyha_stage"] not in (1, 2, 3, 4):
            raise ValueError(f"Row {row_number}: NYHA stage must be between I and IV")

    missing_all = _dict_all_missing(cleaned)
    if presence and missing_all:
        raise ValueError(
            (
                "Row {row}: heart failure indicated but supporting details "
                "(first diagnosis, hospitalization, NYHA) are missing"
            ).format(row=row_number)
        )

    parameters_data["heart_insufficiency"] = None if missing_all else cleaned


def _ensure_numeric_fields(parameters_data: dict[str, object]) -> None:
    parameters_data["time_since_first_event"] = _safe_int(
        parameters_data.get("time_since_first_event", 0)
    )
    parameters_data["ezetimibe"] = _safe_int(parameters_data.get("ezetimibe", 0))

    for field_name in _LAB_INT_FIELDS:
        parameters_data[field_name] = _safe_int(parameters_data.get(field_name, 0))


def _apply_csv_defaults(
    parameters_data: dict[str, object],
    meta: dict[str, object],
    row_number: int,
) -> None:
    _ensure_required_core_fields(parameters_data, row_number)
    _ensure_antiplatelet_defaults(parameters_data)
    _ensure_diuretic_defaults(parameters_data)
    _ensure_medication_defaults(parameters_data)
    _ensure_cholesterol_defaults(parameters_data)
    _normalize_embolic_occlusion(parameters_data)
    _normalize_statins_data(parameters_data)
    _normalize_heart_insufficiency(parameters_data, meta, row_number)
    _ensure_numeric_fields(parameters_data)


def _normalize_csv_row(row: dict[str, str]) -> dict[str, str]:
    return {
        _normalize_csv_header(header): value if value is not None else ""
        for header, value in row.items()
    }


def _assign_field_value(
    definition: CsvFieldDefinition,
    converted: object | None,
    parameters_data: dict[str, object],
    patient_meta: dict[str, object],
    meta: dict[str, object],
) -> None:
    if converted is None or definition.path is None:
        return

    if definition.target == "parameters":
        _assign_nested(parameters_data, definition.path, converted)
    elif definition.target == "patient":
        patient_meta[definition.path] = converted
    else:
        meta[definition.path] = converted


def _convert_row_values(
    normalized_row: dict[str, str],
    row_number: int,
) -> tuple[dict[str, object], dict[str, object], dict[str, object]]:
    parameters_data: dict[str, object] = {}
    patient_meta: dict[str, object] = {}
    meta: dict[str, object] = {}

    for header, raw_value in normalized_row.items():
        if not header:
            continue
        field_definition = CSV_FIELD_LOOKUP.get(header)
        if field_definition is None:
            continue
        try:
            converted = field_definition.converter(raw_value or "")
        except ValueError as exc:
            raise ValueError(
                (
                    "Row {row}: invalid value for '{alias}': {error}".format(
                        row=row_number,
                        alias=field_definition.primary_alias,
                        error=exc,
                    )
                )
            ) from exc

        _assign_field_value(
            field_definition,
            converted,
            parameters_data,
            patient_meta,
            meta,
        )

    return parameters_data, patient_meta, meta


def _validate_required_fields(
    parameter_data: dict[str, object],
    patient_meta: dict[str, object],
    row_number: int,
) -> None:
    for definition in CSV_FIELD_DEFINITIONS:
        if not definition.required or definition.path is None:
            continue
        if definition.target == "parameters":
            value = _get_nested_value(parameter_data, definition.path)
        else:
            value = patient_meta.get(definition.path)

        if _value_is_missing(value):
            raise ValueError(
                (
                    "Row {row}: required column '{alias}' is missing or empty".format(
                        row=row_number,
                        alias=definition.primary_alias,
                    )
                )
            )


def _convert_csv_row_to_patient(row: dict[str, str], row_number: int) -> patient.Patient:
    normalized_row = _normalize_csv_row(row)
    parameter_data, patient_meta, meta = _convert_row_values(normalized_row, row_number)
    _validate_required_fields(parameter_data, patient_meta, row_number)
    _apply_csv_defaults(parameter_data, meta, row_number)

    try:
        parameters_obj = patient.Parameters.from_toml(parameter_data)
    except ValueError as exc:
        raise ValueError(f"Row {row_number}: {exc}") from exc

    name_candidate = patient_meta.get("name")
    patient_name = (
        name_candidate
        if isinstance(name_candidate, str) and name_candidate.strip()
        else f"Imported Patient {row_number - 1}"
    )
    return patient.Patient(name=patient_name, parameters=parameters_obj)


def import_patients_from_csv(filename: PathLike[str]) -> list[patient.Patient] | OSError:
    """Import one or more patients from a CSV file."""
    path = Path(filename)
    try:
        with open(path, encoding="utf-8-sig", newline="") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames is None:
                raise ValueError("CSV file must contain a header row")

            patients: list[patient.Patient] = []
            for row_index, row in enumerate(reader, start=2):
                if row is None:
                    continue
                if not any((value or "").strip() for value in row.values()):
                    continue
                patients.append(_convert_csv_row_to_patient(row, row_index))
            return patients
    except OSError as exc:
        logging.error("Failed to read CSV file '%s': %s", filename, exc)
        return exc


def save_patient_data(
    patient: patient.Patient,
    save_path: PathLike[str],
    file_format: str,
    use_new_format: bool = True,  # Default to new format
    config_data: config.Config | None = None,
    resource_files: dict[str, PathLike[str]] | None = None,
    previous_save_file: "SaveFile | None" = None,
) -> OSError | None:
    """Save the patient data to a file.

    Args:
        patient: Patient data to save
        save_path: Path where to save the file
        file_format: Format to save in ('toml', 'xlsx', 'zip')
        use_new_format: Whether to use the new SaveFile format (default: True)
        config_data: Optional config data to include in SaveFile
        resource_files: Optional resource files to include in SaveFile
        previous_save_file: Previous SaveFile for change tracking
    """
    logging.info(translate_by_key("m_saving_patient_data").format(path=save_path))

    # Auto-detect format based on extension and default to new format
    path_obj = Path(save_path)

    # Use new format by default, or if explicitly requested, or if ZIP extension
    if use_new_format or file_format == "zip" or path_obj.suffix.lower() == ".zip":
        # If user specified a non-zip extension but wants new format, use .zip
        if use_new_format and path_obj.suffix.lower() not in [".zip"]:
            save_path = path_obj.with_suffix(".zip")
            logging.info("Using new SaveFile format, changing extension to .zip: %s", save_path)

        return save_patient_data_advanced(
            patient, save_path, config_data, resource_files, previous_save_file
        )

    # Legacy format handling (only when explicitly requested)
    if file_format == "toml":
        logging.warning(
            "Using legacy TOML format. Consider migrating to new SaveFile format (.zip)"
        )
        with open(save_path, "w") as file:
            doc = patient.as_toml()
            file.write(doc.as_string())
    elif file_format == "xlsx":
        try:
            _save_patient_to_xlsx(patient, save_path)
        except Exception as e:
            msg = translate_by_key("m_xlsx_save_error").format(error=str(e))
            logging.error(msg)
            return OSError(msg)
    else:
        msg = translate_by_key("m_unsupported_format").format(format=file_format)
        logging.error(msg)
        return OSError(msg)


def toml_to_builtin(
    value: (
        tomlkit.items.Table
        | tomlkit.items.Array
        | tomlkit.items.InlineTable
        | tomlkit.items.String
        | tomlkit.items.Integer
        | tomlkit.items.Float
        | util.TomlConvertibleType
    ),
) -> util.TomlConvertibleType:  # type: ignore
    """Recursively convert toml types to dicts and builtin types."""
    simple_item_converters = (
        (tomlkit.items.String, lambda v: str(v.value)),
        (tomlkit.items.Integer, lambda v: int(v.value)),
        (tomlkit.items.Float, lambda v: float(v.value)),
        (tomlkit.items.Bool, lambda v: bool(v.value)),
        (tomlkit.items.Date, lambda v: v.value),
        (tomlkit.items.DateTime, lambda v: v.value),
        (tomlkit.items.Time, lambda v: v.value),
    )

    for item_type, converter in simple_item_converters:
        if isinstance(value, item_type):
            return converter(value)

    if isinstance(value, (tomlkit.items.Table, tomlkit.items.InlineTable, dict)):
        return {k: toml_to_builtin(v) for k, v in value.items()}

    if isinstance(value, (tomlkit.items.Array, list, tuple)):
        return [toml_to_builtin(v) for v in value]

    return value


def import_patient_data(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a file.

    Delegates to the appropriate import function based on the file extension
    or type. Supports both legacy formats (.toml, .xlsx) and new SaveFile format (.zip).
    """
    logging.info(translate_by_key("m_loading_patient_data").format(path=filename))
    path = Path(filename)
    if not (path.exists() and path.is_file()):
        logging.error(translate_by_key("m_file_not_found").format(path=filename))
        return None

    try:
        match path.suffix.lower():
            case ".toml":
                # Legacy TOML format
                with open(filename, "r") as file:
                    doc = tomlkit.loads(file.read())
                    doc = toml_to_builtin(doc)
                    return patient.Patient.from_toml(toml_data=doc)  # type: ignore

            case ".zip":
                # New SaveFile format
                return import_patient_data_advanced(filename)

            case ".xlsx":
                return _load_patient_from_xlsx(filename)

            case _:
                msg = translate_by_key("m_unsupported_format").format(format=path.suffix)
                logging.error(msg)
                return None

    except OSError as e:
        logging.error(translate_by_key("m_error_reading_file").format(path=filename))
        return e
    except Exception as e:
        logging.error(translate_by_key("m_error_parsing_file").format(path=filename))
        logging.error("Error details: %s", str(e))
        return OSError(f"Failed to parse file: {e}")


# Save-file format:
# - json format
# - collection of many config and save files
# - zip everything
# - meta data file
# - resource files
# - parameters
# - possibly encryption


ChangeUri = NewType("ChangeUri", str)

ZIP_PATH_ALLOWD_CHARS = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_./ "


class ZipPath(str):
    """Path to a file in a zip archive."""

    def __new__(cls, path: str) -> "ZipPath":
        """Create a new instance of ZipPath."""
        # First convert backslashes to forward slashes
        normalized_path = path.replace("\\", "/")

        # Check for invalid characters after conversion
        invalid_chars = set(normalized_path) - set(ZIP_PATH_ALLOWD_CHARS)
        if invalid_chars:
            raise ValueError(f"Invalid characters in path: {''.join(invalid_chars)}")

        # Create the instance
        instance = str.__new__(cls, normalized_path)
        return instance

    def __repr__(self) -> str:
        return f"ZipPath({str(self)!r})"


class ChangePath:
    """Exact location of a change in a save file.

    has format `path/to/file.ext:line_from:column_from::line_to:column_to`.
    """

    path: str
    entire_file: bool

    def __init__(self, path: ChangeUri | Path):
        if isinstance(path, Path):
            # entire file
            self.path = path.as_posix()
            self.entire_file = True
        else:
            self.path = path
            self.entire_file = False

    def file(self) -> Path:
        """Get the file path of the change."""
        if self.entire_file:
            return Path(self.path)
        else:
            path = self.path.split(":")[0]
            return Path(path)

    def __str__(self) -> str:
        return self.path

    def __repr__(self) -> str:
        return f"ChangePath({self.path})"

    def range(self) -> tuple[int, int, int, int] | None:
        """Get the range of the change."""
        if self.entire_file:
            return None
        else:
            parts = self.path.split(":")[1:]
            tup = tuple(map(int, parts))
            assert len(tup) == 4, "Invalid range"
            return tup


def save_config(config: config.Config, file_path: str | None) -> None:
    """Save the config to a file."""
    if file_path is None:
        file_path = (
            f"{config.default_save_path}/config.toml" if config.default_save_path else "config.toml"
        )

    if not (parent := Path(file_path).parent).exists():
        os.makedirs(parent)

    with open(file_path, "w") as file:
        doc = config.to_toml()
        file.write(doc)


class ChangeType(Enum):
    """Type of change."""

    ADD = "add"
    REMOVE = "remove"
    UPDATE = "update"


@dataclass
class Change:
    """Change history entry."""

    date: datetime
    type: ChangeType
    path: ChangePath | None

    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        return {
            "date": self.date.isoformat(),
            "type": self.type.value,
            "path": str(self.path) if self.path else None,
        }


@dataclass
class Diff:
    """Data difference between two versions."""

    date: datetime
    changes: list[Change]
    data: dict[str, util.TomlType]

    def to_dict(self) -> dict[str, Any]:
        """Convert to JSON-serializable dictionary."""
        from . import util

        # Convert data to JSON-serializable format using utility function
        serializable_data = util.convert_to_json_serializable(self.data)

        return {
            "date": self.date.isoformat(),
            "changes": [change.to_dict() for change in self.changes],
            "data": serializable_data,
        }


@dataclass
class MetaData:
    """Meta data for a save file."""

    version: str
    last_updated: datetime
    creation_date: datetime
    change_history: Optional[list[Diff]]


class SaveFile:
    """Class for handling save files."""

    def __init__(self, save_path: PathLike[str]):
        """Initialize the save file."""
        self.save_path = Path(save_path)
        self.meta_data: MetaData | None = None
        self.config_files: list[ZipPath] = []
        self.config_data: config.Config | None = None
        self.patient_data: patient.Patient | None = None
        self.resource_files: dict[str, ZipPath] = {}
        self.data_diff: list[Diff] = []
        self.is_loaded: bool = False

    def _list_files(self, archive: zipfile.ZipFile | None = None) -> list[ZipPath]:
        """List all files in the save file."""
        if archive is not None:
            return [ZipPath(n) for n in archive.namelist()]
        else:
            with zipfile.ZipFile(self.save_path, "r") as zf:
                return [ZipPath(n) for n in zf.namelist()]

    def _load_meta_data(self, archive: zipfile.ZipFile | None = None) -> None:
        """Load the meta data from the save file."""
        if archive is not None:
            with archive.open("meta.json") as f:
                doc = json.load(f)
                self.meta_data = MetaData(
                    version=doc["version"],
                    last_updated=datetime.fromisoformat(doc["last_updated"]),
                    creation_date=datetime.fromisoformat(doc["creation_date"]),
                    change_history=doc.get("change_history"),
                )
        else:
            with zipfile.ZipFile(self.save_path, "r") as zf:
                with zf.open("meta.json") as f:
                    doc = json.load(f)
                    self.meta_data = MetaData(
                        version=doc["version"],
                        last_updated=datetime.fromisoformat(doc["last_updated"]),
                        creation_date=datetime.fromisoformat(doc["creation_date"]),
                        change_history=doc.get("change_history"),
                    )

    def save(self) -> OSError | None:
        """Save the save file."""
        from . import __version__

        if self.patient_data is None:
            return OSError("No patient data to save")

        logging.info("Saving save file to `%s`.", self.save_path)

        try:
            with zipfile.ZipFile(self.save_path, "w") as zf:
                # save meta data
                with zf.open("meta.json", "w") as f:
                    doc = {
                        "version": __version__,
                        "last_updated": datetime.now().isoformat(),
                        "creation_date": datetime.now().isoformat(),
                        "change_history": [diff.to_dict() for diff in self.data_diff],
                    }
                    f.write(json.dumps(doc).encode("utf-8"))

                # save config files
                for file in self.config_files:
                    if Path(file).exists():
                        zf.write(file, file)

                # save config data
                if self.config_data is not None:
                    with zf.open("config.toml", "w") as f:
                        config_toml = self.config_data.to_toml()
                        f.write(config_toml.encode("utf-8"))

                # save patient data
                with zf.open("patient.toml", "w") as f:
                    doc = self.patient_data.as_toml()
                    f.write(doc.as_string().encode("utf-8"))

                # save resource files
                for archive_path, file_path in self.resource_files.items():
                    if Path(file_path).exists():
                        zf.write(file_path, archive_path)

            return None
        except Exception as e:
            logging.error("Failed to save SaveFile: %s", e)
            return OSError(f"Failed to save SaveFile: {e}")

    def _load_config_files(self, file_list: list[ZipPath] | None) -> None:
        """Load the config files from the save file."""
        self.config_files = []
        file_list = file_list or self._list_files()
        for file in file_list:
            if file.startswith("config/"):
                self.config_files.append(file)

    def _load_patient_data(self, archive: zipfile.ZipFile | None = None) -> None:
        """Load the patient data from the save file."""
        if archive is not None:
            with archive.open("patient.toml") as f:
                doc = tomlkit.parse(f.read())
                doc = toml_to_builtin(doc)  # Convert tomlkit types to Python builtins
                self.patient_data = patient.Patient.from_toml(cast(dict, doc))
        else:
            with zipfile.ZipFile(self.save_path, "r") as zf:
                with zf.open("patient.toml") as f:
                    doc = tomlkit.parse(f.read())
                    doc = toml_to_builtin(doc)  # Convert tomlkit types to Python builtins
                    self.patient_data = patient.Patient.from_toml(cast(dict, doc))

    def _load_resource_files(self, file_list: list[ZipPath] | None = None) -> None:
        """Load the resource files from the save file."""
        self.resource_files = {}
        file_list = file_list or self._list_files()
        for file in file_list:
            if file.startswith("resources/"):
                self.resource_files[file] = file

    def load(self) -> OSError | None:
        """Load the save file."""
        logging.info("Loading save file from `%s`.", self.save_path)
        if not self.save_path.exists():
            logging.error("Save file `%s` not found.", self.save_path)
            return OSError(f"Save file `{self.save_path}` not found.")

        try:
            with zipfile.ZipFile(self.save_path, "r") as archive:
                files = self._list_files(archive)
                self._load_meta_data(archive)
                self._load_patient_data(archive)
                self._load_config_files(files)
                self._load_resource_files(files)

            self.is_loaded = True
            return None
        except Exception as e:
            logging.error("Failed to load SaveFile: %s", e)
            return OSError(f"Failed to load SaveFile: {e}")

    def close(self) -> None:
        """Close the save file, clearing all data."""
        self.is_loaded = False
        self.meta_data = None  # type: ignore
        self.config_files = []
        self.patient_data = None  # type: ignore
        self.resource_files = {}
        self.data_diff = []
        self.save_path = Path("")

    def add_diff(self, diff: Diff) -> None:
        """Add a diff to the save file."""
        self.data_diff.append(diff)
        self.save()

    def get_diff(
        self, date: datetime | None, name: str | None, change: Change | None
    ) -> Diff | None:
        """Get a diff from the save file."""
        if date is not None:
            return self._get_diff_by_date(date)
        elif name is not None:
            return self._get_diff_by_name(name)
        elif change is not None:
            return self._get_diff_by_change(change)
        return None

    def _get_diff_by_date(self, date: datetime) -> Diff | None:
        """Get a diff by date."""
        for diff in self.data_diff:
            if diff.date == date:
                return diff
        return None

    def _get_diff_by_name(self, name: str) -> Diff | None:
        """Get a diff by name."""
        for diff in self.data_diff:
            if diff.date == name:
                return diff
        return None

    def _get_diff_by_change(self, change: Change) -> Diff | None:
        """Get a diff by change."""
        for diff in self.data_diff:
            if change in diff.changes:
                return diff
        return None


def save_patient_data_advanced(
    patient: patient.Patient,
    save_path: PathLike[str],
    config_data: config.Config | None = None,
    resource_files: dict[str, PathLike[str]] | None = None,
    previous_save_file: "SaveFile | None" = None,
) -> OSError | None:
    """Save patient data using the advanced SaveFile format.

    Args:
        patient: Patient data to save
        save_path: Path where to save the file (.zip extension recommended)
        config_data: Optional config data to include
        resource_files: Optional resource files to include
        previous_save_file: Previous SaveFile for change tracking
    """
    from . import __version__

    try:
        # Create a new SaveFile instance
        save_file = SaveFile(save_path)

        # Set up the SaveFile with current data
        save_file.patient_data = patient
        save_file.config_files = []
        save_file.resource_files = resource_files or {}
        save_file.data_diff = []
        save_file.config_data = config_data

        # Create metadata
        now = datetime.now()
        save_file.meta_data = MetaData(
            version=__version__, last_updated=now, creation_date=now, change_history=None
        )

        # If we have a previous save file, calculate and store the diff
        if previous_save_file is not None and previous_save_file.is_loaded:
            diff = calculate_patient_diff(previous_save_file.patient_data, patient)
            if diff is not None:
                save_file.add_diff(diff)

        # Save the file
        return save_file.save()

    except Exception as e:
        logging.error("Failed to save patient data in advanced format: %s", e)
        return OSError(f"Failed to save patient data: {e}")


def import_patient_data_advanced(filename: PathLike[str]) -> patient.Patient | OSError | None:
    """Import patient data from a SaveFile (.zip format).

    Args:
        filename: Path to the SaveFile (.zip)

    Returns:
        Patient object, OSError if failed, or None if file not found
    """
    try:
        save_file = SaveFile(filename)
        load_error = save_file.load()

        if load_error is not None:
            return load_error

        if not save_file.is_loaded:
            return OSError("Failed to load SaveFile")

        return save_file.patient_data

    except Exception as e:
        logging.error("Failed to import patient data from SaveFile: %s", e)
        return OSError(f"Failed to import SaveFile: {e}")


def convert_legacy_to_savefile(
    legacy_file: PathLike[str], output_file: PathLike[str], config_data: config.Config | None = None
) -> OSError | None:
    """Convert a legacy patient file (.toml) to the new SaveFile format (.zip).

    Args:
        legacy_file: Path to the legacy .toml file
        output_file: Path for the new .zip SaveFile
        config_data: Optional config data to include

    Returns:
        None if successful, OSError if failed
    """
    # Load patient data from legacy format
    patient_data = import_patient_data(legacy_file)

    if patient_data is None:
        return OSError("Failed to load legacy patient file")
    if isinstance(patient_data, OSError):
        return patient_data

    # Save in new format
    return save_patient_data_advanced(patient_data, output_file, config_data=config_data)


def detect_file_format(filename: PathLike[str]) -> str:
    """Detect the file format based on extension and content.

    Args:
        filename: Path to the file

    Returns:
        File format string: 'toml', 'zip', 'xlsx', or 'unknown'
    """
    path = Path(filename)

    if not path.exists():
        return "unknown"

    extension = path.suffix.lower()

    if extension == ".toml":
        return "toml"
    elif extension == ".zip":
        # Check if it's a valid SaveFile by looking for meta.json
        try:
            with zipfile.ZipFile(path, "r") as zf:
                if "meta.json" in zf.namelist():
                    return "zip"
                else:
                    return "unknown"
        except (zipfile.BadZipFile, OSError):
            return "unknown"
    elif extension in [".xlsx", ".xls"]:
        return "xlsx"
    else:
        return "unknown"


def calculate_patient_diff(
    old_patient: patient.Patient, new_patient: patient.Patient
) -> Diff | None:
    """Calculate the difference between two patient objects.

    Args:
        old_patient: Previous patient data
        new_patient: Current patient data

    Returns:
        Diff object containing the changes, or None if no changes detected
    """
    try:
        # Convert both patients to dictionaries for comparison
        old_dict = util.object_to_dict(old_patient)
        new_dict = util.object_to_dict(new_patient)

        if old_dict is None or new_dict is None:
            return None

        # Find changes between the dictionaries
        changes = []
        now = datetime.now()

        # Simple approach: compare flattened dictionaries
        old_flat_list = util.flatten_preserve_keys(old_dict) if isinstance(old_dict, dict) else []
        new_flat_list = util.flatten_preserve_keys(new_dict) if isinstance(new_dict, dict) else []

        # Convert to dictionaries for easier comparison
        old_flat = dict(old_flat_list) if old_flat_list else {}
        new_flat = dict(new_flat_list) if new_flat_list else {}

        # Find added keys
        for key in new_flat:
            if key not in old_flat:
                changes.append(
                    Change(
                        date=now, type=ChangeType.ADD, path=ChangePath(Path(f"patient.toml/{key}"))
                    )
                )

        # Find removed keys
        for key in old_flat:
            if key not in new_flat:
                changes.append(
                    Change(
                        date=now,
                        type=ChangeType.REMOVE,
                        path=ChangePath(Path(f"patient.toml/{key}")),
                    )
                )

        # Find updated keys
        for key in old_flat:
            if key in new_flat and old_flat[key] != new_flat[key]:
                changes.append(
                    Change(
                        date=now,
                        type=ChangeType.UPDATE,
                        path=ChangePath(Path(f"patient.toml/{key}")),
                    )
                )

        if not changes:
            return None

        return Diff(date=now, changes=changes, data=new_flat)

    except Exception as e:
        logging.error("Failed to calculate patient diff: %s", e)
        return None


def load_rules():
    """Load the rule file and register rule-based validators."""
    with open("resources/data/validators.rule", "r") as file:
        content = file.read()
        _rules_text = rules.parse_rules_string(content)
        _rules = rules.parse_rules(content)

        logging.info("Loaded %d rules.", len(_rules))
        with resource.ResourceManager.instance() as rm:
            rm.add_later("data/rules", lambda: resource.Resource(_rules_text))
            rm.add_later("data/rules/validators", lambda: resource.Resource(_rules))

        # Register each rule as a validator
        # _rules is a dict: field_name -> {function, parameters}
        for parameter_name, rule_dict in _rules.items():
            param_names = rule_dict["parameters"]

            def make_validator(
                func: Callable[..., Any], param_names: list[str]
            ) -> Callable[[object], bool]:
                def validator(value) -> bool:
                    v = value
                    # speculatively convert to Number not already a Number or Boolean
                    if not isinstance(v, (Number, Boolean)):
                        if isinstance(v, (int, float)):
                            v = Number(number=float(v), unit=None)
                        elif isinstance(v, bool):
                            v = Boolean(val=v)
                        else:
                            return False  # Cannot convert, fail validation
                    # Use the correct parameter name expected by the rule
                    if len(param_names) == 1:
                        kwargs = {param_names[0]: v}
                    else:
                        # If more than one parameter, only set the first; extend as needed
                        kwargs = {param_names[0]: v}
                    result = func(**kwargs)
                    if hasattr(result, "val"):
                        return bool(result.val)
                    return bool(result)

                return validator

            register_validator(parameter_name, make_validator(rule_dict["function"], param_names))


def load_rule_text() -> None:
    """Load the rules as text for displaying."""
    with open("resources/data/validators.rule", "r") as file:
        rule_string = file.read()
        parsed_rules = rules.parse_rules_string(rule_string)
        with resource.ResourceManager.instance() as rm:
            rm.add_resource(
                "data/rules/display", resource.Resource([str(rule) for rule in parsed_rules])
            )


def save_csv(
    data: list[tuple[str, (str | int | float | bool | date | datetime | NoneType)]]
    | dict[str, (str | int | float | bool | date | datetime | NoneType)],
    filename: str,
    delimiter: str = ",",
) -> None:
    """Save data to a CSV file."""
    import csv
    from pathlib import Path

    try:
        with open(Path(filename), mode="w", newline="") as file:
            writer = csv.writer(file, delimiter=delimiter)
            if isinstance(data, dict):
                for key, value in data.items():
                    writer.writerow([key, value])
            else:
                for row in data:
                    writer.writerow(row)
        logging.info("Saved data to `%s`.", filename)
    except OSError as e:
        logging.error("Error saving data to `%s`.", filename)
        raise e
    except Exception as e:
        logging.error("Error saving data to `%s`.", filename)
        raise e


def _validate_scores_directory(scores_dir: Path) -> bool:
    """Validate that the scores directory exists and is accessible.

    Args:
        scores_dir: Path to the scores directory

    Returns:
        True if directory is valid, False otherwise
    """
    if not scores_dir.exists() or not scores_dir.is_dir():
        logging.warning("Scores directory does not exist: %s", scores_dir)
        return False
    return True


def _find_score_files(scores_dir: Path) -> list[Path] | None:
    """Find all score files in the scores directory.

    Args:
        scores_dir: Path to the scores directory

    Returns:
        List of score file paths, or None if scanning failed
    """
    try:
        score_files = list(scores_dir.glob("*.txt"))
        logging.debug(
            "Found %d score files to process: %s", len(score_files), [f.name for f in score_files]
        )
        return score_files
    except OSError as e:
        logging.error("Failed to scan scores directory %s: %s", scores_dir, e)
        return None


def _read_score_file(score_file: Path) -> str | None:
    """Read and validate the content of a score file.

    Args:
        score_file: Path to the score file

    Returns:
        File content as string, or None if reading failed
    """
    try:
        with open(score_file, "r", encoding="utf-8") as f:
            file_content = f.read()
    except OSError as e:
        logging.error("Failed to read score file %s: %s", score_file.name, e)
        return None
    except UnicodeDecodeError as e:
        logging.error("Failed to decode score file %s (encoding issue): %s", score_file.name, e)
        return None

    if not file_content.strip():
        logging.warning("Score file %s is empty, skipping", score_file.name)
        return None

    return file_content


def _extract_score_name(score_file: Path) -> str:
    """Extract the score name from the filename.

    Args:
        score_file: Path to the score file

    Returns:
        Extracted score name with _rules suffix removed if present
    """
    score_name = score_file.stem
    if score_name.endswith("_rules"):
        score_name = score_name[:-6]  # Remove '_rules' suffix
    return score_name


def _parse_score_content(file_content: str, score_name: str) -> object | None:
    """Parse score content using score_from_text.

    Args:
        file_content: The score file content
        score_name: Name of the score

    Returns:
        Parsed score object, or None if parsing failed
    """
    try:
        score_obj = score_from_text(
            text=file_content, description=f"External score definition for {score_name}"
        )
        logging.debug(
            "Successfully parsed score '%s' with %d parameters and %d functions",
            score_name,
            len(score_obj.required_parameters),
            len(score_obj.functions),
        )
        return score_obj
    except ValueError as e:
        logging.error("Failed to parse score content for '%s': %s", score_name, e)
        return None
    except Exception as e:
        logging.error("Unexpected error parsing score '%s': %s", score_name, e)
        return None


def _store_score_in_resource_manager(
    score_obj: object, score_name: str, rm: resource.ResourceManager
) -> bool:
    """Store the parsed score in the resource manager.

    Args:
        score_obj: The parsed score object
        score_name: Name of the score
        rm: Resource manager instance

    Returns:
        True if storage succeeded, False otherwise
    """
    resource_key = f"scores/{score_name}"
    try:
        rm.add_resource(resource_key, resource.Resource(score_obj))
        logging.debug(
            "Successfully stored score '%s' in resource manager with key '%s'",
            score_name,
            resource_key,
        )
        return True
    except Exception as e:
        logging.error("Failed to store score '%s' in resource manager: %s", score_name, e)
        return False


def _process_single_score_file(score_file: Path, rm: resource.ResourceManager) -> bool:
    """Process a single score file through the complete pipeline.

    Args:
        score_file: Path to the score file to process
        rm: Resource manager instance

    Returns:
        True if processing succeeded, False otherwise
    """
    logging.debug("Processing score file: %s", score_file.name)

    # Read file content
    file_content = _read_score_file(score_file)
    if file_content is None:
        return False

    # Extract score name
    score_name = _extract_score_name(score_file)
    logging.debug("Parsing score '%s' from file %s", score_name, score_file.name)

    # Parse score content
    score_obj = _parse_score_content(file_content, score_name)
    if score_obj is None:
        return False

    # Store in resource manager
    return _store_score_in_resource_manager(score_obj, score_name, rm)


def _log_loading_summary(loaded_scores: int, failed_scores: int, scores_dir: Path) -> None:
    """Log a summary of the score loading results.

    Args:
        loaded_scores: Number of successfully loaded scores
        failed_scores: Number of failed score loads
        scores_dir: Path to the scores directory
    """
    if loaded_scores > 0:
        logging.info("Successfully loaded %d external scores into resource manager", loaded_scores)

    if failed_scores > 0:
        logging.warning("Failed to load %d score files", failed_scores)

    if loaded_scores == 0 and failed_scores == 0:
        logging.info("No score files processed from directory: %s", scores_dir)

    logging.debug(
        "External score loading completed. Loaded: %d, Failed: %d", loaded_scores, failed_scores
    )


def load_external_scores_background(max_workers: int = 4) -> threading.Thread:
    """Load all score algorithms in a background thread, using parallel loading."""

    def _background_task():
        scores_dir = Path("resources/data/scores")
        logging.debug("Starting external score loading from directory: %s", scores_dir)
        if not _validate_scores_directory(scores_dir):
            return
        score_files = _find_score_files(scores_dir)
        if score_files is None:
            return
        if not score_files:
            logging.warning("No score files found in directory: %s", scores_dir)
            return
        loaded_scores = 0
        failed_scores = 0
        with resource.ResourceManager.instance() as rm:
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                future_to_file = {
                    executor.submit(_process_single_score_file, score_file, rm): score_file
                    for score_file in score_files
                }
                for future in as_completed(future_to_file):
                    score_file = future_to_file[future]
                    try:
                        result = future.result()
                        if result:
                            loaded_scores += 1
                        else:
                            failed_scores += 1
                    except Exception as e:
                        logging.error(
                            "Unexpected error processing score file %s: %s", score_file.name, e
                        )
                        failed_scores += 1
        _log_loading_summary(loaded_scores, failed_scores, scores_dir)

    thread = threading.Thread(target=_background_task, name="ScoreLoaderThread", daemon=True)
    thread.start()
    return thread


class SaveFileManager:
    """Manages SaveFile instances and tracks changes for diff generation."""

    def __init__(self):
        """Initialize the SaveFile manager."""
        self.current_save_file: SaveFile | None = None
        self.current_patient: patient.Patient | None = None
        self.last_save_path: Path | None = None
        self.config_data: config.Config | None = None
        self.resource_files: dict[str, PathLike[str]] = {}

    def load_from_file(self, file_path: PathLike[str]) -> patient.Patient | OSError | None:
        """Load a patient from file and track the SaveFile state.

        Args:
            file_path: Path to the file to load

        Returns:
            Patient data if successful, OSError if failed, None if not found
        """
        patient_data = import_patient_data(file_path)

        if isinstance(patient_data, patient.Patient):
            self.current_patient = patient_data
            self.last_save_path = Path(file_path)

            # If it's a SaveFile format, track the SaveFile instance
            if detect_file_format(file_path) == "zip":
                try:
                    save_file = SaveFile(file_path)
                    load_error = save_file.load()
                    if load_error is None:
                        self.current_save_file = save_file
                except Exception as e:
                    logging.warning("Could not load SaveFile for tracking: %s", e)
                    self.current_save_file = None
            else:
                self.current_save_file = None

        return patient_data

    def save_to_file(
        self,
        patient_data: patient.Patient,
        file_path: PathLike[str],
        file_format: str | None = None,
        force_legacy: bool = False,
    ) -> OSError | None:
        """Save patient data with change tracking.

        Args:
            patient_data: Patient data to save
            file_path: Path where to save
            file_format: File format ('toml', 'zip', or auto-detect)
            force_legacy: Force use of legacy format

        Returns:
            None if successful, OSError if failed
        """
        path_obj = Path(file_path)

        # Auto-detect format if not specified
        if file_format is None:
            if path_obj.suffix.lower() == ".toml":
                file_format = "toml"
            elif path_obj.suffix.lower() == ".zip":
                file_format = "zip"
            else:
                file_format = "zip"  # Default to new format

        # Use new format unless legacy is forced
        use_new_format = not force_legacy and file_format != "toml"

        try:
            # Save using the appropriate method
            result = save_patient_data(
                patient_data,
                file_path,
                file_format,
                use_new_format=use_new_format,
                config_data=self.config_data,
                resource_files=self.resource_files,
                previous_save_file=self.current_save_file,
            )

            # Update tracking state if save was successful
            if result is None:
                self.current_patient = patient_data
                self.last_save_path = path_obj

                # Update SaveFile tracking for new format
                if use_new_format:
                    try:
                        new_save_file = SaveFile(file_path)
                        logging.debug("Loading new SaveFile for tracking: %s", file_path)
                        load_error = new_save_file.load()
                        if load_error is None:
                            self.current_save_file = new_save_file
                    except Exception as e:
                        logging.warning("Could not load new SaveFile for tracking: %s", e)

            return result

        except Exception as e:
            logging.error("Failed to save patient data: %s", e)
            return OSError(f"Save failed: {e}")

    def set_config_data(self, config_data: config.Config) -> None:
        """Set the config data to include in SaveFiles."""
        self.config_data = config_data

    def add_resource_file(self, name: str, file_path: PathLike[str]) -> None:
        """Add a resource file to include in SaveFiles."""
        self.resource_files[name] = file_path

    def clear_state(self) -> None:
        """Clear the current state."""
        self.current_save_file = None
        self.current_patient = None
        self.last_save_path = None
        self.resource_files.clear()

    def has_changes(self, new_patient: patient.Patient) -> bool:
        """Check if there are changes compared to the current patient.

        Args:
            new_patient: Patient data to compare

        Returns:
            True if there are changes, False otherwise
        """
        if self.current_patient is None:
            return True

        try:
            diff = calculate_patient_diff(self.current_patient, new_patient)
            return diff is not None and len(diff.changes) > 0
        except Exception:
            return True  # Assume changes if comparison fails

    def get_change_summary(self, new_patient: patient.Patient) -> str:
        """Get a human-readable summary of changes.

        Args:
            new_patient: Patient data to compare against current state

        Returns:
            String summary of changes
        """
        if self.current_patient is None:
            return "New patient data (no previous state to compare)"

        try:
            diff = calculate_patient_diff(self.current_patient, new_patient)
            if diff is None or not diff.changes:
                return "No changes detected"

            summary_lines = [f"Found {len(diff.changes)} changes:"]

            for change in diff.changes[:10]:  # Limit to first 10 changes for readability
                change_type = change.type.value.upper()
                path = change.path.file().name if change.path else "unknown"
                summary_lines.append(f"  - {change_type}: {path}")

            if len(diff.changes) > 10:
                summary_lines.append(f"  ... and {len(diff.changes) - 10} more changes")

            return "\n".join(summary_lines)

        except Exception as e:
            return f"Could not analyze changes: {e}"


# Global SaveFile manager instance
_save_file_manager = SaveFileManager()


def get_save_file_manager() -> SaveFileManager:
    """Get the global SaveFile manager instance."""
    return _save_file_manager


# Convenience functions for easy transition to new file system


def save_patient_data_simple(
    patient_data: patient.Patient, file_path: PathLike[str], use_legacy: bool = False
) -> OSError | None:
    """Simplified save function that uses the new SaveFile system by default.

    Args:
        patient_data: Patient data to save
        file_path: Path where to save the file
        use_legacy: If True, forces legacy TOML format

    Returns:
        None if successful, OSError if failed
    """
    save_manager = get_save_file_manager()
    return save_manager.save_to_file(patient_data, file_path, force_legacy=use_legacy)


def load_patient_data_simple(file_path: PathLike[str]) -> patient.Patient | OSError | None:
    """Simplified load function that handles both formats and tracks state.

    Args:
        file_path: Path to the patient file

    Returns:
        Patient data if successful, OSError if failed, None if not found
    """
    save_manager = get_save_file_manager()
    return save_manager.load_from_file(file_path)


def migrate_legacy_file(
    legacy_path: PathLike[str], new_path: PathLike[str] | None = None
) -> OSError | None:
    """Migrate a legacy patient file to the new SaveFile format.

    Args:
        legacy_path: Path to the legacy file (.toml)
        new_path: Path for the new file (.zip). If None, replaces extension

    Returns:
        None if successful, OSError if failed
    """
    if new_path is None:
        new_path = Path(legacy_path).with_suffix(".zip")

    return convert_legacy_to_savefile(legacy_path, new_path)


def check_file_needs_migration(file_path: PathLike[str]) -> bool:
    """Check if a file is in legacy format and should be migrated.

    Args:
        file_path: Path to check

    Returns:
        True if file is legacy format and should be migrated
    """
    format_type = detect_file_format(file_path)
    return format_type == "toml"


def _save_patient_to_xlsx(patient_data: patient.Patient, save_path: PathLike[str]) -> None:
    """Save patient data to an XLSX file."""
    from openpyxl import Workbook

    wb = Workbook()
    ws = wb.active
    ws.title = "Patient Data"

    # Header
    ws.append(["Field", "Value"])

    # Patient basic info
    ws.append(["Name", patient_data.name])

    # Get patient data as value dictionary
    patient_dict = patient_data.as_value_dict()

    # Add all parameter values
    for key, value in patient_dict.items():
        if key != "name":  # Skip name as we already added it
            ws.append([key, str(value)])

    # Save the workbook
    wb.save(save_path)


def _load_patient_from_xlsx(file_path: PathLike[str]) -> patient.Patient | OSError:
    """Load patient data from an XLSX file.

    Args:
        file_path: Path to the XLSX file

    Returns:
        Patient object if successful, OSError if failed
    """
    try:
        from openpyxl import load_workbook
    except ImportError as e:
        return OSError(f"openpyxl library not available: {e}")

    try:
        wb = load_workbook(file_path)
        ws = wb.active

        if ws is None:
            wb.close()
            return OSError("No active worksheet found in XLSX file")

        # Create a dictionary to store the data
        data = {}

        # Skip header row and read data
        for row in ws.iter_rows(min_row=2, values_only=True):
            if len(row) >= 2 and row[0]:
                field, value = row[0], row[1]
                data[field] = value

        wb.close()

        # Try to create a patient with the loaded data
        try:
            # For XLSX files, we need to provide some default values for required fields
            # Since XLSX format may not contain all required data, create minimal structure
            patient_name = data.get("name", "Unknown")

            # Try to create parameters from available data, but this will likely fail
            # due to missing required fields in typical XLSX exports
            if len(data) > 1:  # More than just name
                try:
                    params = patient.Parameters.from_toml(data)
                    return patient.Patient(name=patient_name, parameters=params)
                except (ValueError, KeyError) as e:
                    logging.warning(f"Could not create full parameters from XLSX data: {e}")

            # If full parameter creation fails, return an error indicating incomplete data
            return OSError(
                f"XLSX file does not contain sufficient data to create a complete patient record. "
                f"Found fields: {list(data.keys())}"
            )

        except Exception as e:
            logging.error(f"Failed to create patient object from XLSX data: {e}")
            return OSError(f"Failed to create patient from XLSX data: {e}")

    except Exception as e:
        logging.error(f"Failed to load XLSX file {file_path}: {e}")
        return OSError(f"Failed to load XLSX file: {e}")
        minimal_params = patient.Parameters()
        return patient.Patient(name=data.get("name", "Unknown"), parameters=minimal_params)


def load_external_scores() -> None:
    """Load all score algorithms using the enhanced ScoreImporter.

    This function uses the ScoreImporter class to load and validate scores
    from the resources/data/scores directory with better error handling
    and metadata extraction.
    """
    scores_dir = Path("resources/data/scores")

    logging.debug("Starting enhanced external score loading from directory: %s", scores_dir)

    try:
        # Initialize the importer
        importer = ScoreImporter(scores_dir)

        # Import all scores
        imported_scores = importer.import_all_scores()

        # Store scores in resource manager
        with resource.ResourceManager.instance() as rm:
            for score_name, (score_obj, metadata) in imported_scores.items():
                # Store the score object
                score_resource_key = f"scores/{score_name}"
                rm.add_resource(score_resource_key, resource.Resource(score_obj))

                # Store metadata separately
                metadata_resource_key = f"scores/{score_name}/metadata"
                rm.add_resource(metadata_resource_key, resource.Resource(metadata))

                logging.debug(
                    "Successfully loaded enhanced score '%s' with %d parameters and %d functions",
                    score_name,
                    len(score_obj.required_parameters),
                    len(score_obj.functions),
                )

        logging.info(
            "Enhanced external score loading completed. Successfully loaded: %d scores",
            len(imported_scores),
        )

    except Exception as e:
        logging.error("Failed to load external scores with enhanced importer: %s", e)


def get_score_importer() -> Optional[ScoreImporter]:
    """Get a ScoreImporter instance for the default scores directory.

    Returns:
        ScoreImporter instance or None if initialization fails
    """
    try:
        return ScoreImporter(Path("resources/data/scores"))
    except Exception as e:
        logging.error("Failed to create ScoreImporter: %s", e)
        return None
