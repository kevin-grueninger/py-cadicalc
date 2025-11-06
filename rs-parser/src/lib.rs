//! A high-performance parser for mathematical and logical expressions with SI units
//! 
//! This parser supports:
//! - Numbers with SI prefixes (n, µ, m, k, M, G, etc.) and units (g, L, m, s, min, h, d, a)
//! - Boolean values (true/false)
//! - Identifiers with dot notation (e.g., `foo.bar.baz`)
//! - Function calls with arguments
//! - Binary operations with proper precedence: arithmetic > comparison > logical
//! - Unary operations (-, +, not, ~)
//! - Rules: `identifier: expression`
//! - Comments starting with #

pub mod ast;
pub mod evaluator;
pub mod parser;
pub mod python_compat;

pub use ast::*;
pub use evaluator::*;
pub use parser::*;

use pyo3::prelude::*;
use pyo3::types::PyList;

/// Parse a rule string and return a list of Python-compatible Rule objects
#[pyfunction]
fn parse_rules_string(py: Python, rule_string: String) -> PyResult<Py<PyList>> {
    // Parse the rules using our Rust parser
    let rules = parser::parse_rules(&rule_string)
        .map_err(|e| PyErr::new::<pyo3::exceptions::PyValueError, _>(format!("Parse error: {}", e)))?;
    
    // Convert to Python objects
    let py_list = PyList::empty_bound(py);
    for rule in rules {
        let py_rule = python_compat::convert_rule_to_py(&rule, py)?;
        py_list.append(py_rule)?;
    }
    
    Ok(py_list.unbind())
}

/// A Python module implemented in Rust
#[pymodule]
fn rs_parser(_py: Python, m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(parse_rules_string, m)?)?;
    
    // Register all the Python-compatible classes
    m.add_class::<python_compat::PyIdentifier>()?;
    m.add_class::<python_compat::PySiUnit>()?;
    m.add_class::<python_compat::PyTimeUnit>()?;
    m.add_class::<python_compat::PyUnit>()?;
    m.add_class::<python_compat::PyNumber>()?;
    m.add_class::<python_compat::PyBoolean>()?;
    m.add_class::<python_compat::PyFunctionCall>()?;
    m.add_class::<python_compat::PyExpression>()?;
    m.add_class::<python_compat::PyUnaryExpression>()?;
    m.add_class::<python_compat::PyRule>()?;
    m.add_class::<python_compat::RuleFunction>()?;
    m.add_class::<python_compat::PackedRuleFunction>()?;
    Ok(())
}

//RuleFunction = Callable[..., float | bool] -> rs closure

type RuleFunction = Box<dyn Fn(&[Value]) -> PyResult<Value>>;

struct PackedRuleFunction{
    identifier: Identifier,
    func: RuleFunction,
    parameters: Vec<String>,
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_number_parsing() {
        let input = "42.5kg";
        let result = parse_number(input);
        assert!(result.is_ok());
        
        let (remaining, number) = result.unwrap();
        assert_eq!(remaining, "");
        assert_eq!(number.value, 42.5);
    }

    #[test]
    fn test_identifier_parsing() {
        let input = "foo.bar.baz";
        let result = parse_identifier(input);
        assert!(result.is_ok());
        
        let (remaining, ident) = result.unwrap();
        assert_eq!(remaining, "");
        assert_eq!(ident.name, "foo.bar.baz");
    }

    #[test]
    fn test_expression_parsing() {
        let input = "5 + 3 * 2";
        let result = parse_expression(input);
        assert!(result.is_ok());
    }

    #[test]
    fn test_rule_parsing() {
        let input = "age_valid: age >= 35 and age <= 88";
        let result = parse_rule(input);
        assert!(result.is_ok());
        
        let (remaining, rule) = result.unwrap();
        assert_eq!(remaining, "");
        assert_eq!(rule.identifier.name, "age_valid");
    }

    #[test]
    fn test_multiple_rules() {
        let input = r#"
# Comment line
age_valid: age >= 35 and age <= 88

lvef_valid: lvef >= 10 and lvef <= 71
"#;
        let result = parse_rules(input);
        assert!(result.is_ok());
        
        let rules = result.unwrap();
        assert_eq!(rules.len(), 2);
    }

    #[test]
    fn test_function_call() {
        let input = "sum(1, 2, 3)";
        let result = parse_function_call(input);
        assert!(result.is_ok());
        
        let (remaining, func_call) = result.unwrap();
        assert_eq!(remaining, "");
        assert_eq!(func_call.name, "sum");
        assert_eq!(func_call.args.len(), 3);
    }
}
