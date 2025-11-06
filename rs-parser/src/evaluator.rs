//! Expression evaluator with support for variable substitution and function calls
//!
//! This module provides evaluation logic for parsed expressions, including:
//! - Arithmetic operations with unit conversions
//! - Comparison operations
//! - Logical operations
//! - Function call execution through a registry
//! - Variable resolution from a context

use std::collections::HashMap;
use thiserror::Error;

use crate::ast::*;

/// Error types for evaluation
#[derive(Debug, Error, PartialEq)]
pub enum EvalError {
    #[error("Undefined identifier: {0}")]
    UndefinedIdentifier(String),

    #[error("Type mismatch in operation: {0}")]
    TypeMismatch(String),

    #[error("Division by zero")]
    DivisionByZero,

    #[error("Unknown function: {0}")]
    UnknownFunction(String),

    #[error("Function error: {0}")]
    FunctionError(String),

    #[error("Invalid argument: {0}")]
    InvalidArgument(String),

    #[error("Incompatible units: {0}")]
    IncompatibleUnits(String),

    #[error("Invalid operation: {0}")]
    InvalidOperation(String),
}

/// Evaluation result can be a number or boolean
#[derive(Debug, Clone, PartialEq)]
pub enum Value {
    Number(Number),
    Boolean(Boolean),
}

impl Value {
    /// Convert to boolean (for logical operations)
    pub fn to_bool(&self) -> bool {
        match self {
            Value::Boolean(b) => b.value,
            Value::Number(n) => n.value != 0.0,
        }
    }

    /// Convert to numeric value (for arithmetic)
    pub fn to_number(&self) -> f64 {
        match self {
            Value::Number(n) => n.value,
            Value::Boolean(b) => b.to_number(),
        }
    }

    /// Get the underlying number if this is a number value
    pub fn as_number(&self) -> Option<&Number> {
        match self {
            Value::Number(n) => Some(n),
            _ => None,
        }
    }
}

impl std::fmt::Display for Value {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        match self {
            Value::Number(n) => write!(f, "{}", n),
            Value::Boolean(b) => write!(f, "{}", b),
        }
    }
}

/// Context for variable resolution
pub type Context = HashMap<String, Value>;

/// Function signature for custom functions
pub type FunctionImpl = fn(&[Value]) -> Result<Value, EvalError>;

/// Registry for custom functions
#[derive(Default)]
pub struct FunctionRegistry {
    functions: HashMap<String, FunctionImpl>,
}

impl FunctionRegistry {
    /// Create a new function registry with built-in functions
    pub fn new() -> Self {
        let mut registry = Self::default();
        
        // Register built-in functions
        registry.register("min", builtin_min as FunctionImpl);
        registry.register("max", builtin_max as FunctionImpl);
        
        registry
    }

    /// Register a function
    pub fn register(&mut self, name: impl Into<String>, func: FunctionImpl) {
        self.functions.insert(name.into(), func);
    }

    /// Call a registered function
    pub fn call(&self, name: &str, args: &[Value]) -> Result<Value, EvalError> {
        let func = self.functions
            .get(name)
            .ok_or_else(|| EvalError::UnknownFunction(name.to_string()))?;
        func(args)
    }

    /// Check if a function is registered
    pub fn has_function(&self, name: &str) -> bool {
        self.functions.contains_key(name)
    }
}

/// Built-in min function
fn builtin_min(args: &[Value]) -> Result<Value, EvalError> {
    if args.is_empty() {
        return Err(EvalError::InvalidArgument("min requires at least one argument".to_string()));
    }
    
    let min_val = args.iter()
        .map(|v| v.to_number())
        .fold(f64::INFINITY, f64::min);
    
    Ok(Value::Number(Number {
        value: min_val,
        unit: None,
    }))
}

/// Built-in max function
fn builtin_max(args: &[Value]) -> Result<Value, EvalError> {
    if args.is_empty() {
        return Err(EvalError::InvalidArgument("max requires at least one argument".to_string()));
    }
    
    let max_val = args.iter()
        .map(|v| v.to_number())
        .fold(f64::NEG_INFINITY, f64::max);
    
    Ok(Value::Number(Number {
        value: max_val,
        unit: None,
    }))
}

