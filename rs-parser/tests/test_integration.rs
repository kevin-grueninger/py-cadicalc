//! Integration tests - equivalent to test_integration.py
//!
//! These tests verify end-to-end functionality including parsing,
//! evaluation, variable substitution, and complex rule sets.

use rs_parser::*;
use std::collections::HashMap;

#[test]
fn test_simple_end_to_end() {
    let input = "result: 2 + 2";
    let rules = parse_rules(input).unwrap();
    
    assert_eq!(rules.len(), 1);
    assert_eq!(rules[0].identifier.name, "result");
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 4.0);
}

#[test]
fn test_variable_substitution_end_to_end() {
    let input = "result: x + y";
    let rules = parse_rules(input).unwrap();
    
    let mut context = Context::new();
    context.insert("x".to_string(), Value::Number(Number { value: 10.0, unit: None }));
    context.insert("y".to_string(), Value::Number(Number { value: 20.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 30.0);
}

#[test]
fn test_multiple_rules_end_to_end() {
    let input = r#"
age_risk: age > 65
lvef_risk: lvef < 40
combined_risk: age_risk and lvef_risk
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 3);
    
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 70.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    // Evaluate first two rules and add results to context
    let age_risk_result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    context.insert("age_risk".to_string(), age_risk_result);
    
    let lvef_risk_result = evaluate_rule(&rules[1], &context, &functions).unwrap();
    context.insert("lvef_risk".to_string(), lvef_risk_result);
    
    // Evaluate combined rule
    let combined_result = evaluate_rule(&rules[2], &context, &functions).unwrap();
    assert!(combined_result.to_bool(), "Both age and LVEF risks should be true");
}

#[test]
fn test_function_calls_end_to_end() {
    let input = "result: max(10, 20, 5)";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 20.0);
}

#[test]
fn test_complex_expression_end_to_end() {
    let input = "score: (age * 0.05) + (lvef * -0.03) + (sodium >= 135 ? 0 : 10)";
    let rules = parse_rules(input).unwrap();
    
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    context.insert("sodium".to_string(), Value::Number(Number { value: 138.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    // (65 * 0.05) + (35 * -0.03) + 0 = 3.25 - 1.05 + 0 = 2.2
    assert!((result.to_number() - 2.2).abs() < 1e-10);
}

#[test]
fn test_units_end_to_end() {
    let input = "dose: 500 mg + 250 mg";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    match result {
        Value::Number(n) => {
            assert_eq!(n.value, 750.0);
            assert_eq!(n.unit.as_ref().unwrap().to_string(), "mg");
        }
        _ => panic!("Expected number with unit"),
    }
}

#[test]
fn test_boolean_logic_end_to_end() {
    let input = r#"
high_risk: age > 70 or lvef < 30
moderate_risk: age > 60 and lvef < 40 and not high_risk
"#;
    
    let rules = parse_rules(input).unwrap();
    
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let high_risk_result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    context.insert("high_risk".to_string(), high_risk_result.clone());
    
    assert!(!high_risk_result.to_bool(), "Should not be high risk");
    
    let moderate_risk_result = evaluate_rule(&rules[1], &context, &functions).unwrap();
    assert!(moderate_risk_result.to_bool(), "Should be moderate risk");
}

#[test]
fn test_missing_variable_error() {
    let input = "result: undefined_var + 10";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions);
    
    assert!(result.is_err(), "Should error on undefined variable");
    assert!(
        result.unwrap_err().to_string().contains("undefined_var"),
        "Error should mention the undefined variable"
    );
}

#[test]
fn test_type_coercion_end_to_end() {
    let input = "result: 5 > true";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    // 5 > 1 (true coerced to 1)
    assert!(result.to_bool());
}

#[test]
fn test_comment_handling_end_to_end() {
    let input = r#"
# This is a comment
result: 10 + 20  # Inline comment
# Another comment
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 1);
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 30.0);
}

