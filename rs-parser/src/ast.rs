//! Abstract Syntax Tree definitions for the parser
//!
//! This module defines all data structures representing parsed elements:
//! - Identifiers
//! - Numbers with SI/time units
//! - Booleans
//! - Expressions (binary and unary)
//! - Function calls
//! - Rules

use std::fmt;

/// SI prefix for metric units
#[derive(Debug, Clone, PartialEq)]
pub enum SiPrefix {
    Nano,      // n = 1e-9
    Micro,     // µ/u = 1e-6
    Milli,     // m = 1e-3
    Deci,      // d = 1e-1
    Atto,      // a = 1e-18
    Hecto,     // h = 1e2
    Kilo,      // k = 1e3
    Mega,      // M = 1e6
    Giga,      // G = 1e9
    Tera,      // T = 1e12
    Exa,       // E = 1e18
    Yotta,     // Y = 1e24
}

impl SiPrefix {
    /// Get the conversion factor for this prefix
    pub fn factor(&self) -> f64 {
        match self {
            SiPrefix::Nano => 1e-9,
            SiPrefix::Micro => 1e-6,
            SiPrefix::Milli => 1e-3,
            SiPrefix::Deci => 1e-1,
            SiPrefix::Atto => 1e-18,
            SiPrefix::Hecto => 1e2,
            SiPrefix::Kilo => 1e3,
            SiPrefix::Mega => 1e6,
            SiPrefix::Giga => 1e9,
            SiPrefix::Tera => 1e12,
            SiPrefix::Exa => 1e18,
            SiPrefix::Yotta => 1e24,
        }
    }

    /// Parse an SI prefix from a string
    pub fn from_str(s: &str) -> Option<Self> {
        match s {
            "n" => Some(SiPrefix::Nano),
            "µ" | "u" => Some(SiPrefix::Micro),
            "m" => Some(SiPrefix::Milli),
            "d" => Some(SiPrefix::Deci),
            "a" => Some(SiPrefix::Atto),
            "h" => Some(SiPrefix::Hecto),
            "k" => Some(SiPrefix::Kilo),
            "M" => Some(SiPrefix::Mega),
            "G" => Some(SiPrefix::Giga),
            "T" => Some(SiPrefix::Tera),
            "E" => Some(SiPrefix::Exa),
            "Y" => Some(SiPrefix::Yotta),
            _ => None,
        }
    }
}

impl fmt::Display for SiPrefix {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let symbol = match self {
            SiPrefix::Nano => "n",
            SiPrefix::Micro => "µ",
            SiPrefix::Milli => "m",
            SiPrefix::Deci => "d",
            SiPrefix::Atto => "a",
            SiPrefix::Hecto => "h",
            SiPrefix::Kilo => "k",
            SiPrefix::Mega => "M",
            SiPrefix::Giga => "G",
            SiPrefix::Tera => "T",
            SiPrefix::Exa => "E",
            SiPrefix::Yotta => "Y",
        };
        write!(f, "{}", symbol)
    }
}

/// SI unit literal (g, L, m)
#[derive(Debug, Clone, PartialEq)]
pub enum SiUnitLiteral {
    Gram,   // g
    Liter,  // L
    Meter,  // m
}

impl fmt::Display for SiUnitLiteral {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let symbol = match self {
            SiUnitLiteral::Gram => "g",
            SiUnitLiteral::Liter => "L",
            SiUnitLiteral::Meter => "m",
        };
        write!(f, "{}", symbol)
    }
}

/// Time unit literal (s, min, h, d, a)
#[derive(Debug, Clone, PartialEq)]
pub enum TimeLiteral {
    Second,  // s
    Minute,  // min
    Hour,    // h
    Day,     // d
    Year,    // a (annum)
}

impl TimeLiteral {
    /// Convert time to seconds
    pub fn to_seconds(&self, value: f64) -> f64 {
        match self {
            TimeLiteral::Second => value,
            TimeLiteral::Minute => value * 60.0,
            TimeLiteral::Hour => value * 3600.0,
            TimeLiteral::Day => value * 86400.0,
            TimeLiteral::Year => value * 31536000.0,
        }
    }
}

impl fmt::Display for TimeLiteral {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let symbol = match self {
            TimeLiteral::Second => "s",
            TimeLiteral::Minute => "min",
            TimeLiteral::Hour => "h",
            TimeLiteral::Day => "d",
            TimeLiteral::Year => "a",
        };
        write!(f, "{}", symbol)
    }
}

/// SI unit with optional prefix
#[derive(Debug, Clone, PartialEq)]
pub struct SiUnit {
    pub prefix: Option<SiPrefix>,
    pub unit: SiUnitLiteral,
}

impl fmt::Display for SiUnit {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if let Some(prefix) = &self.prefix {
            write!(f, "{}{}", prefix, self.unit)
        } else {
            write!(f, "{}", self.unit)
        }
    }
}

/// Time unit (can be prefixed for seconds only)
#[derive(Debug, Clone, PartialEq)]
pub enum TimeUnit {
    Simple(TimeLiteral),
    Prefixed { prefix: SiPrefix, unit: TimeLiteral },
}

impl fmt::Display for TimeUnit {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            TimeUnit::Simple(lit) => write!(f, "{}", lit),
            TimeUnit::Prefixed { prefix, unit } => write!(f, "{}{}", prefix, unit),
        }
    }
}