/// Evaluator for expressions
pub struct Evaluator<'a> {
    context: &'a Context,
    functions: &'a FunctionRegistry,
}

impl<'a> Evaluator<'a> {
    /// Create a new evaluator with given context and function registry
    pub fn new(context: &'a Context, functions: &'a FunctionRegistry) -> Self {
        Self { context, functions }
    }

    /// Evaluate an expression
    pub fn eval(&self, expr: &Expr) -> Result<Value, EvalError> {
        match expr {
            Expr::Number(n) => Ok(Value::Number(n.clone())),
            Expr::Boolean(b) => Ok(Value::Boolean(b.clone())),
            
            Expr::Identifier(ident) => {
                self.context
                    .get(&ident.name)
                    .cloned()
                    .ok_or_else(|| EvalError::UndefinedIdentifier(ident.name.clone()))
            }

            Expr::FunctionCall(func_call) => self.eval_function_call(func_call),

            Expr::Unary { op, operand } => self.eval_unary(op, operand),

            Expr::Binary { left, op, right } => self.eval_binary(left, op, right),

            Expr::Ternary { condition, true_expr, false_expr } => {
                let cond_val = self.eval(condition)?;
                if cond_val.to_bool() {
                    self.eval(true_expr)
                } else {
                    self.eval(false_expr)
                }
            }
        }
    }

    /// Evaluate a function call
    fn eval_function_call(&self, func_call: &FunctionCall) -> Result<Value, EvalError> {
        // Evaluate all arguments first
        let args: Result<Vec<_>, _> = func_call.args.iter().map(|arg| self.eval(arg)).collect();
        let args = args?;

        // Call the function through the registry
        self.functions.call(&func_call.name, &args)
    }

    /// Evaluate a unary expression
    fn eval_unary(&self, op: &UnaryOp, operand: &Expr) -> Result<Value, EvalError> {
        let val = self.eval(operand)?;

        match op {
            UnaryOp::Negate => {
                let num = val.to_number();
                let unit = val.as_number().and_then(|n| n.unit.clone());
                Ok(Value::Number(Number {
                    value: -num,
                    unit,
                }))
            }
            UnaryOp::Plus => Ok(val),
            UnaryOp::Not | UnaryOp::BitwiseNot => {
                Ok(Value::Boolean(Boolean { value: !val.to_bool() }))
            }
        }
    }

    /// Evaluate a binary expression
    fn eval_binary(&self, left: &Expr, op: &BinaryOp, right: &Expr) -> Result<Value, EvalError> {
        let left_val = self.eval(left)?;
        let right_val = self.eval(right)?;

        match op {
            // Arithmetic operations
            BinaryOp::Add => self.eval_add(left_val, right_val),
            BinaryOp::Subtract => self.eval_subtract(left_val, right_val),
            BinaryOp::Multiply => self.eval_multiply(left_val, right_val),
            BinaryOp::Divide => self.eval_divide(left_val, right_val),
            BinaryOp::Power => self.eval_power(left_val, right_val),
            BinaryOp::Modulo => self.eval_modulo(left_val, right_val),

            // Comparison operations
            BinaryOp::LessThan => self.eval_comparison(left_val, right_val, |a, b| a < b),
            BinaryOp::GreaterThan => self.eval_comparison(left_val, right_val, |a, b| a > b),
            BinaryOp::LessEqual => self.eval_comparison(left_val, right_val, |a, b| a <= b),
            BinaryOp::GreaterEqual => self.eval_comparison(left_val, right_val, |a, b| a >= b),
            BinaryOp::Equal => self.eval_comparison(left_val, right_val, |a, b| (a - b).abs() < f64::EPSILON),
            BinaryOp::NotEqual => self.eval_comparison(left_val, right_val, |a, b| (a - b).abs() >= f64::EPSILON),

            // Logical operations
            BinaryOp::And => Ok(Value::Boolean(Boolean {
                value: left_val.to_bool() && right_val.to_bool(),
            })),
            BinaryOp::Or => Ok(Value::Boolean(Boolean {
                value: left_val.to_bool() || right_val.to_bool(),
            })),
        }
    }