#[test]
fn test_scientific_notation_end_to_end() {
    let input = "result: 1.5e3 + 2.5e2";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 1750.0);
}

#[test]
fn test_precedence_end_to_end() {
    let input = "result: 2 + 3 * 4";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 14.0, "Multiplication should have higher precedence");
}

#[test]
fn test_parentheses_end_to_end() {
    let input = "result: (2 + 3) * 4";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 20.0, "Parentheses should change precedence");
}

#[test]
fn test_nested_function_calls_end_to_end() {
    let input = "result: max(min(10, 20), 15)";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 15.0);
}

#[test]
fn test_ternary_operator_end_to_end() {
    let input = r#"
result_true: true ? 100 : 200
result_false: false ? 100 : 200
"#;
    
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let result_true = evaluate_rule(&rules[0], &context, &functions).unwrap();
    assert_eq!(result_true.to_number(), 100.0);
    
    let result_false = evaluate_rule(&rules[1], &context, &functions).unwrap();
    assert_eq!(result_false.to_number(), 200.0);
}

#[test]
fn test_chained_comparisons_end_to_end() {
    let input = "result: 10 < 20 and 20 < 30";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_empty_input() {
    let input = "";
    let rules = parse_rules(input).unwrap();
    
    assert_eq!(rules.len(), 0, "Empty input should produce no rules");
}

#[test]
fn test_whitespace_only_input() {
    let input = "   \n\n  \t  \n  ";
    let rules = parse_rules(input).unwrap();
    
    assert_eq!(rules.len(), 0, "Whitespace-only input should produce no rules");
}

#[test]
fn test_comments_only_input() {
    let input = r#"
# Comment 1
# Comment 2
# Comment 3
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 0, "Comments-only input should produce no rules");
}

#[test]
fn test_real_world_bcn_bio_scenario() {
    let input = r#"
# BCN Bio-HF Calculator V2 - Model 1 (Clinical Only)
age_points: age * 0.046
nyha_points: nyha >= 3 ? 0.585 : 0
lvef_points: lvef * -0.046
sodium_points: sodium < 135 ? 0.699 : 0
egfr_points: egfr * -0.017
hemoglobin_points: hemoglobin * -0.168
furosemide_points: furosemide_dose_1 ? 0.348 : (furosemide_dose_2 ? 0.788 : 0)
statin_points: statin ? -0.298 : 0

# Total clinical score
model_1_score: age_points + nyha_points + lvef_points + sodium_points + egfr_points + hemoglobin_points + furosemide_points + statin_points
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 9);
    
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("nyha".to_string(), Value::Number(Number { value: 3.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    context.insert("sodium".to_string(), Value::Number(Number { value: 138.0, unit: None }));
    context.insert("egfr".to_string(), Value::Number(Number { value: 45.0, unit: None }));
    context.insert("hemoglobin".to_string(), Value::Number(Number { value: 12.5, unit: None }));
    context.insert("furosemide_dose_1".to_string(), Value::Boolean(Boolean { value: true }));
    context.insert("furosemide_dose_2".to_string(), Value::Boolean(Boolean { value: false }));
    context.insert("statin".to_string(), Value::Boolean(Boolean { value: true }));
    
    let functions = FunctionRegistry::new();
    
    // Evaluate all rules and add to context
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        context.insert(rule.identifier.name.clone(), result);
    }
    
    // Check final score
    if let Some(Value::Number(score)) = context.get("model_1_score") {
        // Score should be reasonable (between -10 and 10 typically for BCN Bio)
        // Negative scores indicate lower risk, positive indicate higher risk
        assert!(score.value > -10.0 && score.value < 10.0, 
            "Score should be in reasonable range (-10 to 10), got {}", score.value);
        // The calculated score for this patient should be approximately -0.85
        assert!((score.value - (-0.85)).abs() < 0.01, 
            "Expected score around -0.85, got {}", score.value);
    } else {
        panic!("model_1_score not found or not a number");
    }
}

#[test]
fn test_rule_dependency_chain() {
    let input = r#"
a: 10
b: a * 2
c: b + 5
d: c / 5
result: d - 2
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 5);
    
    let mut context = Context::new();
    let functions = FunctionRegistry::new();
    
    // Evaluate rules in order, building context
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        context.insert(rule.identifier.name.clone(), result);
    }
    
    // a = 10, b = 20, c = 25, d = 5, result = 3
    if let Some(Value::Number(result)) = context.get("result") {
        assert_eq!(result.value, 3.0);
    } else {
        panic!("result not found or not a number");
    }
}

