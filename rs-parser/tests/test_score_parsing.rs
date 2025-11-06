//! Integration tests for score parsing - equivalent to test_score_parsing.py
//!
//! These tests verify that the Rust parser correctly handles:
//! - Basic expression parsing
//! - Number parsing with units
//! - Operator precedence
//! - Complex expressions
//! - Rules with identifiers

use rs_parser::*;

#[test]
fn test_parse_simple_number() {
    let (remaining, number) = parse_number("42").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(number.value, 42.0);
    assert!(number.unit.is_none());
}

#[test]
fn test_parse_float_number() {
    let (remaining, number) = parse_number("3.14159").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(number.value, 3.14159);
}

#[test]
fn test_parse_number_with_si_unit() {
    let (remaining, number) = parse_number("42.5kg").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(number.value, 42.5);
    assert!(number.unit.is_some());
    
    // Should convert to base unit (grams)
    assert_eq!(number.to_base_value(), 42500.0);
}

#[test]
fn test_parse_number_with_time_unit() {
    let (remaining, number) = parse_number("10ms").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(number.value, 10.0);
    
    // Should convert to seconds
    assert_eq!(number.to_base_value(), 0.01);
}

#[test]
fn test_parse_various_time_units() {
    let test_cases = vec![
        ("5s", 5.0, 5.0),
        ("10min", 10.0, 600.0),
        ("2h", 2.0, 7200.0),
        ("3d", 3.0, 259200.0),
        ("1a", 1.0, 31536000.0),
    ];
    
    for (input, value, base) in test_cases {
        let (_, number) = parse_number(input).unwrap();
        assert_eq!(number.value, value);
        assert_eq!(number.to_base_value(), base);
    }
}

#[test]
fn test_parse_identifier() {
    let (remaining, ident) = parse_identifier("age").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(ident.name, "age");
}

#[test]
fn test_parse_identifier_with_dots() {
    let (remaining, ident) = parse_identifier("patient.biomarker.ntprobnp").unwrap();
    assert_eq!(remaining, "");
    assert_eq!(ident.name, "patient.biomarker.ntprobnp");
}

#[test]
fn test_parse_boolean_true() {
    let (_, boolean) = parse_boolean("true").unwrap();
    assert_eq!(boolean.value, true);
    
    let (_, boolean) = parse_boolean("True").unwrap();
    assert_eq!(boolean.value, true);
}

#[test]
fn test_parse_boolean_false() {
    let (_, boolean) = parse_boolean("false").unwrap();
    assert_eq!(boolean.value, false);
    
    let (_, boolean) = parse_boolean("False").unwrap();
    assert_eq!(boolean.value, false);
}

#[test]
fn test_parse_simple_addition() {
    let (_, expr) = parse_expression("2 + 3").unwrap();
    
    match expr {
        Expr::Binary { left, op, right } => {
            assert!(matches!(op, BinaryOp::Add));
            assert!(matches!(*left, Expr::Number(_)));
            assert!(matches!(*right, Expr::Number(_)));
        }
        _ => panic!("Expected binary expression"),
    }
}

#[test]
fn test_parse_expression_with_precedence() {
    // 2 + 3 * 4 should parse as 2 + (3 * 4)
    let (_, expr) = parse_expression("2 + 3 * 4").unwrap();
    
    match expr {
        Expr::Binary { left, op: BinaryOp::Add, right } => {
            // Left should be 2
            assert!(matches!(*left, Expr::Number(_)));
            
            // Right should be (3 * 4)
            match *right {
                Expr::Binary { op: BinaryOp::Multiply, .. } => {}
                _ => panic!("Expected multiplication on right side"),
            }
        }
        _ => panic!("Expected addition at top level"),
    }
}

#[test]
fn test_parse_comparison_expression() {
    let (_, expr) = parse_expression("age >= 35").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::GreaterEqual, .. } => {}
        _ => panic!("Expected >= operator"),
    }
}

#[test]
fn test_parse_logical_and() {
    let (_, expr) = parse_expression("age >= 35 and age <= 88").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::And, left, right } => {
            assert!(matches!(*left, Expr::Binary { op: BinaryOp::GreaterEqual, .. }));
            assert!(matches!(*right, Expr::Binary { op: BinaryOp::LessEqual, .. }));
        }
        _ => panic!("Expected logical AND"),
    }
}

#[test]
fn test_parse_logical_or() {
    let (_, expr) = parse_expression("x < 10 or x > 100").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::Or, .. } => {}
        _ => panic!("Expected logical OR"),
    }
}

#[test]
fn test_parse_unary_negation() {
    let (_, expr) = parse_expression("-5").unwrap();
    
    match expr {
        Expr::Unary { op: UnaryOp::Negate, operand } => {
            match *operand {
                Expr::Number(n) => assert_eq!(n.value, 5.0),
                _ => panic!("Expected number as operand"),
            }
        }
        _ => panic!("Expected unary negation"),
    }
}