    /// Convert values to comparable base values (handling units)
    fn to_comparable_values(&self, left: &Value, right: &Value) -> Result<(f64, f64), EvalError> {
        let left_num = left.to_number();
        let right_num = right.to_number();

        // If both have units, convert to base units
        if let (Some(left_n), Some(right_n)) = (left.as_number(), right.as_number()) {
            if left_n.unit.is_some() && right_n.unit.is_some() {
                return Ok((left_n.to_base_value(), right_n.to_base_value()));
            }
        }

        Ok((left_num, right_num))
    }

    /// Evaluate addition
    fn eval_add(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        // Check if both have same unit - if so, add directly without conversion
        if let (Some(left_n), Some(right_n)) = (left.as_number(), right.as_number()) {
            if left_n.unit == right_n.unit {
                return Ok(Value::Number(Number {
                    value: left_n.value + right_n.value,
                    unit: left_n.unit.clone(),
                }));
            }
        }
        
        // Different units or no units - convert to base for comparison
        let (left_val, right_val) = self.to_comparable_values(&left, &right)?;
        let result = left_val + right_val;

        // Preserve unit from left operand if present
        let unit = left.as_number().and_then(|n| n.unit.clone());

        Ok(Value::Number(Number {
            value: result,
            unit,
        }))
    }

    /// Evaluate subtraction
    fn eval_subtract(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        // Check if both have same unit - if so, subtract directly without conversion
        if let (Some(left_n), Some(right_n)) = (left.as_number(), right.as_number()) {
            if left_n.unit == right_n.unit {
                return Ok(Value::Number(Number {
                    value: left_n.value - right_n.value,
                    unit: left_n.unit.clone(),
                }));
            }
        }
        
        // Different units or no units - convert to base for comparison
        let (left_val, right_val) = self.to_comparable_values(&left, &right)?;
        let result = left_val - right_val;

        // Preserve unit from left operand if present
        let unit = left.as_number().and_then(|n| n.unit.clone());

        Ok(Value::Number(Number {
            value: result,
            unit,
        }))
    }

    /// Evaluate multiplication
    fn eval_multiply(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        let result = left.to_number() * right.to_number();
        Ok(Value::Number(Number {
            value: result,
            unit: None,
        }))
    }

    /// Evaluate division
    fn eval_divide(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        let right_val = right.to_number();
        // Allow division by zero - returns infinity
        let result = left.to_number() / right_val;
        Ok(Value::Number(Number {
            value: result,
            unit: None,
        }))
    }

    /// Evaluate power
    fn eval_power(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        let result = left.to_number().powf(right.to_number());
        Ok(Value::Number(Number {
            value: result,
            unit: None,
        }))
    }

    /// Evaluate modulo
    fn eval_modulo(&self, left: Value, right: Value) -> Result<Value, EvalError> {
        let right_val = right.to_number();
        // Allow modulo by zero - returns NaN
        let result = left.to_number() % right_val;
        Ok(Value::Number(Number {
            value: result,
            unit: None,
        }))
    }

    /// Evaluate comparison
    fn eval_comparison<F>(&self, left: Value, right: Value, cmp: F) -> Result<Value, EvalError>
    where
        F: Fn(f64, f64) -> bool,
    {
        let (left_val, right_val) = self.to_comparable_values(&left, &right)?;
        Ok(Value::Boolean(Boolean {
            value: cmp(left_val, right_val),
        }))
    }
}

/// Convenience function to evaluate an expression with context and functions
pub fn evaluate(
    expr: &Expr,
    context: &Context,
    functions: &FunctionRegistry,
) -> Result<Value, EvalError> {
    let evaluator = Evaluator::new(context, functions);
    evaluator.eval(expr)
}

