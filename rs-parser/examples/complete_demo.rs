use rs_parser::{
    evaluate, evaluate_rule, parse_expression, parse_rules, Boolean, Context, EvalError,
    FunctionRegistry, Number, Value,
};

fn main() {
    println!("=== Rust Expression Parser Examples ===\n");

    // Example 1: Basic expression parsing
    println!("1. Basic Expression Parsing");
    let expr_str = "5 + 3 * 2";
    match parse_expression(expr_str) {
        Ok((remaining, expr)) => {
            println!("   Input: {}", expr_str);
            println!("   Parsed: {}", expr);
            println!("   Remaining: '{}'", remaining);
        }
        Err(e) => println!("   Error: {:?}", e),
    }
    println!();

    // Example 2: Number with units
    println!("2. Numbers with SI Units");
    let numbers = vec!["42.5kg", "10ms", "3.5h", "100µL"];
    for num_str in numbers {
        if let Ok((_, number)) = rs_parser::parse_number(num_str) {
            println!("   {} -> value: {}, base: {}", num_str, number.value, number.to_base_value());
        }
    }
    println!();

    // Example 3: Parsing rules with comments
    println!("3. Parsing Rules with Comments");
    let rules_text = r#"
# Age validation rules
age_valid: age >= 35 and age <= 88

# LVEF validation
lvef_valid: lvef >= 10 and lvef <= 71

# Complex expression with function call
score_valid: sum(age, lvef) > 45
"#;

    match parse_rules(rules_text) {
        Ok(rules) => {
            println!("   Parsed {} rules:", rules.len());
            for rule in &rules {
                println!("   - {}", rule);
            }
        }
        Err(e) => println!("   Error: {:?}", e),
    }
    println!();

    // Example 4: Expression evaluation with context
    println!("4. Expression Evaluation with Variables");
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    context.insert(
        "lvef".to_string(),
        Value::Number(Number {
            value: 55.0,
            unit: None,
        }),
    );

    let functions = FunctionRegistry::new();

    let expr_str = "age >= 35 and age <= 88 and lvef >= 10";
    if let Ok((_, expr)) = parse_expression(expr_str) {
        match evaluate(&expr, &context, &functions) {
            Ok(result) => {
                println!("   Expression: {}", expr_str);
                println!("   Context: age=45, lvef=55");
                println!("   Result: {} (boolean: {})", result, result.to_bool());
            }
            Err(e) => println!("   Evaluation error: {}", e),
        }
    }
    println!();

    // Example 5: Custom functions
    println!("5. Custom Function Registry");
    let mut functions = FunctionRegistry::new();

    // Register a sum function
    functions.register("sum", |args| {
        let sum: f64 = args.iter().map(|v| v.to_number()).sum();
        Ok(Value::Number(Number {
            value: sum,
            unit: None,
        }))
    });

    // Register a max function
    functions.register("max", |args| {
        if args.is_empty() {
            return Err(EvalError::FunctionError(
                "max requires at least one argument".to_string(),
            ));
        }
        let max_val = args
            .iter()
            .map(|v| v.to_number())
            .fold(f64::NEG_INFINITY, f64::max);
        Ok(Value::Number(Number {
            value: max_val,
            unit: None,
        }))
    });

    // Register a logical AND function
    functions.register("all", |args| {
        let all_true = args.iter().all(|v| v.to_bool());
        Ok(Value::Boolean(Boolean { value: all_true }))
    });

    context.insert(
        "x".to_string(),
        Value::Number(Number {
            value: 10.0,
            unit: None,
        }),
    );
    context.insert(
        "y".to_string(),
        Value::Number(Number {
            value: 20.0,
            unit: None,
        }),
    );
    context.insert(
        "z".to_string(),
        Value::Number(Number {
            value: 15.0,
            unit: None,
        }),
    );

    let test_exprs = vec![
        "sum(x, y, z)",
        "max(x, y, z)",
        "all(x > 5, y < 30, z >= 10)",
    ];

    for expr_str in test_exprs {
        if let Ok((_, expr)) = parse_expression(expr_str) {
            match evaluate(&expr, &context, &functions) {
                Ok(result) => {
                    println!("   {} = {}", expr_str, result);
                }
                Err(e) => println!("   {} -> Error: {}", expr_str, e),
            }
        }
    }
    println!();

    // Example 6: Rule evaluation
    println!("6. Rule Evaluation");
    let mut context = Context::new();
    context.insert(
        "age".to_string(),
        Value::Number(Number {
            value: 45.0,
            unit: None,
        }),
    );
    context.insert(
        "nyha".to_string(),
        Value::Number(Number {
            value: 3.0,
            unit: None,
        }),
    );

    let functions = FunctionRegistry::new();

    let rules_text = r#"
age_valid: age >= 35 and age <= 88
nyha_valid: nyha >= 1 and nyha <= 4
nyha_binary: nyha >= 3
"#;

    if let Ok(rules) = parse_rules(rules_text) {
        println!("   Context: age=45, nyha=3");
        println!("   Evaluating {} rules:", rules.len());
        for rule in &rules {
            match evaluate_rule(rule, &context, &functions) {
                Ok(result) => {
                    println!("   - {}: {} -> {}", rule.identifier.name, result, result.to_bool());
                }
                Err(e) => println!("   - {}: Error: {}", rule.identifier.name, e),
            }
        }
    }
    println!();

    // Example 7: Operator precedence
    println!("7. Operator Precedence");
    let precedence_tests = vec![
        ("2 + 3 * 4", "Should be 14 (3*4 first)"),
        ("10 - 2 * 3", "Should be 4 (2*3 first)"),
        ("2 ^ 3 ^ 2", "Should be 512 (right-associative)"),
        ("5 > 3 and 10 < 20", "Should be true"),
    ];

    let context = Context::new();
    let functions = FunctionRegistry::new();

    for (expr_str, explanation) in precedence_tests {
        if let Ok((_, expr)) = parse_expression(expr_str) {
            match evaluate(&expr, &context, &functions) {
                Ok(result) => {
                    println!("   {} = {} ({})", expr_str, result, explanation);
                }
                Err(e) => println!("   {} -> Error: {}", expr_str, e),
            }
        }
    }
    println!();

    // Example 8: Complex medical scoring rule
    println!("8. Complex Medical Scoring Rule");
    let mut context = Context::new();
    context.insert("age".to_string(), Value::Number(Number { value: 65.0, unit: None }));
    context.insert("lvef".to_string(), Value::Number(Number { value: 35.0, unit: None }));
    context.insert("sodium".to_string(), Value::Number(Number { value: 138.0, unit: None }));
    context.insert("nyha".to_string(), Value::Number(Number { value: 3.0, unit: None }));
    
    let functions = FunctionRegistry::new();

    let rule_text = "model_applicable: age >= 35 and age <= 88 and lvef >= 10 and lvef <= 71 and sodium >= 130 and sodium <= 147 and nyha >= 1 and nyha <= 4";
    
    if let Ok((_, rule)) = rs_parser::parse_rule(rule_text) {
        println!("   Rule: {}", rule.identifier.name);
        println!("   Context: age=65, lvef=35, sodium=138, nyha=3");
        match evaluate_rule(&rule, &context, &functions) {
            Ok(result) => {
                println!("   Result: {} (all parameters valid: {})", result, result.to_bool());
            }
            Err(e) => println!("   Error: {}", e),
        }
    }
    println!();

    println!("=== All Examples Complete ===");
}