#[test]
fn test_parse_unary_not() {
    let (_, expr) = parse_expression("not true").unwrap();
    
    match expr {
        Expr::Unary { op: UnaryOp::Not, .. } => {}
        _ => panic!("Expected unary NOT"),
    }
}

#[test]
fn test_parse_parenthesized_expression() {
    let (_, expr) = parse_expression("(2 + 3) * 4").unwrap();
    
    match expr {
        Expr::Binary { left, op: BinaryOp::Multiply, right } => {
            // Left should be (2 + 3)
            match *left {
                Expr::Binary { op: BinaryOp::Add, .. } => {}
                _ => panic!("Expected addition in parentheses"),
            }
            
            // Right should be 4
            assert!(matches!(*right, Expr::Number(_)));
        }
        _ => panic!("Expected multiplication at top level"),
    }
}

#[test]
fn test_parse_function_call_no_args() {
    let (_, func) = parse_function_call("getCurrentTime()").unwrap();
    assert_eq!(func.name, "getCurrentTime");
    assert_eq!(func.args.len(), 0);
}

#[test]
fn test_parse_function_call_with_args() {
    let (_, func) = parse_function_call("sum(1, 2, 3)").unwrap();
    assert_eq!(func.name, "sum");
    assert_eq!(func.args.len(), 3);
}

#[test]
fn test_parse_function_call_with_expression_args() {
    let (_, func) = parse_function_call("max(age, lvef + 10)").unwrap();
    assert_eq!(func.name, "max");
    assert_eq!(func.args.len(), 2);
    
    // Second argument should be an expression
    match &func.args[1] {
        Expr::Binary { op: BinaryOp::Add, .. } => {}
        _ => panic!("Expected addition in second argument"),
    }
}

#[test]
fn test_parse_simple_rule() {
    let (_, rule) = parse_rule("age_valid: age >= 35").unwrap();
    assert_eq!(rule.identifier.name, "age_valid");
    
    match rule.expression {
        Expr::Binary { op: BinaryOp::GreaterEqual, .. } => {}
        _ => panic!("Expected comparison expression"),
    }
}

#[test]
fn test_parse_complex_rule() {
    let (_, rule) = parse_rule("validation: age >= 35 and age <= 88 and lvef > 10").unwrap();
    assert_eq!(rule.identifier.name, "validation");
}

#[test]
fn test_parse_rule_with_function_call() {
    let (_, rule) = parse_rule("score: sum(age, lvef, sodium)").unwrap();
    assert_eq!(rule.identifier.name, "score");
    
    match rule.expression {
        Expr::FunctionCall(func) => {
            assert_eq!(func.name, "sum");
            assert_eq!(func.args.len(), 3);
        }
        _ => panic!("Expected function call"),
    }
}

#[test]
fn test_parse_multiple_rules() {
    let input = r#"
# Comment line
age_valid: age >= 35 and age <= 88

lvef_valid: lvef >= 10 and lvef <= 71
sodium_valid: sodium >= 130 and sodium <= 147
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 3);
    assert_eq!(rules[0].identifier.name, "age_valid");
    assert_eq!(rules[1].identifier.name, "lvef_valid");
    assert_eq!(rules[2].identifier.name, "sodium_valid");
}

#[test]
fn test_parse_rules_with_empty_lines() {
    let input = r#"

rule1: x > 0


rule2: y < 10

"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 2);
}

#[test]
fn test_parse_rules_with_comments() {
    let input = r#"
# This is a header comment
# Multiple comment lines

# Rule 1 comment
rule1: x > 0

# Rule 2 comment
rule2: y < 10
"#;
    
    let rules = parse_rules(input).unwrap();
    assert_eq!(rules.len(), 2);
}

#[test]
fn test_parse_power_operator() {
    let (_, expr) = parse_expression("2 ^ 3").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::Power, .. } => {}
        _ => panic!("Expected power operator"),
    }
}

#[test]
fn test_parse_modulo_operator() {
    let (_, expr) = parse_expression("10 % 3").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::Modulo, .. } => {}
        _ => panic!("Expected modulo operator"),
    }
}

#[test]
fn test_parse_all_comparison_operators() {
    let operators = vec![
        ("x < 5", BinaryOp::LessThan),
        ("x > 5", BinaryOp::GreaterThan),
        ("x <= 5", BinaryOp::LessEqual),
        ("x >= 5", BinaryOp::GreaterEqual),
        ("x == 5", BinaryOp::Equal),
    ];
    
    for (input, expected_op) in operators {
        let (_, expr) = parse_expression(input).unwrap();
        match expr {
            Expr::Binary { op, .. } => {
                assert_eq!(op, expected_op, "Failed for input: {}", input);
            }
            _ => panic!("Expected binary expression for: {}", input),
        }
    }
}

#[test]
fn test_parse_chained_comparisons() {
    // This should parse but create nested AND expressions
    let (_, expr) = parse_expression("0 < x and x < 100").unwrap();
    
    match expr {
        Expr::Binary { op: BinaryOp::And, .. } => {}
        _ => panic!("Expected AND for chained comparison"),
    }
}