/// Convenience function to evaluate a rule
pub fn evaluate_rule(
    rule: &Rule,
    context: &Context,
    functions: &FunctionRegistry,
) -> Result<Value, EvalError> {
    evaluate(&rule.expression, context, functions)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_arithmetic() {
        let context = Context::new();
        let functions = FunctionRegistry::new();

        let expr = Expr::Binary {
            left: Box::new(Expr::Number(Number {
                value: 5.0,
                unit: None,
            })),
            op: BinaryOp::Add,
            right: Box::new(Expr::Number(Number {
                value: 3.0,
                unit: None,
            })),
        };

        let result = evaluate(&expr, &context, &functions).unwrap();
        assert_eq!(result.to_number(), 8.0);
    }

    #[test]
    fn test_precedence() {
        // 2 + 3 * 4 = 14
        let context = Context::new();
        let functions = FunctionRegistry::new();

        let expr = Expr::Binary {
            left: Box::new(Expr::Number(Number {
                value: 2.0,
                unit: None,
            })),
            op: BinaryOp::Add,
            right: Box::new(Expr::Binary {
                left: Box::new(Expr::Number(Number {
                    value: 3.0,
                    unit: None,
                })),
                op: BinaryOp::Multiply,
                right: Box::new(Expr::Number(Number {
                    value: 4.0,
                    unit: None,
                })),
            }),
        };

        let result = evaluate(&expr, &context, &functions).unwrap();
        assert_eq!(result.to_number(), 14.0);
    }

    #[test]
    fn test_variable_resolution() {
        let mut context = Context::new();
        context.insert(
            "age".to_string(),
            Value::Number(Number {
                value: 45.0,
                unit: None,
            }),
        );

        let functions = FunctionRegistry::new();

        let expr = Expr::Binary {
            left: Box::new(Expr::Identifier(Identifier {
                name: "age".to_string(),
            })),
            op: BinaryOp::GreaterEqual,
            right: Box::new(Expr::Number(Number {
                value: 35.0,
                unit: None,
            })),
        };

        let result = evaluate(&expr, &context, &functions).unwrap();
        assert_eq!(result.to_bool(), true);
    }

    #[test]
    fn test_logical_operations() {
        let mut context = Context::new();
        context.insert(
            "age".to_string(),
            Value::Number(Number {
                value: 45.0,
                unit: None,
            }),
        );

        let functions = FunctionRegistry::new();

        // age >= 35 and age <= 88
        let expr = Expr::Binary {
            left: Box::new(Expr::Binary {
                left: Box::new(Expr::Identifier(Identifier {
                    name: "age".to_string(),
                })),
                op: BinaryOp::GreaterEqual,
                right: Box::new(Expr::Number(Number {
                    value: 35.0,
                    unit: None,
                })),
            }),
            op: BinaryOp::And,
            right: Box::new(Expr::Binary {
                left: Box::new(Expr::Identifier(Identifier {
                    name: "age".to_string(),
                })),
                op: BinaryOp::LessEqual,
                right: Box::new(Expr::Number(Number {
                    value: 88.0,
                    unit: None,
                })),
            }),
        };

        let result = evaluate(&expr, &context, &functions).unwrap();
        assert_eq!(result.to_bool(), true);
    }

    #[test]
    fn test_function_call() {
        let context = Context::new();
        let mut functions = FunctionRegistry::new();

        // Register a simple sum function
        functions.register("sum", |args| {
            let sum: f64 = args.iter().map(|v| v.to_number()).sum();
            Ok(Value::Number(Number {
                value: sum,
                unit: None,
            }))
        });

        let expr = Expr::FunctionCall(FunctionCall {
            name: "sum".to_string(),
            args: vec![
                Expr::Number(Number {
                    value: 1.0,
                    unit: None,
                }),
                Expr::Number(Number {
                    value: 2.0,
                    unit: None,
                }),
                Expr::Number(Number {
                    value: 3.0,
                    unit: None,
                }),
            ],
        });

        let result = evaluate(&expr, &context, &functions).unwrap();
        assert_eq!(result.to_number(), 6.0);
    }

    #[test]
    fn test_unit_conversion() {
        let context = Context::new();
        let functions = FunctionRegistry::new();

        // 5kg (converts to 5000g in base unit)
        let expr = Expr::Number(Number {
            value: 5.0,
            unit: Some(Unit::Si(SiUnit {
                prefix: Some(SiPrefix::Kilo),
                unit: SiUnitLiteral::Gram,
            })),
        });

        let result = evaluate(&expr, &context, &functions).unwrap();
        if let Value::Number(n) = result {
            assert_eq!(n.to_base_value(), 5000.0);
        } else {
            panic!("Expected number");
        }
    }
}
