# Creating Medical Scores in Cadicalc

This comprehensive guide covers everything you need to know about creating new medical risk scores in the Cadicalc system.

## Table of Contents

1. [Overview](#overview)
2. [Score File Structure](#score-file-structure)
3. [Parser Grammar Reference](#parser-grammar-reference)
4. [Metadata Configuration](#metadata-configuration)
5. [Step-by-Step Tutorial](#step-by-step-tutorial)
6. [Available Functions](#available-functions)
7. [Real-World Examples](#real-world-examples)
8. [Best Practices](#best-practices)
9. [Common Patterns](#common-patterns)
10. [Troubleshooting](#troubleshooting)
11. [Testing Recommendations](#testing-recommendations)

---

## Overview

Cadicalc uses a custom Domain-Specific Language (DSL) to define medical risk scores. Each score is defined in a text file that contains:

- **Metadata**: Information about the score's name, range, type, and how to display results
- **Rules**: Logical expressions that calculate intermediate values and final scores

Scores are stored in `resources/data/scores/` with a `.txt` extension (e.g., `chads_vasc_rules.txt`).

### Key Concepts

- **Variables**: Named values that can be patient parameters or calculated results
- **Rules**: Expressions that assign values to variables (format: `variable_name: expression`)
- **Expressions**: Mathematical or logical operations combining variables, literals, and functions
- **Metadata**: Structured comments that control how scores are displayed

---

## Score File Structure

A typical score file has three main sections:

```rules
# ============================================================================
# SECTION 1: HEADER COMMENTS
# ============================================================================
# Score Name and Description
# Reference: [URL or citation]

# ============================================================================
# SECTION 2: METADATA BLOCK
# ============================================================================
# SCORE_METADATA:
# SCORE_NAME: Display Name
# RANGE: min-max
# TYPE: discrete | continuous | percentage | probability
# UNIT: points | percentage | years | risk_ratio | probability | none
# PERFORMANCE: lower_better | higher_better | neutral
# DESCRIPTION: General description
# OUTPUT_DESCRIPTION: What the output represents
# PRIMARY_OUTPUT: variable_name
# OUTPUT_LABEL: Human-readable label
# OUTPUT_UNIT: display unit
# OUTPUT_FORMAT: {value:.2f}
# GRADE_VARIABLES: var1, var2, var3

# ============================================================================
# SECTION 3: RULES
# ============================================================================
# Parameter validation rules
param_valid: param >= min_value and param <= max_value

# Calculation rules
intermediate_value: expression1
final_score: expression2

# Risk stratification rules
low_risk: final_score < 10
high_risk: final_score >= 10
```

---

## Parser Grammar Reference

### Literals

#### Numbers
```rules
# Integers
age: 65

# Decimals
bmi: 23.5

# Negative numbers
temp_diff: -2.5

# Scientific notation supported
large_value: 1.5e6
```

#### Numbers with SI Units
```rules
# Mass units (g = grams)
weight: 75 kg      # kilogram (k = 10³)
dose: 500 mg       # milligram (m = 10⁻³)
micro_dose: 100 ug # microgram (u or µ = 10⁻⁶)

# Volume units (L = liters)
volume: 1.5 L      # liter
blood: 500 mL      # milliliter

# Length units (m = meters)
height: 175 cm     # centimeter (c = 10⁻²)
distance: 5 km     # kilometer
```

**Supported SI Prefixes:**
- `n` = nano (10⁻⁹)
- `µ` or `u` = micro (10⁻⁶)
- `m` = milli (10⁻³)
- `d` = deci (10⁻¹)
- `a` = atto (10⁻¹⁸) [for specialized units]
- `h` = hecto (10²)
- `k` = kilo (10³)
- `M` = mega (10⁶)
- `G` = giga (10⁹)
- `T` = tera (10¹²)
- `E` = exa (10¹⁸)
- `Y` = yotta (10²⁴)

**Supported Base Units:**
- `g` = grams (mass)
- `L` = liters (volume)
- `m` = meters (length)

#### Time Units
```rules
# Direct time units
duration: 5 s      # seconds
wait_time: 30 min  # minutes
observation: 24 h  # hours
followup: 90 d     # days
age: 65 a          # years (annum)

# Prefixed seconds
millisec: 500 ms   # milliseconds (m = 10⁻³)
microsec: 100 us   # microseconds
```

**Supported Time Units:**
- `s` = seconds
- `min` = minutes
- `h` = hours
- `d` = days
- `a` = years (annum)

**Time unit conversions are automatic:**
```rules
# The parser converts to common base units automatically
time_in_hours: 2 h + 30 min  # Results in 2.5 h
```

#### Booleans
```rules
# True values
is_male: true
has_diabetes: True

# False values
is_smoker: false
prior_stroke: False

# Booleans can be used in arithmetic (true=1, false=0)
score: has_diabetes + is_smoker  # Results in 0, 1, or 2
```

### Identifiers (Variables)

```rules
# Simple identifiers
age: 65
weight: 75

# Dot notation (for nested parameters)
patient.age: 65
lab.glucose: 120
medication.aspirin: true

# Valid identifier rules:
# - Must start with letter or underscore
# - Can contain letters, numbers, underscores
# - Case-sensitive (age ≠ Age)
# - Can use dots for namespacing
```

### Operators

#### Arithmetic Operators
```rules
# Addition
total: value1 + value2

# Subtraction
difference: max_value - min_value

# Multiplication
bmi: weight * 703 / (height * height)

# Division
ratio: numerator / denominator

# Exponentiation (power)
squared: value ^ 2
age_squared: age * age  # Alternative

# Modulo (remainder)
remainder: value % 10
```

**Operator Precedence (highest to lowest):**
1. `^` (exponentiation)
2. Unary `-`, `+`, `not`, `~`, `!`
3. `*`, `/`, `%`
4. `+`, `-`
5. `<`, `>`, `<=`, `>=`, `==`
6. `and`, `&`
7. `or`, `|`

Use parentheses to override precedence:
```rules
result: (a + b) * c       # Add first, then multiply
result2: a + (b * c)      # Multiply first, then add (same as a + b * c)
```

#### Comparison Operators
```rules
# Less than
is_young: age < 50

# Greater than
is_elderly: age > 75

# Less than or equal
at_risk: score <= 10

# Greater than or equal
high_risk: score >= 20

# Equal to
is_normal: category == 1

# Not equal (using not and ==)
is_abnormal: not (category == 1)
```

#### Logical Operators
```rules
# AND (both must be true)
high_risk: age >= 65 and diabetes == true
high_risk_alt: age >= 65 & diabetes  # Alternative syntax

# OR (at least one must be true)
any_risk: diabetes == true or hypertension == true
any_risk_alt: diabetes | hypertension  # Alternative syntax

# NOT (negation)
is_healthy: not (diabetes or hypertension)
is_healthy_alt: ~(diabetes | hypertension)  # Alternative syntax

# Complex combinations
complex: (age >= 65 and diabetes) or (age >= 75)
```

#### Unary Operators
```rules
# Negation (numeric)
negative: -value
opposite: -1 * score

# Positive (explicit)
positive: +value

# Logical NOT
not_diabetic: not diabetes
not_diabetic_alt: ~diabetes
not_diabetic_alt2: !diabetes
```

### Parentheses and Grouping
```rules
# Clarify order of operations
result: (a + b) * (c - d)

# Nested parentheses
nested: ((a + b) * c) / (d - e)

# Logical grouping
condition: (age >= 65 and diabetes) or (age >= 75 and hypertension)
```

### Comments
```rules
# Single-line comments start with #
# They can appear anywhere and are ignored by the parser

age_score: age * 0.5  # This calculates age contribution

# Multi-line comments: just use multiple # lines
# Line 1 of comment
# Line 2 of comment
# Line 3 of comment
```

### Function Calls
```rules
# General syntax
result: function_name(arg1, arg2, arg3)

# Functions can be nested
nested: sqrt(abs(value))

# Functions can take expressions as arguments
complex: max(age * 2, height / 100)
```

---

## Metadata Configuration

Metadata is defined in header comments following the `SCORE_METADATA:` marker. Each field is specified as `# FIELD_NAME: value`.

### Required Metadata Fields

#### SCORE_NAME
The display name of the score.
```
# SCORE_NAME: CHA₂DS₂-VASc
```

#### RANGE
The minimum and maximum possible values for the score.
```
# RANGE: 0-9
# RANGE: 0-100
# RANGE: 0.0-1.0
```

#### TYPE
The type of score output.

**Options:**
- `discrete` - Integer values (e.g., 0, 1, 2, 3)
- `continuous` - Decimal values (e.g., 23.5, 45.7)
- `percentage` - Values from 0-100 representing percentages
- `probability` - Values from 0-1 representing probabilities

```
# TYPE: discrete
```

#### UNIT
The unit of measurement for the score.

**Options:**
- `points` - Point-based scoring system
- `percentage` - Percentage value (0-100%)
- `years` - Time in years
- `risk_ratio` - Relative risk ratio
- `probability` - Probability value (0-1)
- `none` - No unit

```
# UNIT: points
```

#### PERFORMANCE
Indicates whether higher or lower scores are better.

**Options:**
- `lower_better` - Lower scores indicate better outcomes (most risk scores)
- `higher_better` - Higher scores indicate better outcomes
- `neutral` - No inherent good/bad direction

```
# PERFORMANCE: lower_better
```

### Optional Metadata Fields

#### DESCRIPTION
General description of what the score calculates.
```
# DESCRIPTION: Stroke risk assessment in atrial fibrillation
```

#### OUTPUT_DESCRIPTION
Detailed description of what the output value represents.
```
# OUTPUT_DESCRIPTION: Total risk score from 0 to 9 points, with higher scores indicating higher stroke risk
```

#### PRIMARY_OUTPUT
The main variable to display as the score result.
```
# PRIMARY_OUTPUT: total_score
```

This tells the system which calculated variable should be shown as the primary output.

#### OUTPUT_LABEL
Human-readable label for the primary output.
```
# OUTPUT_LABEL: CHA₂DS₂-VASc Score
```

#### OUTPUT_UNIT
Display unit for the output (can differ from UNIT).
```
# OUTPUT_UNIT: points
# OUTPUT_UNIT: %
# OUTPUT_UNIT: years
```

#### OUTPUT_FORMAT
Python format string for displaying the output value.

**Examples:**
```
# OUTPUT_FORMAT: {value:.0f}        # Integer (e.g., "5")
# OUTPUT_FORMAT: {value:.1f}        # One decimal (e.g., "5.2")
# OUTPUT_FORMAT: {value:.2f}        # Two decimals (e.g., "5.23")
# OUTPUT_FORMAT: {value:.2f}%       # Percentage (e.g., "23.45%")
# OUTPUT_FORMAT: {value:.1f} points # With unit (e.g., "5.0 points")
```

#### GRADE_VARIABLES
Comma-separated list of variables that represent risk categories or grades.
```
# GRADE_VARIABLES: low_risk, moderate_risk, high_risk
# GRADE_VARIABLES: low_risk, intermediate_risk, high_risk, very_high_risk
```

These variables should be defined in the rules section and evaluate to boolean values indicating which category applies.

### Complete Metadata Example

```rules
# SCORE_METADATA:
# SCORE_NAME: CHA₂DS₂-VASc
# RANGE: 0-9
# TYPE: discrete
# UNIT: points
# PERFORMANCE: lower_better
# DESCRIPTION: Stroke risk assessment in atrial fibrillation
# OUTPUT_DESCRIPTION: Total risk score from 0 to 9 points, with higher scores indicating higher stroke risk
# PRIMARY_OUTPUT: total_score
# OUTPUT_LABEL: CHA₂DS₂-VASc Score
# OUTPUT_UNIT: points
# OUTPUT_FORMAT: {value:.0f}
# GRADE_VARIABLES: low_risk, intermediate_risk, high_risk
```

---

## Step-by-Step Tutorial

Let's create a simple cardiovascular risk score from scratch.

### Example: Simple Hypertension Risk Score

This score assesses hypertension risk based on age, BMI, and family history.

**Step 1: Create the file**

Create `resources/data/scores/hypertension_risk_rules.txt`

**Step 2: Add header comments**

```rules
# Simple Hypertension Risk Score
# A basic risk assessment for hypertension likelihood
# This is a demonstration score for educational purposes
```

**Step 3: Define metadata**

```rules
# SCORE_METADATA:
# SCORE_NAME: Hypertension Risk Score
# RANGE: 0-10
# TYPE: discrete
# UNIT: points
# PERFORMANCE: lower_better
# DESCRIPTION: Simple hypertension risk assessment
# OUTPUT_DESCRIPTION: Risk score from 0-10 points for developing hypertension
# PRIMARY_OUTPUT: total_risk_score
# OUTPUT_LABEL: Hypertension Risk
# OUTPUT_UNIT: points
# OUTPUT_FORMAT: {value:.0f}
# GRADE_VARIABLES: low_risk, moderate_risk, high_risk
```

**Step 4: Define validation rules**

```rules
# ============================================================================
# PARAMETER VALIDATION
# ============================================================================
# Ensure input parameters are within reasonable ranges

age_valid: age >= 18 and age <= 120
bmi_valid: bmi >= 10 and bmi <= 60
family_history_valid: family_history == 0 or family_history == 1
current_smoker_valid: current_smoker == 0 or current_smoker == 1
```

**Step 5: Create scoring rules**

```rules
# ============================================================================
# RISK FACTOR SCORING
# ============================================================================
# Calculate points for each risk factor

# Age scoring (0-3 points)
# 18-39: 0 points, 40-59: 1 point, 60-74: 2 points, 75+: 3 points
age_under_40: age < 40
age_40_to_59: age >= 40 and age < 60
age_60_to_74: age >= 60 and age < 75
age_75_plus: age >= 75

age_score: (age_40_to_59 * 1) + (age_60_to_74 * 2) + (age_75_plus * 3)

# BMI scoring (0-3 points)
# <25: 0 points, 25-29.9: 1 point, 30-34.9: 2 points, 35+: 3 points
bmi_normal: bmi < 25
bmi_overweight: bmi >= 25 and bmi < 30
bmi_obese: bmi >= 30 and bmi < 35
bmi_very_obese: bmi >= 35

bmi_score: (bmi_overweight * 1) + (bmi_obese * 2) + (bmi_very_obese * 3)

# Family history (0-2 points)
family_history_score: family_history * 2

# Smoking status (0-2 points)
smoking_score: current_smoker * 2
```

**Step 6: Calculate total score**

```rules
# ============================================================================
# TOTAL SCORE CALCULATION
# ============================================================================
total_risk_score: age_score + bmi_score + family_history_score + smoking_score

# Ensure score is within valid range
score_valid: total_risk_score >= 0 and total_risk_score <= 10
```

**Step 7: Define risk categories**

```rules
# ============================================================================
# RISK STRATIFICATION
# ============================================================================
low_risk: total_risk_score >= 0 and total_risk_score <= 3
moderate_risk: total_risk_score >= 4 and total_risk_score <= 6
high_risk: total_risk_score >= 7
```

**Complete File:**

```rules
# Simple Hypertension Risk Score
# A basic risk assessment for hypertension likelihood
# This is a demonstration score for educational purposes

# SCORE_METADATA:
# SCORE_NAME: Hypertension Risk Score
# RANGE: 0-10
# TYPE: discrete
# UNIT: points
# PERFORMANCE: lower_better
# DESCRIPTION: Simple hypertension risk assessment
# OUTPUT_DESCRIPTION: Risk score from 0-10 points for developing hypertension
# PRIMARY_OUTPUT: total_risk_score
# OUTPUT_LABEL: Hypertension Risk
# OUTPUT_UNIT: points
# OUTPUT_FORMAT: {value:.0f}
# GRADE_VARIABLES: low_risk, moderate_risk, high_risk

# ============================================================================
# PARAMETER VALIDATION
# ============================================================================
age_valid: age >= 18 and age <= 120
bmi_valid: bmi >= 10 and bmi <= 60
family_history_valid: family_history == 0 or family_history == 1
current_smoker_valid: current_smoker == 0 or current_smoker == 1

# ============================================================================
# RISK FACTOR SCORING
# ============================================================================
# Age scoring (0-3 points)
age_under_40: age < 40
age_40_to_59: age >= 40 and age < 60
age_60_to_74: age >= 60 and age < 75
age_75_plus: age >= 75
age_score: (age_40_to_59 * 1) + (age_60_to_74 * 2) + (age_75_plus * 3)

# BMI scoring (0-3 points)
bmi_normal: bmi < 25
bmi_overweight: bmi >= 25 and bmi < 30
bmi_obese: bmi >= 30 and bmi < 35
bmi_very_obese: bmi >= 35
bmi_score: (bmi_overweight * 1) + (bmi_obese * 2) + (bmi_very_obese * 3)

# Family history (0-2 points)
family_history_score: family_history * 2

# Smoking status (0-2 points)
smoking_score: current_smoker * 2

# ============================================================================
# TOTAL SCORE CALCULATION
# ============================================================================
total_risk_score: age_score + bmi_score + family_history_score + smoking_score
score_valid: total_risk_score >= 0 and total_risk_score <= 10

# ============================================================================
# RISK STRATIFICATION
# ============================================================================
low_risk: total_risk_score >= 0 and total_risk_score <= 3
moderate_risk: total_risk_score >= 4 and total_risk_score <= 6
high_risk: total_risk_score >= 7
```

---

## Available Functions

Cadicalc provides built-in functions for common mathematical operations.

### Vector Functions

#### sum()
Calculate the sum of all arguments.
```rules
# Sum of multiple values
total: sum(value1, value2, value3)

# Sum of all elements in a list
total_vector: sum(1, 2, 3, 4, 5)

# Can mix individual values and calculations
combined: sum(age, bmi * 2, score + 10)
```

#### mean()
Calculate the mean (average) of all arguments.
```rules
# Average of multiple values
average: mean(value1, value2, value3)

# Mean of measurements
avg_bp: mean(systolic1, systolic2, systolic3)
```

#### max()
Find the maximum value among arguments.
```rules
# Maximum of two values
highest: max(value1, value2)

# Maximum of multiple values
peak: max(reading1, reading2, reading3, reading4)

# Useful for clamping to minimum
clamped: max(value, 0)  # Ensures result is at least 0
```

#### min()
Find the minimum value among arguments.
```rules
# Minimum of two values
lowest: min(value1, value2)

# Minimum of multiple values
trough: min(reading1, reading2, reading3, reading4)

# Useful for clamping to maximum
clamped: min(value, 100)  # Ensures result is at most 100
```

#### dot()
Calculate the dot product of two vectors.
```rules
# Dot product of two vectors
# If using beta coefficients with parameters
weighted_sum: dot(
    [age, bmi, systolic_bp],
    [0.05, 0.02, 0.01]
)
```
**Note:** This is primarily used in complex calculations with coefficient arrays.

#### multiply()
Element-wise multiplication of vectors.
```rules
# Multiply corresponding elements
result: multiply([1, 2, 3], [4, 5, 6])  # Results in [4, 10, 18]
```

#### length()
Get the length of a vector.
```rules
# Number of elements
count: length([1, 2, 3, 4, 5])  # Returns 5
```

### Scalar Functions

#### abs()
Calculate the absolute value.
```rules
# Absolute value
magnitude: abs(-5)  # Returns 5
positive: abs(value)

# Useful for distance calculations
difference: abs(measured - expected)
```

#### round()
Round to the nearest integer or specified decimal places.
```rules
# Round to nearest integer
rounded: round(3.7)  # Returns 4

# Round to specific decimal places
precise: round(3.14159, 2)  # Returns 3.14
display: round(percentage, 1)  # One decimal place
```

#### exp()
Calculate e raised to the power of x (exponential function).
```rules
# Exponential
exponential: exp(1)  # Returns e ≈ 2.718
growth: exp(rate * time)

# Common in survival/risk calculations
risk_factor: exp(linear_predictor)
```

#### log()
Calculate the natural logarithm (base e).
```rules
# Natural logarithm
ln_value: log(10)  # Returns ≈ 2.303

# Transform biomarkers (common in BCN-Bio score)
log_ntprobnp: log(max(ntprobnp, 1))  # Use max to avoid log(0)
log_duration: log(max(duration, 1))
```

**Important:** `log()` requires positive arguments. Use `max(value, 1)` to avoid errors with zero or negative values.

#### pow()
Raise a base to an exponent.
```rules
# Power function
squared: pow(value, 2)
cubed: pow(value, 3)

# Alternative to ^ operator
result: pow(base, exponent)
alternative: base ^ exponent  # Same result

# Fractional exponents (roots)
square_root: pow(value, 0.5)
cube_root: pow(value, 0.333333)
```

#### sqrt()
Calculate the square root.
```rules
# Square root
root: sqrt(16)  # Returns 4
std_dev: sqrt(variance)

# Useful for geometric calculations
distance: sqrt(pow(x2 - x1, 2) + pow(y2 - y1, 2))
```

**Important:** `sqrt()` requires non-negative arguments.

### Function Composition

Functions can be nested and combined:

```rules
# Nested functions
result: sqrt(abs(value))  # Take square root of absolute value

# Complex calculations
standardized: round(abs(value - mean) / std_dev, 2)

# Transformations common in medical scores
transformed: exp(log(max(biomarker, 1)) * coefficient)

# Clamping to range
clamped: min(max(value, 0), 100)  # Ensures 0 <= value <= 100
```

---

## Real-World Examples

### Example 1: CHA₂DS₂-VASc Score

A discrete point-based score for stroke risk in atrial fibrillation.

**Key Features:**
- Simple point accumulation
- Boolean risk factors
- Age categories
- Clear risk stratification

**Excerpt:**
```rules
# Individual risk factor scoring rules
chf_score: congestive_heart_failure
hypertension_score: arterial_hypertension
age_75_plus_score: age >= 75
diabetes_score: diabetes_mellitus
stroke_score: stroke * 2  # Worth 2 points
vascular_disease_score: vascular_disease
age_65_to_74_score: age >= 65 and age < 75
female_score: sex == 1

# Total score
total_score: chf_score + hypertension_score + age_75_plus_score + 
             diabetes_score + stroke_score + vascular_disease_score + 
             age_65_to_74_score + female_score

# Risk categories
low_risk: total_score == 0
intermediate_risk: total_score == 1
high_risk: total_score >= 2
```

**Lessons:**
- Use descriptive variable names for each component
- Multiply boolean values to give different weights (stroke * 2)
- Boolean arithmetic: true = 1, false = 0
- Simple addition for total score
- Clear category definitions

### Example 2: SMART Score

A continuous percentage score for cardiovascular events.

**Key Features:**
- Multiple continuous parameters
- Linear predictor model
- Exponential transformations
- Percentage output

**Excerpt:**
```rules
# Individual components (linear model)
age_linear_component: age * (-0.0850)
age_squared_component: (age * age) * 0.00105
male_component: male * 0.156
smoking_component: smoking * 0.262
systolic_bp_component: systolic_bp * 0.00429
diabetes_component: diabetes_mellitus * 0.223

# Sum all components
linear_predictor_A: age_linear_component + age_squared_component + 
                    male_component + smoking_component + 
                    systolic_bp_component + diabetes_component

# Risk calculation (simplified)
base_risk_factor: linear_predictor_A + 2.099
final_risk_score: base_risk_factor * 10

# Risk stratification
low_risk: final_risk_score < 10
moderate_risk: final_risk_score >= 10 and final_risk_score < 20
high_risk: final_risk_score >= 20
```

**Lessons:**
- Break complex formulas into components
- Use meaningful intermediate variables
- Linear predictors: weighted sum of parameters
- Beta coefficients from statistical models
- Apply transformations at the end

### Example 3: BCN Bio-HF Score (Simplified)

A complex score with logarithmic transformations and multiple biomarkers.

**Key Features:**
- Logarithmic transformations
- Multiple optional biomarkers
- Model selection based on available data
- Extended calculations

**Excerpt:**
```rules
# Preprocessing transformations
nyha_binary: nyha >= 3  # Convert NYHA class to binary
lvef_binary: lvef >= 45  # LVEF threshold

# Logarithmic transformations
# Use max() to avoid log(0) errors
log_hf_duration: log(max(hf_duration, 1))
log_ntprobnp: log(max(ntprobnp, 1))

# Model applicability rules
model_1_applicable: true  # Clinical only
model_2_applicable: ntprobnp > 0  # Clinical + NT-proBNP
model_3_applicable: hs_ctnt > 0   # Clinical + hs-cTnT

# Vector sum of parameters with coefficients
vector_sum: sum(
    age * beta_age,
    female * beta_female,
    nyha_binary * beta_nyha,
    lvef_binary * beta_lvef,
    log_hf_duration * beta_log_hf_duration
)

# Risk calculation
exponent_value: exp(vector_sum - sum_product)
survival_probability: pow(surv_estimate, exponent_value)
risk: 1 - survival_probability
score: risk * 100

# Risk categories
low_risk: score < 10
intermediate_risk: score >= 10 and score < 30
high_risk: score >= 30 and score < 50
very_high_risk: score >= 50
```

**Lessons:**
- Use `max(value, 1)` before `log()` to handle zero values
- Binary transformations for categorical variables
- `sum()` function for vector operations
- Exponential and power functions for survival models
- Scale final result appropriately (× 100 for percentage)

---

## Best Practices

### 1. Structure and Organization

**Use clear sections:**
```rules
# ============================================================================
# SECTION NAME
# ============================================================================
```

**Group related rules:**
```rules
# Age-related scoring
age_component_1: age * coefficient_1
age_component_2: age * coefficient_2
age_total: age_component_1 + age_component_2
```

**Order rules logically:**
1. Parameter validation
2. Preprocessing/transformations
3. Component calculations
4. Aggregation
5. Final score
6. Risk categories

### 2. Naming Conventions

**Use descriptive names:**
```rules
# Good
age_75_plus_score: age >= 75

# Bad
x: age >= 75
```

**Follow consistent patterns:**
```rules
# For scores/points
chf_score: congestive_heart_failure
diabetes_score: diabetes_mellitus

# For validation
age_valid: age >= 0 and age <= 120
bmi_valid: bmi > 0

# For categories
low_risk: score < 10
moderate_risk: score >= 10 and score < 20
high_risk: score >= 20
```

**Use clear prefixes/suffixes:**
- `*_score` - Component scores
- `*_valid` - Validation rules
- `*_component` - Calculation components
- `*_risk` - Risk categories
- `*_binary` - Binary transformations
- `log_*` - Logarithmic transformations

### 3. Comments and Documentation

**Add reference information:**
```rules
# Score Name
# Reference: https://doi.org/10.1234/reference
# Published: Journal Name, Year
```

**Explain complex formulas:**
```rules
# Calculate BMI using imperial units (weight in lbs, height in inches)
# Formula: (weight / height²) × 703
bmi: (weight / (height * height)) * 703
```

**Document thresholds:**
```rules
# Age categories from original paper:
# Category 1: 18-39 years (0 points)
# Category 2: 40-59 years (1 point)
# Category 3: 60-74 years (2 points)
# Category 4: 75+ years (3 points)
```

### 4. Validation Rules

**Always validate inputs:**
```rules
age_valid: age >= 18 and age <= 120
weight_valid: weight > 0 and weight < 300
```

**Validate boolean parameters:**
```rules
sex_valid: sex == 0 or sex == 1
diabetes_valid: diabetes == 0 or diabetes == 1
```

**Validate ranges for biomarkers:**
```rules
glucose_valid: glucose >= 50 and glucose <= 500
cholesterol_valid: cholesterol > 0 and cholesterol < 500
```

### 5. Handling Edge Cases

**Avoid division by zero:**
```rules
# Bad
ratio: numerator / denominator

# Good - using max() to prevent zero
ratio: numerator / max(denominator, 1)
```

**Avoid log of zero or negative:**
```rules
# Bad
log_value: log(biomarker)

# Good - clamp to positive value
log_value: log(max(biomarker, 1))
```

**Handle missing optional parameters:**
```rules
# Check if parameter is available
has_biomarker: biomarker > 0

# Conditional calculation
biomarker_component: has_biomarker * (biomarker * coefficient)
```

### 6. Intermediate Variables

**Break complex calculations into steps:**
```rules
# Bad - hard to read and debug
final: ((a + b) * c / (d - e)) ^ 2 + (f * g - h)

# Good - clear intermediate steps
sum_ab: a + b
diff_de: d - e
ratio: sum_ab * c / diff_de
squared: ratio ^ 2
product: f * g - h
final: squared + product
```

### 7. Boolean Arithmetic

**Leverage boolean-to-number conversion:**
```rules
# Booleans are 0 (false) or 1 (true)
# Simple accumulation
total_points: risk_factor_1 + risk_factor_2 + risk_factor_3

# Conditional scoring
diabetes_points: diabetes * 2  # 2 points if true, 0 if false

# Weighted combinations
score: (age >= 65) * 1 + (age >= 75) * 1 + diabetes * 2
```

### 8. Performance Optimization

**Avoid redundant calculations:**
```rules
# Bad - calculates age >= 65 twice
score1: (age >= 65) * 1
score2: (age >= 65) * 2

# Good - calculate once
age_65_plus: age >= 65
score1: age_65_plus * 1
score2: age_65_plus * 2
```

**Minimize function calls:**
```rules
# Bad - calls log() twice
component1: log(max(value, 1)) * coef1
component2: log(max(value, 1)) * coef2

# Good - calculate once
log_value: log(max(value, 1))
component1: log_value * coef1
component2: log_value * coef2
```

### 9. Metadata Best Practices

**Always provide complete metadata:**
- Include all required fields
- Add descriptive OUTPUT_DESCRIPTION
- Specify PRIMARY_OUTPUT
- List all GRADE_VARIABLES

**Use appropriate formatting:**
```rules
# For integer scores
# OUTPUT_FORMAT: {value:.0f}

# For percentages
# OUTPUT_FORMAT: {value:.1f}%

# For probabilities
# OUTPUT_FORMAT: {value:.3f}
```

**Match TYPE to actual output:**
```rules
# Discrete (0, 1, 2, 3...)
# TYPE: discrete
# OUTPUT_FORMAT: {value:.0f}

# Continuous percentage
# TYPE: percentage
# OUTPUT_FORMAT: {value:.1f}%
```

### 10. Testing During Development

**Create simple test cases:**
```rules
# Add temporary test rules to verify logic
# Remove before finalizing

# Test: minimum score
test_min: total_score >= 0

# Test: maximum score
test_max: total_score <= max_value

# Test: risk categories are mutually exclusive
test_categories: low_risk + moderate_risk + high_risk == 1
```

---

## Common Patterns

### Pattern 1: Age Category Scoring

```rules
# Define age ranges
age_18_to_49: age >= 18 and age < 50
age_50_to_64: age >= 50 and age < 65
age_65_to_74: age >= 65 and age < 75
age_75_plus: age >= 75

# Assign points to each category
age_score: (age_50_to_64 * 1) + (age_65_to_74 * 2) + (age_75_plus * 3)
```

### Pattern 2: BMI Categories

```rules
# WHO BMI classifications
bmi_underweight: bmi < 18.5
bmi_normal: bmi >= 18.5 and bmi < 25
bmi_overweight: bmi >= 25 and bmi < 30
bmi_obese_1: bmi >= 30 and bmi < 35
bmi_obese_2: bmi >= 35 and bmi < 40
bmi_obese_3: bmi >= 40

# Risk scoring based on BMI
bmi_risk_score: (bmi_overweight * 1) + (bmi_obese_1 * 2) + 
                (bmi_obese_2 * 3) + (bmi_obese_3 * 4)
```

### Pattern 3: Linear Predictor Model

```rules
# Individual beta coefficients from statistical model
component_1: parameter_1 * beta_1
component_2: parameter_2 * beta_2
component_3: parameter_3 * beta_3

# Sum all components
linear_predictor: component_1 + component_2 + component_3

# Apply transformation
risk_score: exp(linear_predictor) * 100
```

### Pattern 4: Survival Model

```rules
# Calculate linear predictor
vector_sum: sum(
    age * beta_age,
    sex * beta_sex,
    biomarker * beta_biomarker
)

# Survival calculation
# Formula: risk = 1 - S₀^exp(LP - offset)
exponent: exp(vector_sum - baseline_offset)
survival: pow(baseline_survival, exponent)
risk: 1 - survival
risk_percentage: risk * 100
```

### Pattern 5: Risk Stratification

```rules
# Three-tier risk categorization
low_risk: score >= 0 and score < threshold_low
moderate_risk: score >= threshold_low and score < threshold_high
high_risk: score >= threshold_high

# Four-tier risk categorization
low_risk: score < 10
intermediate_risk: score >= 10 and score < 20
high_risk: score >= 20 and score < 30
very_high_risk: score >= 30

# Percentile-based categories
low_risk: score < percentile_33
moderate_risk: score >= percentile_33 and score < percentile_66
high_risk: score >= percentile_66
```

### Pattern 6: Conditional Components

```rules
# Only include biomarker if available
has_biomarker: biomarker > 0
biomarker_log: log(max(biomarker, 1))
biomarker_component: has_biomarker * (biomarker_log * coefficient)

# Total includes conditional component
total: base_score + biomarker_component
```

### Pattern 7: Threshold-Based Binary Features

```rules
# Convert continuous to binary based on threshold
elevated_bp: systolic_bp >= 140
high_cholesterol: total_cholesterol >= 200
low_hdl: hdl_cholesterol < 40

# Use in scoring
hypertension_score: elevated_bp * 2
lipid_score: high_cholesterol + low_hdl
```

### Pattern 8: Weighted Sum with Coefficients

```rules
# Define coefficients (from research paper)
beta_age: 0.05
beta_sex: 0.3
beta_bmi: 0.02
beta_smoking: 0.5

# Calculate weighted sum using sum()
risk_score: sum(
    age * beta_age,
    sex * beta_sex,
    bmi * beta_bmi,
    smoking * beta_smoking
)
```

### Pattern 9: Clamping Values

```rules
# Clamp to minimum value (e.g., prevent negative)
clamped_min: max(value, 0)

# Clamp to maximum value
clamped_max: min(value, 100)

# Clamp to range [0, 100]
clamped_range: min(max(value, 0), 100)
```

### Pattern 10: Logarithmic Transformations

```rules
# Common for biomarkers with skewed distributions
# Always protect against log(0) or log(negative)

# Method 1: Use max()
log_ntprobnp: log(max(ntprobnp, 1))

# Method 2: Conditional calculation
has_ntprobnp: ntprobnp > 0
log_ntprobnp: has_ntprobnp * log(ntprobnp)

# Squared log term (e.g., for hs-cTnT in BCN-Bio)
log_hsctnt: log(max(hs_ctnt, 1))
sqr_log_hsctnt: pow(log_hsctnt, 2)
```

---

## Troubleshooting

### Issue 1: Parser Syntax Errors

**Problem:** Score file doesn't parse or throws syntax errors.

**Solutions:**
```rules
# Make sure variable names are valid
# Bad: 2nd_value (starts with number)
# Good: value_2 or second_value

# Check operator spelling
# Bad: age => 65 (wrong operator)
# Good: age >= 65

# Ensure colons after variable names
# Bad: total_score = value1 + value2
# Good: total_score: value1 + value2

# Match parentheses
# Bad: result: (a + b * (c - d)
# Good: result: (a + b) * (c - d)
```

### Issue 2: Function Not Found

**Problem:** `Unknown function: function_name`

**Solution:**
Check available functions:
- `sum`, `mean`, `max`, `min`, `dot`, `multiply`, `length`
- `abs`, `round`, `exp`, `log`, `pow`, `sqrt`

```rules
# Bad: ln(value) - not available
# Good: log(value) - natural logarithm

# Bad: average(v1, v2, v3)
# Good: mean(v1, v2, v3)

# Bad: square(value)
# Good: pow(value, 2) or value ^ 2
```

### Issue 3: Division by Zero

**Problem:** Runtime error when dividing by zero.

**Solution:**
```rules
# Protect denominator
ratio: numerator / max(denominator, 1)

# Or use conditional
has_denominator: denominator > 0
ratio: has_denominator * (numerator / denominator)
```

### Issue 4: Log of Zero or Negative

**Problem:** `log() requires positive argument`

**Solution:**
```rules
# Always use max() or conditional
log_value: log(max(parameter, 1))

# Or check first
has_value: parameter > 0
log_value: has_value * log(parameter)
```

### Issue 5: Score Out of Range

**Problem:** Calculated score exceeds expected RANGE.

**Solutions:**
```rules
# Debug: Add validation rule
score_in_range: total_score >= min_value and total_score <= max_value

# Clamp score to range
total_score_raw: sum_of_components
total_score: min(max(total_score_raw, 0), 10)
```

### Issue 6: Missing Parameters

**Problem:** Required parameter not provided, score returns False or 0.

**Solution:**
The parser returns `Boolean(False)` when parameters are missing. To handle this:

```rules
# Add parameter validation at the start
all_params_present: age > 0 and bmi > 0 and sex >= 0

# Use in calculations
total_score: all_params_present * calculated_score
```

### Issue 7: Incorrect Risk Categories

**Problem:** Multiple risk categories are true, or none are true.

**Solutions:**
```rules
# Ensure mutually exclusive categories
low_risk: score < 10
moderate_risk: score >= 10 and score < 20
high_risk: score >= 20

# Test mutual exclusivity (should equal 1)
category_check: low_risk + moderate_risk + high_risk

# Make sure ranges are contiguous
# Bad: low (0-5), high (10+) - missing 6-9
# Good: low (0-5), moderate (6-9), high (10+)
```

### Issue 8: Boolean Logic Errors

**Problem:** Conditions not evaluating as expected.

**Solutions:**
```rules
# Use parentheses for clarity
# Bad: age >= 65 and diabetes or smoking
# Unclear: (age >= 65 and diabetes) or smoking?
#       or: age >= 65 and (diabetes or smoking)?

# Good: explicit grouping
risk1: (age >= 65 and diabetes) or smoking
risk2: age >= 65 and (diabetes or smoking)

# Check operator precedence
# AND (&) binds tighter than OR (|)
complex: a or b and c  # Equivalent to: a or (b and c)
explicit: a or (b and c)  # Better
```

### Issue 9: Metadata Not Recognized

**Problem:** Metadata fields not being read correctly.

**Solutions:**
```rules
# Ensure SCORE_METADATA: marker is present
# SCORE_METADATA:

# Check spelling of field names (case-sensitive)
# Bad: # score_name: My Score
# Good: # SCORE_NAME: My Score

# Ensure proper format (field_name: value)
# Bad: # SCORE_NAME - My Score
# Good: # SCORE_NAME: My Score

# Make sure fields are in comment lines
# Bad: SCORE_NAME: My Score
# Good: # SCORE_NAME: My Score
```

### Issue 10: Performance Issues

**Problem:** Score calculation is slow.

**Solutions:**
```rules
# Avoid redundant calculations
# Bad:
score1: (age * age) * coef1
score2: (age * age) * coef2

# Good:
age_squared: age * age
score1: age_squared * coef1
score2: age_squared * coef2

# Simplify complex expressions
# Bad:
result: ((a + b) * (c + d)) / ((a + b) + (c + d))

# Good:
sum_ab: a + b
sum_cd: c + d
product: sum_ab * sum_cd
sum_all: sum_ab + sum_cd
result: product / sum_all
```

---

## Testing Recommendations

### 1. Unit Testing

Create test cases that verify score calculations:

```python
# Example test structure (pytest)
def test_hypertension_risk_low():
    """Test low risk scenario."""
    parameters = {
        'age': 30,
        'bmi': 22,
        'family_history': 0,
        'current_smoker': 0
    }
    result = calculate_score('hypertension_risk', parameters)
    assert result['total_risk_score'] == 0
    assert result['low_risk'] == True

def test_hypertension_risk_high():
    """Test high risk scenario."""
    parameters = {
        'age': 80,        # 3 points
        'bmi': 36,        # 3 points
        'family_history': 1,  # 2 points
        'current_smoker': 1   # 2 points
    }
    result = calculate_score('hypertension_risk', parameters)
    assert result['total_risk_score'] == 10
    assert result['high_risk'] == True
```

### 2. Edge Case Testing

Test boundary conditions:

```python
def test_boundary_cases():
    """Test edge cases and boundaries."""
    # Minimum values
    test_min = {'age': 18, 'bmi': 10, 'family_history': 0, 'current_smoker': 0}
    
    # Maximum values
    test_max = {'age': 120, 'bmi': 60, 'family_history': 1, 'current_smoker': 1}
    
    # Threshold boundaries
    test_threshold = {'age': 40, 'bmi': 25, 'family_history': 0, 'current_smoker': 0}
```

### 3. Validation Testing

Test parameter validation:

```python
def test_parameter_validation():
    """Test that validation rules work correctly."""
    # Invalid age
    invalid = {'age': -5, 'bmi': 25, 'family_history': 0, 'current_smoker': 0}
    result = calculate_score('hypertension_risk', invalid)
    assert result['age_valid'] == False
```

### 4. Regression Testing

Compare with reference implementations:

```python
def test_against_reference():
    """Test against published examples or reference calculator."""
    # Example from paper
    reference_case = {
        'age': 65,
        'bmi': 28,
        'family_history': 1,
        'current_smoker': 0
    }
    result = calculate_score('hypertension_risk', reference_case)
    
    # Expected value from paper/reference
    expected_score = 5
    assert result['total_risk_score'] == expected_score
```

### 5. Manual Testing

Use the Cadicalc GUI or command-line interface:

```bash
# Test with sample patient data
python -m cadicalc --score hypertension_risk --patient sample_patient.toml
```

Create test patient files:

```toml
# test_patient_low_risk.toml
age = 30
bmi = 22
family_history = 0
current_smoker = 0

# test_patient_high_risk.toml
age = 80
bmi = 36
family_history = 1
current_smoker = 1
```

### 6. Validation Against Published Data

If the score is from a published paper:

1. **Extract test cases** from the paper (often in supplementary materials)
2. **Reproduce results** using those test cases
3. **Compare outputs** to ensure accuracy
4. **Document differences** if any

Example:
```rules
# Reference case from paper (Table 2, Patient ID: 1234)
# Input: age=65, male=1, diabetes=1, smoking=1, ...
# Expected output: risk_score = 23.5%
# 
# Our calculation: 23.5% ✓ (matches)
```

### 7. Testing Checklist

Before finalizing a score:

- [ ] All required metadata fields present
- [ ] PRIMARY_OUTPUT specified
- [ ] GRADE_VARIABLES defined
- [ ] Parameter validation rules added
- [ ] Edge cases handled (zero, negative, missing)
- [ ] Logarithms protected with max()
- [ ] Divisions protected from zero
- [ ] All risk categories mutually exclusive
- [ ] Score range matches RANGE metadata
- [ ] Tested with minimum input values
- [ ] Tested with maximum input values
- [ ] Tested with typical values
- [ ] Tested against reference cases
- [ ] Comments explain complex logic
- [ ] File follows naming convention (`*_rules.txt`)
- [ ] File saved in `resources/data/scores/`

---

## Additional Resources

### Documentation

- **Parser Grammar Diagrams**: See `docs/` folder for railroad diagrams
  - `atom_railroad.html` - Basic literals and atoms
  - `binary_operators_railroad.html` - Arithmetic operators
  - `boolean_operator_railroad.html` - Logical operators

- **Function Registry**: See `cadicalc/parsers/function_registry.py` for all available functions

### Example Scores

Study these complete examples in `resources/data/scores/`:

- `chads_vasc_rules.txt` - Simple discrete point system
- `smart_rules.txt` - Continuous percentage risk score
- `bcn_bio_v3_rules.txt` - Complex survival model with biomarkers
- `has_bled_rules.txt` - Another discrete scoring example

### Related Files

- `cadicalc/score/core.py` - Score loading and evaluation
- `cadicalc/parsers/parser_definitions.py` - Parser data structures
- `cadicalc/parsers/rules.py` - Rule parsing logic

### Getting Help

1. **Check existing scores** for similar patterns
2. **Review parser definitions** for supported features
3. **Test incrementally** - build rules step by step
4. **Use debug output** to see intermediate values
5. **Validate syntax** before running full calculations

---

## Summary

Creating a medical score in Cadicalc involves:

1. **Planning**: Understand the score formula and required parameters
2. **Metadata**: Define score properties and output format
3. **Validation**: Add parameter validation rules
4. **Calculation**: Break down the formula into logical steps
5. **Stratification**: Define risk categories
6. **Testing**: Verify with test cases and edge cases
7. **Documentation**: Add clear comments and references

**Key Principles:**

- Start simple, add complexity gradually
- Use descriptive variable names
- Break complex calculations into steps
- Validate inputs and handle edge cases
- Test thoroughly against reference data
- Document formulas and sources

With this guide, you should be able to create new medical risk scores that integrate seamlessly into the Cadicalc system. Remember to follow the patterns demonstrated in existing scores and test your implementation thoroughly.

**Happy score building!** 🏥📊