#[test]
fn test_complex_bcn_bio_rule() {
    let input = "model_applicable: age >= 35 and age <= 88 and lvef >= 10 and lvef <= 71 and sodium >= 130 and sodium <= 147";
    let (_, rule) = parse_rule(input).unwrap();
    assert_eq!(rule.identifier.name, "model_applicable");
}

#[test]
fn test_parse_with_whitespace_variations() {
    let variations = vec![
        "age>=35",
        "age >= 35",
        "age  >=  35",
        "age\t>=\t35",
    ];
    
    for input in variations {
        let result = parse_expression(input);
        assert!(result.is_ok(), "Failed to parse: {}", input);
    }
}

#[test]
fn test_parse_nested_function_calls() {
    let (_, expr) = parse_expression("max(sum(1, 2), sum(3, 4))").unwrap();
    
    match expr {
        Expr::FunctionCall(func) => {
            assert_eq!(func.name, "max");
            assert_eq!(func.args.len(), 2);
            
            // Both arguments should be function calls
            for arg in &func.args {
                match arg {
                    Expr::FunctionCall(inner) => {
                        assert_eq!(inner.name, "sum");
                    }
                    _ => panic!("Expected function call as argument"),
                }
            }
        }
        _ => panic!("Expected function call"),
    }
}

#[test]
fn test_operator_precedence_comprehensive() {
    // Test: 2 + 3 * 4 ^ 5 should be 2 + (3 * (4 ^ 5))
    let (_, expr) = parse_expression("2 + 3 * 4 ^ 5").unwrap();
    
    match expr {
        Expr::Binary { left, op: BinaryOp::Add, right } => {
            assert!(matches!(*left, Expr::Number(_)));
            
            match *right {
                Expr::Binary { op: BinaryOp::Multiply, right: mul_right, .. } => {
                    match *mul_right {
                        Expr::Binary { op: BinaryOp::Power, .. } => {}
                        _ => panic!("Expected power as right operand of multiply"),
                    }
                }
                _ => panic!("Expected multiply on right side of add"),
            }
        }
        _ => panic!("Expected add at top level"),
    }
}

#[test]
fn test_parse_underscore_in_identifier() {
    let (_, ident) = parse_identifier("age_valid").unwrap();
    assert_eq!(ident.name, "age_valid");
    
    let (_, ident) = parse_identifier("_private").unwrap();
    assert_eq!(ident.name, "_private");
}

#[test]
fn test_parse_numbers_with_leading_zero() {
    let (_, number) = parse_number("0.5").unwrap();
    assert_eq!(number.value, 0.5);
    
    let (_, number) = parse_number("0.085").unwrap();
    assert_eq!(number.value, 0.085);
}

#[test]
fn test_parse_si_prefixes_comprehensive() {
    let prefixes = vec![
        ("1ng", 1e-9),
        ("1µg", 1e-6),
        ("1ug", 1e-6),  // Alternative micro
        ("1mg", 1e-3),
        ("1kg", 1e3),
        ("1Mg", 1e6),
        ("1Gg", 1e9),
    ];
    
    for (input, expected_base) in prefixes {
        let (_, number) = parse_number(input).unwrap();
        assert_eq!(number.to_base_value(), expected_base, "Failed for: {}", input);
    }
}

#[test]
fn test_parse_error_handling() {
    // These should fail to parse completely (error or unparsed input)
    let invalid_inputs = vec![
        "age >=",  // Missing right operand
        "* 5",     // Binary operator without left operand
    ];
    
    for input in invalid_inputs {
        let result = parse_expression(input);
        assert!(result.is_err(), "Should have failed: {}", input);
    }
    
    // This should parse but leave unconsumed input (not a complete expression)
    let result = parse_expression("and or");
    assert!(result.is_ok(), "'and or' should parse 'and' as identifier");
    if let Ok((remaining, _)) = result {
        assert!(!remaining.trim().is_empty(), "'and or' should have remaining input");
    }
}

#[test]
fn test_display_formatting() {
    let (_, number) = parse_number("42.5kg").unwrap();
    let display = format!("{}", number);
    assert!(display.contains("42.5"));
    assert!(display.contains("kg"));
}

#[test]
fn test_parse_alternative_logical_operators() {
    // Test both 'and'/'or' and '&'/'|'
    let (_, expr1) = parse_expression("true and false").unwrap();
    match expr1 {
        Expr::Binary { op: BinaryOp::And, .. } => {}
        _ => panic!("Expected AND"),
    }
    
    let (_, expr2) = parse_expression("true & false").unwrap();
    match expr2 {
        Expr::Binary { op: BinaryOp::And, .. } => {}
        _ => panic!("Expected AND"),
    }
    
    let (_, expr3) = parse_expression("true or false").unwrap();
    match expr3 {
        Expr::Binary { op: BinaryOp::Or, .. } => {}
        _ => panic!("Expected OR"),
    }
    
    let (_, expr4) = parse_expression("true | false").unwrap();
    match expr4 {
        Expr::Binary { op: BinaryOp::Or, .. } => {}
        _ => panic!("Expected OR"),
    }
}
