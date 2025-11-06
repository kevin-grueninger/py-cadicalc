//! BCN Bio-HF score validation tests - equivalent to test_bcn_bio_validation.py
//!
//! These tests verify that the parser and evaluator correctly handle
//! the BCN Bio-HF Calculator V2 rules and validation logic.

use rs_parser::*;
use std::collections::HashMap;

/// Helper function to create a standard BCN Bio patient context
fn create_bcn_bio_context() -> Context {
    let mut context = Context::new();
    
    // Demographics
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("gender_f".to_string(), Value::Number(Number { value: 0.0, unit: None }));
    
    // Clinical parameters
    context.insert("nyha".to_string(), Value::Number(Number { value: 3.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    context.insert("sodium".to_string(), Value::Number(Number { value: 138.0, unit: None }));
    context.insert("egfr".to_string(), Value::Number(Number { value: 45.0, unit: None }));
    context.insert("hemoglobin".to_string(), Value::Number(Number { value: 12.5, unit: None }));
    
    // Medications
    context.insert("furosemide_dose_1".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("furosemide_dose_2".to_string(), Value::Boolean(Boolean { value: false }));
    context.insert("statin".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("acei_arb".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("beta_blocker".to_string(), Value::Boolean(Boolean { value: true }));
    
    // Biomarkers
    context.insert("ntprobnp".to_string(), Value::Number(Number { value: 2500.0, unit: None }));
    context.insert("hs_ctnt".to_string(), Value::Number(Number { value: 0.0, unit: None }));
    context.insert("st2".to_string(), Value::Number(Number { value: 0.0, unit: None }));
    
    // Additional V2 parameters
    context.insert("hf_duration".to_string(), Value::Number(Number { value: 24.0, unit: None }));
    context.insert("diabetes".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("prev_admission".to_string(), Value::Boolean(Boolean { value: false }));
    context.insert("mra".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("icd".to_string(), Value::Boolean(Boolean { value: false }));
    context.insert("crt".to_string(), Value::Boolean(Boolean { value: false }));
    context.insert("arni".to_string(), Value::Boolean(Boolean { value: false }));
    
    context
}

#[test]
fn test_age_validation_valid() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "Age 65 should be valid (35-88 range)");
}

#[test]
fn test_age_validation_too_young() {
    let mut context = create_bcn_bio_context();
    context.insert("age".to_string(), Value::Number(Number { value: 30.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(!result.to_bool(), "Age 30 should be invalid (below 35)");
}

#[test]
fn test_age_validation_too_old() {
    let mut context = create_bcn_bio_context();
    context.insert("age".to_string(), Value::Number(Number { value: 90.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(!result.to_bool(), "Age 90 should be invalid (above 88)");
}

#[test]
fn test_lvef_validation() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("lvef_valid: lvef >= 10 and lvef <= 71").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "LVEF 35 should be valid");
}

#[test]
fn test_sodium_validation() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("sodium_valid: sodium >= 130 and sodium <= 147").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "Sodium 138 should be valid");
}

#[test]
fn test_egfr_validation() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("egfr_valid: egfr >= 6.4 and egfr <= 110").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "eGFR 45 should be valid");
}

#[test]
fn test_hemoglobin_validation() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("hemoglobin_valid: hemoglobin >= 8.8 and hemoglobin <= 17.1").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "Hemoglobin 12.5 should be valid");
}

#[test]
fn test_nyha_validation() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("nyha_valid: nyha >= 1 and nyha <= 4").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "NYHA 3 should be valid");
}

#[test]
fn test_nyha_binary_conversion() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // NYHA >= 3 means class III or IV
    let (_, rule) = parse_rule("nyha_binary: nyha >= 3").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "NYHA 3 should convert to true in binary");
}

#[test]
fn test_lvef_binary_conversion() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // LVEF >= 45% should be preserved ejection fraction
    let (_, rule) = parse_rule("lvef_binary: lvef >= 45").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(!result.to_bool(), "LVEF 35 should convert to false (< 45%)");
}

