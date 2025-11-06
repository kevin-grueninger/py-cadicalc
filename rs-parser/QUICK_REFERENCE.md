# Quick Reference Guide

## Installation

Add to your `Cargo.toml`:

```toml
[dependencies]
rs-parser = { path = "../rs-parser" }
```

Or use it directly:

```bash
cargo add --path /path/to/rs-parser
```

## Common Patterns

### Parse a Simple Expression

```rust
use rs_parser::parse_expression;

let input = "age >= 35 and age <= 88";
let (remaining, expr) = parse_expression(input)?;
```

### Parse and Evaluate

```rust
use rs_parser::{parse_expression, evaluate, Context, FunctionRegistry, Value, Number};
use std::collections::HashMap;

// Set up context
let mut context = Context::new();
context.insert("age".to_string(), Value::Number(Number { value: 45.0, unit: None }));

// Create function registry
let functions = FunctionRegistry::new();

// Parse and evaluate
let (_, expr) = parse_expression("age >= 35 and age <= 88")?;
let result = evaluate(&expr, &context, &functions)?;
println!("Result: {}", result.to_bool());
```

### Parse Multiple Rules from File

```rust
use rs_parser::parse_rules;
use std::fs;

let content = fs::read_to_string("rules.txt")?;
let rules = parse_rules(&content)?;

for rule in rules {
    println!("Rule: {} = {}", rule.identifier.name, rule.expression);
}
```

### Register Custom Functions

```rust
use rs_parser::{FunctionRegistry, Value, Number, EvalError};

let mut registry = FunctionRegistry::new();

// Simple sum function
registry.register("sum", |args| {
    let sum: f64 = args.iter().map(|v| v.to_number()).sum();
    Ok(Value::Number(Number { value: sum, unit: None }))
});

// Max function with error handling
registry.register("max", |args| {
    if args.is_empty() {
        return Err(EvalError::FunctionError("max needs arguments".to_string()));
    }
    let max = args.iter().map(|v| v.to_number()).fold(f64::NEG_INFINITY, f64::max);
    Ok(Value::Number(Number { value: max, unit: None }))
});

// Logical function
registry.register("all", |args| {
    let result = args.iter().all(|v| v.to_bool());
    Ok(Value::Boolean(Boolean { value: result }))
});
```

### Working with Units

```rust
use rs_parser::{parse_number, Unit, SiUnit, SiPrefix, SiUnitLiteral};

// Parse number with unit
let (_, number) = parse_number("5.2kg")?;
assert_eq!(number.value, 5.2);

// Convert to base unit
let base_value = number.to_base_value();
assert_eq!(base_value, 5200.0); // grams

// Manual unit creation
let weight = Number {
    value: 100.0,
    unit: Some(Unit::Si(SiUnit {
        prefix: Some(SiPrefix::Kilo),
        unit: SiUnitLiteral::Gram,
    })),
};
```

### Error Handling

```rust
use rs_parser::{parse_expression, EvalError};

match parse_expression("invalid syntax {{") {
    Ok((_, expr)) => println!("Parsed: {}", expr),
    Err(e) => eprintln!("Parse error: {:?}", e),
}

match evaluate(&expr, &context, &functions) {
    Ok(value) => println!("Result: {}", value),
    Err(EvalError::UndefinedIdentifier(name)) => {
        eprintln!("Undefined variable: {}", name);
    }
    Err(EvalError::DivisionByZero) => {
        eprintln!("Division by zero!");
    }
    Err(e) => eprintln!("Evaluation error: {}", e),
}
```

### Batch Rule Evaluation

```rust
use rs_parser::{parse_rules, evaluate_rule, Context, FunctionRegistry};
use std::collections::HashMap;

// Load rules
let rules = parse_rules(include_str!("rules.txt"))?;

// Prepare context
let mut context = Context::new();
context.insert("age".to_string(), Value::Number(Number { value: 45.0, unit: None }));
context.insert("lvef".to_string(), Value::Number(Number { value: 55.0, unit: None }));

let functions = FunctionRegistry::new();

// Evaluate all rules
let mut results = HashMap::new();
for rule in &rules {
    match evaluate_rule(rule, &context, &functions) {
        Ok(value) => {
            results.insert(rule.identifier.name.clone(), value);
        }
        Err(e) => {
            eprintln!("Error evaluating {}: {}", rule.identifier.name, e);
        }
    }
}

// Check results
for (name, value) in results {
    println!("{}: {}", name, value.to_bool());
}
```

