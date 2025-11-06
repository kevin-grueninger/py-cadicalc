"""Debug BCN Bio calculation to find the 100% mortality bug."""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

import logging
logging.basicConfig(level=logging.DEBUG)

from cadicalc.logic import bcn_bio, _bcn_bio_params, _preprocess_bcn_parameters, _bcn_beta, _rename_keys

# Minimal patient data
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

print("\n=== Step 1: Original patient data ===")
for k, v in patient.items():
    print(f"  {k}: {v}")

params = _bcn_bio_params(patient.copy())
print("\n=== Step 2: After _bcn_bio_params ===")
for k, v in params.items():
    print(f"  {k}: {v}")

processed = _preprocess_bcn_parameters(params.copy())
print("\n=== Step 3: After _preprocess_bcn_parameters ===")
for k, v in processed.items():
    print(f"  {k}: {v}")

beta_coeffs = _bcn_beta()[0]  # Model 1
print(f"\n=== Step 4: Beta coefficients (Model 1) ===")
print(f"  intercept: {beta_coeffs['intercept']}")
print(f"  gamma: {beta_coeffs['gamma']}")

beta_coeffs_renamed = _rename_keys(beta_coeffs.copy())
print("\n=== Step 5: After renaming keys ===")
for k, v in beta_coeffs_renamed.items():
    if k not in ['intercept', 'gamma'] and v != 0:
        print(f"  {k}: {v}")

# Calculate vector_multiplications manually
vector_sum = 0
print("\n=== Step 6: Vector multiplication ===")
for k in beta_coeffs_renamed:
    if k not in ['intercept', 'gamma'] and beta_coeffs_renamed[k] != 0:
        if k in processed and processed[k] is not None:
            product = processed[k] * beta_coeffs_renamed[k]
            vector_sum += product
            print(f"  {k}: {processed[k]} * {beta_coeffs_renamed[k]} = {product}")
        else:
            print(f"  {k}: MISSING in processed params!")

print(f"\n  Total vector_sum: {vector_sum}")

import math
surv_estimate = 0.94255165
sum_product = beta_coeffs['intercept']
exponent = math.exp(vector_sum - sum_product)
mortality_risk = 1 - (surv_estimate ** exponent)

print(f"\n=== Step 7: Final calculation ===")
print(f"  surv_estimate: {surv_estimate}")
print(f"  sum_product (intercept): {sum_product}")
print(f"  exponent = exp({vector_sum} - {sum_product}) = {exponent}")
print(f"  mortality_risk = 1 - {surv_estimate}^{exponent} = {mortality_risk}")
print(f"  mortality_percent: {mortality_risk * 100:.2f}%")
