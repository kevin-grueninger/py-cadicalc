//! Integration tests for score validation - equivalent to test_score_validation.py
//!
//! These tests verify that the Rust evaluator correctly handles:
//! - Expression evaluation with context
//! - Variable resolution
//! - Type coercion
//! - Unit conversions
//! - Error handling

use rs_parser::*;
use std::collections::HashMap;

#[test]
fn test_evaluate_simple_number() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("42").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 42.0);
}

#[test]
fn test_evaluate_arithmetic_addition() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("5 + 3").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 8.0);
}

#[test]
fn test_evaluate_arithmetic_subtraction() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("10 - 3").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 7.0);
}

#[test]
fn test_evaluate_arithmetic_multiplication() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("6 * 7").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 42.0);
}

#[test]
fn test_evaluate_arithmetic_division() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("15 / 3").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 5.0);
}

#[test]
fn test_evaluate_power() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("2 ^ 10").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 1024.0);
}

#[test]
fn test_evaluate_modulo() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("17 % 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 2.0);
}

#[test]
fn test_evaluate_precedence() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // 2 + 3 * 4 = 2 + 12 = 14
    let (_, expr) = parse_expression("2 + 3 * 4").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 14.0);
}

#[test]
fn test_evaluate_with_parentheses() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // (2 + 3) * 4 = 5 * 4 = 20
    let (_, expr) = parse_expression("(2 + 3) * 4").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 20.0);
}

#[test]
fn test_evaluate_unary_negation() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("-5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), -5.0);
}

#[test]
fn test_evaluate_comparison_less_than() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("3 < 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_comparison_greater_than() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("10 > 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_comparison_less_equal() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("5 <= 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_comparison_greater_equal() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("10 >= 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_comparison_equal() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("5 == 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_logical_and_true() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("true and true").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_logical_and_false() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("true and false").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(!result.to_bool());
}

#[test]
fn test_evaluate_logical_or_true() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("false or true").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_logical_or_false() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("false or false").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(!result.to_bool());
}

#[test]
fn test_evaluate_with_variable() {
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("age").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 45.0);
}

#[test]
fn test_evaluate_expression_with_variable() {
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("age + 10").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 55.0);
}