#[test]
fn test_complex_boolean_logic() {
    let input = "result: (true and false) or (not false and true)";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    // (false) or (true and true) = false or true = true
    assert!(result.to_bool());
}

#[test]
fn test_division_by_zero_safety() {
    let input = "result: 10 / 0";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    // Division by zero should return infinity
    match result {
        Value::Number(n) => assert!(n.value.is_infinite()),
        _ => panic!("Expected number"),
    }
}

#[test]
fn test_negative_numbers_end_to_end() {
    let input = "result: -10 + -20";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), -30.0);
}

#[test]
fn test_exponentiation_end_to_end() {
    let input = "result: 2 ^ 3";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 8.0);
}

#[test]
fn test_modulo_end_to_end() {
    let input = "result: 17 % 5";
    let rules = parse_rules(input).unwrap();
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    let result = evaluate_rule(&rules[0], &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 2.0);
}

#[test]
fn test_equality_operators() {
    let input = r#"
eq_true: 5 == 5
eq_false: 5 == 6
neq_true: 5 != 6
neq_false: 5 != 5
"#;
    
    let rules = parse_rules(input).unwrap();
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    assert!(evaluate_rule(&rules[0], &context, &functions).unwrap().to_bool());
    assert!(!evaluate_rule(&rules[1], &context, &functions).unwrap().to_bool());
    assert!(evaluate_rule(&rules[2], &context, &functions).unwrap().to_bool());
    assert!(!evaluate_rule(&rules[3], &context, &functions).unwrap().to_bool());
}

#[test]
fn test_comparison_operators() {
    let input = r#"
lt: 5 < 10
lte: 5 <= 5
gt: 10 > 5
gte: 5 >= 5
"#;
    
    let rules = parse_rules(input).unwrap();
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        assert!(result.to_bool(), "Comparison {} should be true", rule.identifier.name);
    }
}

#[test]
fn test_full_operator_set() {
    let input = r#"
add: 5 + 3
sub: 5 - 3
mul: 5 * 3
div: 15 / 3
mod: 17 % 5
pow: 2 ^ 3
eq: 5 == 5
neq: 5 != 6
lt: 5 < 10
gt: 10 > 5
lte: 5 <= 5
gte: 5 >= 5
and_op: true and true
or_op: false or true
not_op: not false
ternary: true ? 1 : 2
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 16, "Should parse all operator types");
    
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let expected: HashMap<&str, f64> = [
        ("add", 8.0),
        ("sub", 2.0),
        ("mul", 15.0),
        ("div", 5.0),
        ("mod", 2.0),
        ("pow", 8.0),
        ("eq", 1.0),
        ("neq", 1.0),
        ("lt", 1.0),
        ("gt", 1.0),
        ("lte", 1.0),
        ("gte", 1.0),
        ("and_op", 1.0),
        ("or_op", 1.0),
        ("not_op", 1.0),
        ("ternary", 1.0),
    ].iter().copied().collect();
    
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        let expected_val = expected[rule.identifier.name.as_str()];
        assert_eq!(
            result.to_number(),
            expected_val,
            "Rule {} should evaluate to {}",
            rule.identifier.name,
            expected_val
        );
    }
}