#[test]
fn test_lvef_binary_conversion_preserved() {
    let mut context = create_bcn_bio_context();
    context.insert("lvef".to_string(), Value::Number(Number { value: 55.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("lvef_binary: lvef >= 45").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "LVEF 55 should convert to true (>= 45%)");
}

#[test]
fn test_biomarker_validation_ntprobnp() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("ntprobnp_valid: ntprobnp > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "NT-proBNP 2500 should be valid");
}

#[test]
fn test_biomarker_validation_missing() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("hs_ctnt_valid: hs_ctnt > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(!result.to_bool(), "hs-cTnT 0 should be invalid (missing)");
}

#[test]
fn test_model_selection_clinical_only() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Model 1 is always applicable (clinical parameters only)
    let (_, rule) = parse_rule("model_1_applicable: true").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_model_selection_with_ntprobnp() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Model 2: Clinical + NT-proBNP
    let (_, rule) = parse_rule("model_2_applicable: ntprobnp > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "Model 2 should be applicable with NT-proBNP");
}

#[test]
fn test_model_selection_without_biomarker() {
    let mut context = create_bcn_bio_context();
    context.insert("hs_ctnt".to_string(), Value::Number(Number { value: 0.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    // Model 3: Clinical + hs-cTnT
    let (_, rule) = parse_rule("model_3_applicable: hs_ctnt > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(!result.to_bool(), "Model 3 should not be applicable without hs-cTnT");
}

#[test]
fn test_model_selection_all_biomarkers() {
    let mut context = create_bcn_bio_context();
    context.insert("ntprobnp".to_string(), Value::Number(Number { value: 2500.0, unit: None }));
    context.insert("hs_ctnt".to_string(), Value::Number(Number { value: 50.0, unit: None }));
    context.insert("st2".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    // Model 8: Clinical + all biomarkers
    let (_, rule) = parse_rule("model_8_applicable: ntprobnp > 0 and hs_ctnt > 0 and st2 > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "Model 8 should be applicable with all biomarkers");
}

#[test]
fn test_parameter_completeness_check() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Check if all required parameters are present
    let (_, rule) = parse_rule(
        "model1_complete: age > 0 and lvef > 0 and sodium > 0 and egfr > 0 and hemoglobin > 0"
    ).unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool(), "All Model 1 parameters should be complete");
}

#[test]
fn test_full_validation_suite() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    let rules_text = r#"
age_valid: age >= 35 and age <= 88
lvef_valid: lvef >= 10 and lvef <= 71
sodium_valid: sodium >= 130 and sodium <= 147
egfr_valid: egfr >= 6.4 and egfr <= 110
hemoglobin_valid: hemoglobin >= 8.8 and hemoglobin <= 17.1
nyha_valid: nyha >= 1 and nyha <= 4
"#;
    
    let rules = parse_rules(rules_text).unwrap();
    
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        assert!(
            result.to_bool(),
            "Validation failed for rule: {}",
            rule.identifier.name
        );
    }
}

#[test]
fn test_edge_case_boundary_values() {
    let functions = FunctionRegistry::new();
    
    // Test lower boundary
    let mut context = create_bcn_bio_context();
    context.insert("age".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    
    let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool(), "Age 35 (lower boundary) should be valid");
    
    // Test upper boundary
    context.insert("age".to_string(), Value::Number(Number { value: 88.0, unit: None }));
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool(), "Age 88 (upper boundary) should be valid");
    
    // Test just below lower boundary
    context.insert("age".to_string(), Value::Number(Number { value: 34.999, unit: None }));
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(!result.to_bool(), "Age 34.999 should be invalid");
    
    // Test just above upper boundary
    context.insert("age".to_string(), Value::Number(Number { value: 88.001, unit: None }));
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(!result.to_bool(), "Age 88.001 should be invalid");
}

#[test]
fn test_boolean_medication_parameters() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Test that boolean medications are properly evaluated
    let (_, rule) = parse_rule("on_acei: acei_arb").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool(), "Patient should be on ACEi/ARB");
    
    let (_, rule) = parse_rule("on_beta_blocker: beta_blocker").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool(), "Patient should be on beta blocker");
}

#[test]
fn test_complex_validation_expression() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Test a complex validation similar to actual BCN Bio requirements
    let (_, rule) = parse_rule(
        "full_validation: age >= 35 and age <= 88 and lvef >= 10 and lvef <= 71 and sodium >= 130 and sodium <= 147 and egfr >= 6.4 and egfr <= 110 and hemoglobin >= 8.8 and hemoglobin <= 17.1 and nyha >= 1 and nyha <= 4"
    ).unwrap();
    
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool(), "Full validation should pass with valid patient data");
}

#[test]
fn test_invalid_patient_detection() {
    let mut context = create_bcn_bio_context();
    // Make one parameter invalid
    context.insert("sodium".to_string(), Value::Number(Number { value: 125.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule(
        "full_validation: age >= 35 and age <= 88 and lvef >= 10 and lvef <= 71 and sodium >= 130 and sodium <= 147"
    ).unwrap();
    
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(!result.to_bool(), "Validation should fail with invalid sodium");
}

#[test]
fn test_preprocessing_calculations() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Test NYHA binary preprocessing
    let (_, rule) = parse_rule("nyha_processed: nyha >= 3").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Test LVEF binary preprocessing
    let (_, rule) = parse_rule("lvef_processed: lvef >= 45").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(!result.to_bool());
}

#[test]
fn test_v2_specific_parameters() {
    let context = create_bcn_bio_context();
    let functions = FunctionRegistry::new();
    
    // Test V2-specific parameter: diabetes
    let (_, rule) = parse_rule("has_diabetes: diabetes").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Test V2-specific parameter: HF duration > 0
    let (_, rule) = parse_rule("has_hf_duration: hf_duration > 0").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    assert!(result.to_bool());
}

#[test]
fn test_multiple_model_applicability() {
    let mut context = create_bcn_bio_context();
    context.insert("ntprobnp".to_string(), Value::Number(Number { value: 2500.0, unit: None }));
    context.insert("hs_ctnt".to_string(), Value::Number(Number { value: 0.0, unit: None }));
    context.insert("st2".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let rules_text = r#"
model_1: true
model_2: ntprobnp > 0
model_3: hs_ctnt > 0
model_4: st2 > 0
model_5: ntprobnp > 0 and st2 > 0
"#;
    
    let rules = parse_rules(rules_text).unwrap();
    let mut results = HashMap::new();
    
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        results.insert(rule.identifier.name.clone(), result.to_bool());
    }
    
    assert!(results["model_1"], "Model 1 should always be applicable");
    assert!(results["model_2"], "Model 2 should be applicable with NT-proBNP");
    assert!(!results["model_3"], "Model 3 should not be applicable without hs-cTnT");
    assert!(results["model_4"], "Model 4 should be applicable with ST2");
    assert!(results["model_5"], "Model 5 should be applicable with NT-proBNP and ST2");
}