#[test]
fn test_evaluate_comparison_with_variable() {
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("age >= 35").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_complex_condition() {
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("age >= 35 and age <= 88").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_bcn_bio_validation() {
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    context.insert("sodium".to_string(), Value::Number(Number { value: 138.0, unit: None }));
    context.insert("nyha".to_string(), Value::Number(Number { value: 3.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    // Test age validation
    let (_, expr) = parse_expression("age >= 35 and age <= 88").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Test lvef validation
    let (_, expr) = parse_expression("lvef >= 10 and lvef <= 71").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Test sodium validation
    let (_, expr) = parse_expression("sodium >= 130 and sodium <= 147").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Test NYHA validation
    let (_, expr) = parse_expression("nyha >= 1 and nyha <= 4").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_undefined_variable_error() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("undefined_var").unwrap();
    let result = evaluate(&expr, &context, &functions);
    
    assert!(result.is_err());
    match result.unwrap_err() {
        EvalError::UndefinedIdentifier(name) => {
            assert_eq!(name, "undefined_var");
        }
        _ => panic!("Expected UndefinedIdentifier error"),
    }
}

#[test]
fn test_evaluate_division_by_zero_returns_infinity() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("10 / 0").unwrap();
    let result = evaluate(&expr, &context, &functions);
    
    assert!(result.is_ok(), "Division by zero should return infinity, not error");
    let value = result.unwrap();
    assert!(value.to_number().is_infinite(), "Expected infinity from division by zero");
}

#[test]
fn test_evaluate_function_call() {
    let context = Context::new();
    let mut functions = FunctionRegistry::new();
    
    // Register sum function
    functions.register("sum", |args| {
        let sum: f64 = args.iter().map(|v| v.to_number()).sum();
        Ok(Value::Number(Number {
            value: sum,
            unit: None,
        }))
    });
    
    let (_, expr) = parse_expression("sum(1, 2, 3, 4, 5)").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 15.0);
}

#[test]
fn test_evaluate_function_with_variables() {
    let mut context = Context::new();
    context.insert("x".to_string(), Value::Number(Number { value: 10.0, unit: None }));
    context.insert("y".to_string(), Value::Number(Number { value: 20.0, unit: None }));
    
    let mut functions = FunctionRegistry::new();
    functions.register("sum", |args| {
        let sum: f64 = args.iter().map(|v| v.to_number()).sum();
        Ok(Value::Number(Number { value: sum, unit: None }))
    });
    
    let (_, expr) = parse_expression("sum(x, y, 5)").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 35.0);
}

#[test]
fn test_evaluate_unknown_function_error() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("unknown_func(1, 2)").unwrap();
    let result = evaluate(&expr, &context, &functions);
    
    assert!(result.is_err());
    match result.unwrap_err() {
        EvalError::UnknownFunction(name) => {
            assert_eq!(name, "unknown_func");
        }
        _ => panic!("Expected UnknownFunction error"),
    }
}

#[test]
fn test_evaluate_number_to_boolean_coercion() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // Non-zero numbers should be true
    let (_, expr) = parse_expression("5 and 10").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
    
    // Zero should be false
    let (_, expr) = parse_expression("0 or 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_boolean_to_number_coercion() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // true should be 1
    let (_, expr) = parse_expression("true + 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert_eq!(result.to_number(), 6.0);
    
    // false should be 0
    let (_, expr) = parse_expression("false + 5").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    assert_eq!(result.to_number(), 5.0);
}

#[test]
fn test_evaluate_rule() {
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 45.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
    let result = evaluate_rule(&rule, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_multiple_rules() {
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 45.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 55.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let rules_text = r#"
age_valid: age >= 35 and age <= 88
lvef_valid: lvef >= 10 and lvef <= 71
both_valid: age >= 35 and lvef >= 10
"#;
    
    let rules = parse_rules(rules_text).unwrap();
    let mut results = HashMap::new();
    
    for rule in &rules {
        let result = evaluate_rule(rule, &context, &functions).unwrap();
        results.insert(rule.identifier.name.clone(), result);
    }
    
    assert_eq!(results.len(), 3);
    assert!(results.get("age_valid").unwrap().to_bool());
    assert!(results.get("lvef_valid").unwrap().to_bool());
    assert!(results.get("both_valid").unwrap().to_bool());
}

#[test]
fn test_evaluate_with_unit_conversion() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // Parse number with unit
    let (_, expr) = parse_expression("5kg").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    // Should be able to get base value
    if let Value::Number(n) = result {
        assert_eq!(n.to_base_value(), 5000.0);  // 5 kg = 5000 g
    } else {
        panic!("Expected number result");
    }
}

#[test]
fn test_evaluate_power_right_associative() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // 2 ^ 3 ^ 2 should be 2 ^ (3 ^ 2) = 2 ^ 9 = 512
    let (_, expr) = parse_expression("2 ^ 3 ^ 2").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 512.0);
}

#[test]
fn test_evaluate_complex_precedence() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    // Test: 2 + 3 * 4 ^ 2 = 2 + 3 * 16 = 2 + 48 = 50
    let (_, expr) = parse_expression("2 + 3 * 4 ^ 2").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert_eq!(result.to_number(), 50.0);
}

#[test]
fn test_evaluate_negative_numbers() {
    let mut context = Context::new();
    context.insert("x".to_string(), Value::Number(Number { value: -5.0, unit: None }));
    
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("x < 0").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    assert!(result.to_bool());
}

#[test]
fn test_evaluate_floating_point_precision() {
    let context = Context::new();
    let functions = FunctionRegistry::new();
    
    let (_, expr) = parse_expression("0.1 + 0.2").unwrap();
    let result = evaluate(&expr, &context, &functions).unwrap();
    
    // Use approximate comparison for floating point
    let value = result.to_number();
    assert!((value - 0.3).abs() < 1e-10);
}
