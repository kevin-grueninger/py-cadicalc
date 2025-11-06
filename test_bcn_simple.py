"""Simple test of BCN Bio calculation to debug the 100% mortality issue."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from cadicalc.logic import bcn_bio

# Minimal patient data matching R example
patient = {
    "age": 68,
    "female": 0,
    "nyha": 3,
    "lvef": 30,
    "sodium": 130,
    "egfr": 45,
    "hemoglobin": 12,
    "furosemide/torasemide": 0,
    "furosemide_dose_2": 1,
    "furosemide_dose_3": 0,
    "statin treatment": 1,
    "acei_arb": 1,
    "beta blocker treatment": 1,
    "hf duration": 10,
    "diabetes": 0,
    "no. hospitalizations": 1,
    "mra": 0,
    "icd": 1,
    "crt": 0,
    "arni": 0,
}

print("Testing BCN Bio Model 1 calculation...")
print(f"Patient age: {patient['age']}")
print(f"Patient NYHA: {patient['nyha']}")
print(f"Patient LVEF: {patient['lvef']}")

try:
    score = bcn_bio(patient, model=1, target_year=1)
    print(f"\n1-Year Mortality Risk: {score.score:.2f}%")
    print(f"Risk Category: {score.grade.name}")
    
    # According to R package, this should give around 15-20% mortality
    # If we're getting 100%, something is wrong
    
except Exception as e:
    print(f"\nError: {e}")
    import traceback
    traceback.print_exc()