## Supported Syntax

### Numbers
- Integer: `42`, `0`, `-15`
- Float: `3.14`, `0.5`, `-2.718`
- Scientific: Not yet supported (can be added)

### Units
- SI prefixes: `n`, `µ`, `u`, `m`, `d`, `a`, `h`, `k`, `M`, `G`, `T`, `E`, `Y`
- SI units: `g`, `L`, `m`
- Time: `s`, `min`, `h`, `d`, `a`
- Examples: `5kg`, `100ms`, `3.5h`, `42µL`

### Identifiers
- Simple: `age`, `weight`, `score`
- Dotted: `patient.age`, `lab.sodium`, `biomarker.ntprobnp`

### Operators
- Arithmetic: `+`, `-`, `*`, `/`, `^`, `%`
- Comparison: `<`, `>`, `<=`, `>=`, `==`
- Logical: `and`, `&`, `or`, `|`
- Unary: `-`, `+`, `not`, `!`, `~`

### Function Calls
```
function_name(arg1, arg2, arg3)
sum(1, 2, 3)
max(age, weight, height)
```

### Rules
```
rule_name: expression
age_valid: age >= 35 and age <= 88
```

### Comments
```
# This is a comment
age_valid: age >= 35  # inline comments not supported yet
```

## Performance Tips

1. **Reuse registries**: Create FunctionRegistry once, use many times
2. **Avoid cloning**: Pass references where possible
3. **Batch operations**: Parse all rules at once, evaluate in batch
4. **Pre-compile**: Parse rules once, evaluate many times with different contexts
5. **Use release builds**: `cargo build --release` for production

## Common Errors

### Parse Error
```
Err(ErrorTree::Base { ... })
```
**Solution**: Check syntax, ensure proper operator spacing

### Undefined Identifier
```
Err(EvalError::UndefinedIdentifier("age"))
```
**Solution**: Add variable to context before evaluation

### Type Mismatch
```
Err(EvalError::TypeMismatch("Cannot compare string with number"))
```
**Solution**: Ensure compatible types in operations

### Unknown Function
```
Err(EvalError::UnknownFunction("myFunc"))
```
**Solution**: Register function in FunctionRegistry before use

## Testing Your Code

```rust
#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_my_rule() {
        let mut context = Context::new();
        context.insert("age".to_string(), Value::Number(Number { value: 45.0, unit: None }));
        
        let functions = FunctionRegistry::new();
        let (_, expr) = parse_expression("age >= 35").unwrap();
        let result = evaluate(&expr, &context, &functions).unwrap();
        
        assert_eq!(result.to_bool(), true);
    }
}
```

## Debugging

Enable debug output:
```rust
println!("Expression: {:?}", expr);
println!("Context: {:?}", context);
println!("Result: {:?}", result);
```

Pretty print:
```rust
println!("Expression: {}", expr);  // Uses Display trait
```

## Integration with Existing Code

### From Python
Export rules from Python, parse in Rust:

```python
# Python: export rules
with open("rules.txt", "w") as f:
    for rule in rules:
        f.write(f"{rule.ident}: {rule.expr}\n")
```

```rust
// Rust: import and use
let rules = parse_rules(&fs::read_to_string("rules.txt")?)?;
```

### FFI (Foreign Function Interface)
For calling from Python/C:

```rust
#[no_mangle]
pub extern "C" fn parse_and_evaluate(
    rule_text: *const c_char,
    // ... more params
) -> c_double {
    // Implementation
}
```

## Further Reading

- [nom documentation](https://docs.rs/nom/)
- [nom-supreme documentation](https://docs.rs/nom-supreme/)
- [Rust Book](https://doc.rust-lang.org/book/)
- [Project README](README.md)
- [Technical Summary](TECHNICAL_SUMMARY.md)