/// Unit (either SI or time)
#[derive(Debug, Clone, PartialEq)]
pub enum Unit {
    Si(SiUnit),
    Time(TimeUnit),
}

impl fmt::Display for Unit {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Unit::Si(si) => write!(f, "{}", si),
            Unit::Time(time) => write!(f, "{}", time),
        }
    }
}

/// Identifier (e.g., `age`, `foo.bar`)
#[derive(Debug, Clone, PartialEq)]
pub struct Identifier {
    pub name: String,
}

impl fmt::Display for Identifier {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.name)
    }
}

/// Number with optional unit
#[derive(Debug, Clone, PartialEq)]
pub struct Number {
    pub value: f64,
    pub unit: Option<Unit>,
}

impl Number {
    /// Convert to base unit value
    pub fn to_base_value(&self) -> f64 {
        match &self.unit {
            None => self.value,
            Some(Unit::Si(si_unit)) => {
                if let Some(prefix) = &si_unit.prefix {
                    self.value * prefix.factor()
                } else {
                    self.value
                }
            }
            Some(Unit::Time(time_unit)) => match time_unit {
                TimeUnit::Simple(lit) => lit.to_seconds(self.value),
                TimeUnit::Prefixed { prefix, unit } => {
                    unit.to_seconds(self.value * prefix.factor())
                }
            },
        }
    }
}

impl fmt::Display for Number {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        if let Some(unit) = &self.unit {
            write!(f, "{}{}", self.value, unit)
        } else {
            write!(f, "{}", self.value)
        }
    }
}

/// Boolean value
#[derive(Debug, Clone, PartialEq)]
pub struct Boolean {
    pub value: bool,
}

impl Boolean {
    /// Convert to numeric representation (1.0 or 0.0)
    pub fn to_number(&self) -> f64 {
        if self.value {
            1.0
        } else {
            0.0
        }
    }
}

impl fmt::Display for Boolean {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}", self.value)
    }
}

/// Binary operator
#[derive(Debug, Clone, PartialEq)]
pub enum BinaryOp {
    // Arithmetic
    Add,
    Subtract,
    Multiply,
    Divide,
    Power,
    Modulo,
    // Comparison
    LessThan,
    GreaterThan,
    LessEqual,
    GreaterEqual,
    Equal,
    NotEqual,
    // Logical
    And,
    Or,
}

impl fmt::Display for BinaryOp {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let symbol = match self {
            BinaryOp::Add => "+",
            BinaryOp::Subtract => "-",
            BinaryOp::Multiply => "*",
            BinaryOp::Divide => "/",
            BinaryOp::Power => "^",
            BinaryOp::Modulo => "%",
            BinaryOp::LessThan => "<",
            BinaryOp::GreaterThan => ">",
            BinaryOp::LessEqual => "<=",
            BinaryOp::GreaterEqual => ">=",
            BinaryOp::Equal => "==",
            BinaryOp::NotEqual => "!=",
            BinaryOp::And => "and",
            BinaryOp::Or => "or",
        };
        write!(f, "{}", symbol)
    }
}

/// Unary operator
#[derive(Debug, Clone, PartialEq)]
pub enum UnaryOp {
    Negate,    // -
    Plus,      // +
    Not,       // not, !
    BitwiseNot, // ~
}

impl fmt::Display for UnaryOp {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        let symbol = match self {
            UnaryOp::Negate => "-",
            UnaryOp::Plus => "+",
            UnaryOp::Not => "not",
            UnaryOp::BitwiseNot => "~",
        };
        write!(f, "{}", symbol)
    }
}

/// Expression element (recursive structure)
#[derive(Debug, Clone, PartialEq)]
pub enum Expr {
    Number(Number),
    Boolean(Boolean),
    Identifier(Identifier),
    FunctionCall(FunctionCall),
    Unary {
        op: UnaryOp,
        operand: Box<Expr>,
    },
    Binary {
        left: Box<Expr>,
        op: BinaryOp,
        right: Box<Expr>,
    },
    Ternary {
        condition: Box<Expr>,
        true_expr: Box<Expr>,
        false_expr: Box<Expr>,
    },
}

impl fmt::Display for Expr {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            Expr::Number(n) => write!(f, "{}", n),
            Expr::Boolean(b) => write!(f, "{}", b),
            Expr::Identifier(i) => write!(f, "{}", i),
            Expr::FunctionCall(fc) => write!(f, "{}", fc),
            Expr::Unary { op, operand } => write!(f, "{}{}", op, operand),
            Expr::Binary { left, op, right } => write!(f, "({} {} {})", left, op, right),
            Expr::Ternary { condition, true_expr, false_expr } => 
                write!(f, "({} ? {} : {})", condition, true_expr, false_expr),
        }
    }
}

/// Function call
#[derive(Debug, Clone, PartialEq)]
pub struct FunctionCall {
    pub name: String,
    pub args: Vec<Expr>,
}

impl fmt::Display for FunctionCall {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}(", self.name)?;
        for (i, arg) in self.args.iter().enumerate() {
            if i > 0 {
                write!(f, ", ")?;
            }
            write!(f, "{}", arg)?;
        }
        write!(f, ")")
    }
}

/// Rule: identifier : expression
#[derive(Debug, Clone, PartialEq)]
pub struct Rule {
    pub identifier: Identifier,
    pub expression: Expr,
}

impl fmt::Display for Rule {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        write!(f, "{}: {}", self.identifier, self.expression)
    }
}
