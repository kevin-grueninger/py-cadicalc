"""Definitions of medical data structures for the patient module."""

from collections import namedtuple

HeartInsufficiency = namedtuple(
    "HeartInsufficiency",
    ["first_diagnosis", "last_treatment_in_hospital", "nyha_stage"],
)

BloodPressure = namedtuple("BloodPressure", ["systolic", "diastolic"])
EmbolicVascularOcclusion = namedtuple(
    "EmbolicVascularOcclusion", ["peripheral", "cerebro_vascular"]
)
AntiplateletTherapy = namedtuple(
    "AntiplateletTherapy",
    [
        "aspirin_plus_dual_antiplatelet",
        "aspirin_plus_low_dose_doac",
        "aspirin",
        "marcumar_falithrom",
    ],
)
Diuretics = namedtuple(
    "Diuretics",
    ["loop_diuretics", "torasemide", "furosemide", "thiazide_diuretics"],
)
Statins = namedtuple(
    "Statins",
    [
        "fluvastatin",
        "pravastatin",
        "simvastatin",
        "atorvastatin",
        "lovastatin",
        "rosuvastatin",
    ],
)
Cholesterol = namedtuple("Cholesterol", ["total", "hdl", "ldl"])
