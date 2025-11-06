//! Parser implementation using nom and nom_supreme
//!
//! This module implements a complete parser for mathematical/logical expressions
//! with proper operator precedence and support for SI units.

use nom::{
    branch::alt,
    bytes::complete::{tag, tag_no_case, take_while},
    character::complete::{alpha1, alphanumeric1, char, multispace0, multispace1, one_of},
    combinator::{map, not, opt, peek, recognize, value},
    multi::{many0, separated_list0},
    number::complete::double,
    sequence::{delimited, pair, preceded, terminated, tuple},
    IResult,
};
use nom_supreme::error::ErrorTree;

use crate::ast::*;

/// Parse whitespace (spaces, tabs, newlines)
fn ws<'a>(input: &'a str) -> IResult<&'a str, (), ErrorTree<&'a str>> {
    value((), multispace0)(input)
}

/// Parse optional whitespace and return the input unchanged
fn ws0<'a>(input: &'a str) -> IResult<&'a str, &'a str, ErrorTree<&'a str>> {
    preceded(multispace0, nom::combinator::success(""))(input)
}

/// Parse optional horizontal whitespace (spaces, tabs only - not newlines)
fn hws(input: &str) -> IResult<&str, (), ErrorTree<&str>> {
    value((), take_while(|c: char| c == ' ' || c == '\t'))(input)
}

/// Parse an SI prefix
fn parse_si_prefix(input: &str) -> IResult<&str, SiPrefix, ErrorTree<&str>> {
    alt((
        value(SiPrefix::Nano, tag("n")),
        value(SiPrefix::Micro, alt((tag("µ"), tag("u")))),
        value(SiPrefix::Milli, tag("m")),
        value(SiPrefix::Deci, tag("d")),
        value(SiPrefix::Atto, tag("a")),
        value(SiPrefix::Hecto, tag("h")),
        value(SiPrefix::Kilo, tag("k")),
        value(SiPrefix::Mega, tag("M")),
        value(SiPrefix::Giga, tag("G")),
        value(SiPrefix::Tera, tag("T")),
        value(SiPrefix::Exa, tag("E")),
        value(SiPrefix::Yotta, tag("Y")),
    ))(input)
}

/// Parse an SI unit literal (must not be followed by more letters)
fn parse_si_unit_literal(input: &str) -> IResult<&str, SiUnitLiteral, ErrorTree<&str>> {
    // Use terminated to ensure the unit is followed by a non-alphabetic character
    alt((
        terminated(value(SiUnitLiteral::Gram, tag("g")), not(alpha1)),
        terminated(value(SiUnitLiteral::Liter, tag("L")), not(alpha1)),
        terminated(value(SiUnitLiteral::Meter, tag("m")), not(alpha1)),
    ))(input)
}

/// Parse a time literal (must not be followed by more letters)
fn parse_time_literal(input: &str) -> IResult<&str, TimeLiteral, ErrorTree<&str>> {
    alt((
        terminated(value(TimeLiteral::Minute, tag("min")), not(alpha1)),
        terminated(value(TimeLiteral::Second, tag("s")), not(alpha1)),
        terminated(value(TimeLiteral::Hour, tag("h")), not(alpha1)),
        terminated(value(TimeLiteral::Day, tag("d")), not(alpha1)),
        terminated(value(TimeLiteral::Year, tag("a")), not(alpha1)),
    ))(input)
}

/// Parse a complete SI unit (with optional prefix)
fn parse_si_unit(input: &str) -> IResult<&str, SiUnit, ErrorTree<&str>> {
    map(
        pair(opt(parse_si_prefix), parse_si_unit_literal),
        |(prefix, unit)| SiUnit { prefix, unit },
    )(input)
}

/// Parse a time unit (simple or prefixed seconds)
fn parse_time_unit(input: &str) -> IResult<&str, TimeUnit, ErrorTree<&str>> {
    alt((
        // Prefixed seconds (e.g., ms, µs, ns)
        map(pair(parse_si_prefix, tag("s")), |(prefix, _)| {
            TimeUnit::Prefixed {
                prefix,
                unit: TimeLiteral::Second,
            }
        }),
        // Simple time literal
        map(parse_time_literal, TimeUnit::Simple),
    ))(input)
}

/// Parse a unit (SI or time)
fn parse_unit(input: &str) -> IResult<&str, Unit, ErrorTree<&str>> {
    alt((
        map(parse_time_unit, Unit::Time),
        map(parse_si_unit, Unit::Si),
    ))(input)
}

/// Parse a number with optional unit (allows horizontal whitespace between number and unit)
pub fn parse_number(input: &str) -> IResult<&str, Number, ErrorTree<&str>> {
    map(
        pair(double, opt(preceded(hws, parse_unit))),
        |(value, unit)| Number { value, unit },
    )(input)
}

/// Parse a boolean value
pub fn parse_boolean(input: &str) -> IResult<&str, Boolean, ErrorTree<&str>> {
    alt((
        value(Boolean { value: true }, tag_no_case("true")),
        value(Boolean { value: false }, tag_no_case("false")),
    ))(input)
}

/// Parse an identifier (supports dot notation like `foo.bar.baz`)
pub fn parse_identifier(input: &str) -> IResult<&str, Identifier, ErrorTree<&str>> {
    map(
        recognize(pair(
            alt((alpha1, tag("_"))),
            many0(alt((alphanumeric1, tag("_"), tag(".")))),
        )),
        |s: &str| Identifier {
            name: s.to_string(),
        },
    )(input)
}

/// Parse a function call: `func_name(arg1, arg2, ...)`
pub fn parse_function_call(input: &str) -> IResult<&str, FunctionCall, ErrorTree<&str>> {
    map(
        tuple((
            parse_identifier,
            preceded(
                ws,
                delimited(
                    char('('),
                    preceded(
                        ws,
                        separated_list0(
                            delimited(ws, char(','), ws),
                            preceded(ws, parse_expression),
                        ),
                    ),
                    preceded(ws, char(')')),
                ),
            ),
        )),
        |(ident, args)| FunctionCall {
            name: ident.name,
            args,
        },
    )(input)
}

/// Parse a primary expression (atom or parenthesized expression)
fn parse_primary(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    preceded(
        ws,
        alt((
            // Try function call first (before identifier)
            map(parse_function_call, Expr::FunctionCall),
            // Numbers
            map(parse_number, Expr::Number),
            // Booleans
            map(parse_boolean, Expr::Boolean),
            // Identifiers
            map(parse_identifier, Expr::Identifier),
            // Parenthesized expression
            delimited(
                preceded(ws, char('(')),
                parse_expression,
                preceded(ws, char(')')),
            ),
        )),
    )(input)
}




/// Parse a unary operator
fn parse_unary_op(input: &str) -> IResult<&str, UnaryOp, ErrorTree<&str>> {
   
    let unary_operations = (
        value(UnaryOp::Not, terminated(tag("not"), multispace1)),
        value(UnaryOp::Negate, tag("-")),
        value(UnaryOp::Plus, tag("+")),
        value(UnaryOp::Not, tag("!")),
        value(UnaryOp::BitwiseNot, tag("~")),
    );
    alt(unary_operations)(input)
}

/// Parse a unary expression or primary
fn parse_unary(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    preceded(
        ws,
        alt((
            map(
                pair(parse_unary_op, preceded(ws, parse_unary)),
                |(op, operand)| Expr::Unary {
                    op,
                    operand: Box::new(operand),
                },
            ),
            parse_primary,
        )),
    )(input)
}

/// Parse power operator (^)
fn parse_power_op(input: &str) -> IResult<&str, BinaryOp, ErrorTree<&str>> {
    value(BinaryOp::Power, tag("^"))(input)
}

/// Parse power expression (right-associative)
fn parse_power(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (input, base) = parse_unary(input)?;

    // Check for power operator
    let result = preceded(ws, parse_power_op)(input);

    match result {
        Ok((input, op)) => {
            let (input, right) = preceded(ws, parse_power)(input)?;
            Ok((
                input,
                Expr::Binary {
                    left: Box::new(base),
                    op,
                    right: Box::new(right),
                },
            ))
        }
        Err(_) => Ok((input, base)),
    }
}

/// Parse multiplication/division/modulo operators
fn parse_mul_op(input: &str) -> IResult<&str, BinaryOp, ErrorTree<&str>> {
    alt((
        value(BinaryOp::Multiply, tag("*")),
        value(BinaryOp::Divide, tag("/")),
        value(BinaryOp::Modulo, tag("%")),
    ))(input)
}

/// Parse multiplication/division expression (left-associative)
fn parse_mul(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (mut input, mut left) = parse_power(input)?;

    loop {
        let result = preceded(ws, parse_mul_op)(input);
        match result {
            Ok((new_input, op)) => {
                let (new_input, right) = preceded(ws, parse_power)(new_input)?;
                left = Expr::Binary {
                    left: Box::new(left),
                    op,
                    right: Box::new(right),
                };
                input = new_input;
            }
            Err(_) => break,
        }
    }

    Ok((input, left))
}

/// Parse addition/subtraction operators
fn parse_add_op(input: &str) -> IResult<&str, BinaryOp, ErrorTree<&str>> {
    alt((
        value(BinaryOp::Add, tag("+")),
        value(BinaryOp::Subtract, tag("-")),
    ))(input)
}

/// Parse addition/subtraction expression (left-associative)
fn parse_add(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (mut input, mut left) = parse_mul(input)?;

    loop {
        let result = preceded(ws, parse_add_op)(input);
        match result {
            Ok((new_input, op)) => {
                let (new_input, right) = preceded(ws, parse_mul)(new_input)?;
                left = Expr::Binary {
                    left: Box::new(left),
                    op,
                    right: Box::new(right),
                };
                input = new_input;
            }
            Err(_) => break,
        }
    }

    Ok((input, left))
}

/// Parse comparison operators
fn parse_comparison_op(input: &str) -> IResult<&str, BinaryOp, ErrorTree<&str>> {
    alt((
        value(BinaryOp::LessEqual, tag("<=")),
        value(BinaryOp::GreaterEqual, tag(">=")),
        value(BinaryOp::Equal, tag("==")),
        value(BinaryOp::NotEqual, tag("!=")),
        value(BinaryOp::LessThan, tag("<")),
        value(BinaryOp::GreaterThan, tag(">")),
    ))(input)
}

/// Parse comparison expression (left-associative)
fn parse_comparison(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (mut input, mut left) = parse_add(input)?;

    loop {
        let result = preceded(ws, parse_comparison_op)(input);
        match result {
            Ok((new_input, op)) => {
                let (new_input, right) = preceded(ws, parse_add)(new_input)?;
                left = Expr::Binary {
                    left: Box::new(left),
                    op,
                    right: Box::new(right),
                };
                input = new_input;
            }
            Err(_) => break,
        }
    }

    Ok((input, left))
}

/// Parse logical operators
fn parse_logical_op(input: &str) -> IResult<&str, BinaryOp, ErrorTree<&str>> {
    alt((
        value(
            BinaryOp::And,
            terminated(
                tag("and"),
                nom::combinator::peek(alt((multispace1, tag("(")))),
            ),
        ),
        value(BinaryOp::And, tag("&")),
        value(
            BinaryOp::Or,
            terminated(
                tag("or"),
                nom::combinator::peek(alt((multispace1, tag("(")))),
            ),
        ),
        value(BinaryOp::Or, tag("|")),
    ))(input)
}

/// Parse logical expression (left-associative)
fn parse_logical(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (mut input, mut left) = parse_comparison(input)?;

    loop {
        let result = preceded(ws, parse_logical_op)(input);
        match result {
            Ok((new_input, op)) => {
                let (new_input, right) = preceded(ws, parse_comparison)(new_input)?;
                left = Expr::Binary {
                    left: Box::new(left),
                    op,
                    right: Box::new(right),
                };
                input = new_input;
            }
            Err(_) => break,
        }
    }

    Ok((input, left))
}

/// Parse ternary conditional expression (condition ? true_expr : false_expr)
fn parse_ternary(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    let (input, condition) = parse_logical(input)?;

    // Try to parse ? and : for ternary
    let ternary_result = tuple((
        preceded(ws, char('?')),
        preceded(ws, parse_logical),
        preceded(ws, char(':')),
        preceded(ws, parse_logical),
    ))(input);

    match ternary_result {
        Ok((input, (_, true_expr, _, false_expr))) => Ok((
            input,
            Expr::Ternary {
                condition: Box::new(condition),
                true_expr: Box::new(true_expr),
                false_expr: Box::new(false_expr),
            },
        )),
        Err(_) => Ok((input, condition)),
    }
}

/// Parse a complete expression (top-level entry point)
pub fn parse_expression(input: &str) -> IResult<&str, Expr, ErrorTree<&str>> {
    preceded(ws, parse_ternary)(input)
}

/// Parse a comment (starts with #)
fn parse_comment(input: &str) -> IResult<&str, (), ErrorTree<&str>> {
    value(
        (),
        tuple((ws, char('#'), take_while(|c| c != '\n' && c != '\r'))),
    )(input)
}

/// Parse a rule: `identifier: expression`
pub fn parse_rule(input: &str) -> IResult<&str, Rule, ErrorTree<&str>> {
    map(
        tuple((
            preceded(ws, parse_identifier),
            preceded(ws, char(':')),
            preceded(ws, parse_expression),
        )),
        |(identifier, _, expression)| Rule {
            identifier,
            expression,
        },
    )(input)
}

/// Parse an empty line or comment line
fn parse_ignorable_line(input: &str) -> IResult<&str, (), ErrorTree<&str>> {
    alt((parse_comment, value((), tuple((ws, opt(one_of("\r\n")))))))(input)
}

/// Parse multiple rules from a string (with comments and empty lines)
pub fn parse_rules(input: &str) -> Result<Vec<Rule>, ErrorTree<&str>> {
    let mut rules = Vec::new();
    let mut remaining = input.trim_start();

    while !remaining.is_empty() {
        // Try to skip comments and empty lines
        let skip_result = parse_ignorable_line(remaining);
        if let Ok((new_remaining, _)) = skip_result {
            // Only update if we actually consumed something
            if new_remaining.len() < remaining.len() {
                remaining = new_remaining.trim_start();
                continue;
            }
        }

        // If we're at the end after skipping, we're done
        if remaining.is_empty() {
            break;
        }

        // Try to parse a rule
        match parse_rule(remaining) {
            Ok((new_remaining, rule)) => {
                rules.push(rule);
                remaining = new_remaining.trim_start();
            }
            Err(nom::Err::Error(e)) | Err(nom::Err::Failure(e)) => {
                // If we can't parse a rule and there's still input, that's an error
                if !remaining.trim().is_empty() {
                    return Err(e);
                }
                break;
            }
            Err(nom::Err::Incomplete(_)) => {
                break;
            }
        }
    }

    Ok(rules)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_si_prefix() {
        assert_eq!(parse_si_prefix("k").unwrap().1, SiPrefix::Kilo);
        assert_eq!(parse_si_prefix("M").unwrap().1, SiPrefix::Mega);
        assert_eq!(parse_si_prefix("µ").unwrap().1, SiPrefix::Micro);
    }

    #[test]
    fn test_number_with_unit() {
        let (_, num) = parse_number("42.5kg").unwrap();
        assert_eq!(num.value, 42.5);
        assert!(matches!(num.unit, Some(Unit::Si(_))));
    }

    #[test]
    fn test_time_unit() {
        let (_, num) = parse_number("10ms").unwrap();
        assert_eq!(num.value, 10.0);
        assert!(matches!(num.unit, Some(Unit::Time(_))));
    }

    #[test]
    fn test_identifier() {
        let (_, ident) = parse_identifier("foo.bar.baz").unwrap();
        assert_eq!(ident.name, "foo.bar.baz");
    }

    #[test]
    fn test_expression_precedence() {
        let (_, expr) = parse_expression("2 + 3 * 4").unwrap();
        // Should parse as 2 + (3 * 4)
        match expr {
            Expr::Binary {
                left,
                op: BinaryOp::Add,
                right,
            } => match *right {
                Expr::Binary {
                    op: BinaryOp::Multiply,
                    ..
                } => (),
                _ => panic!("Expected multiplication on right side"),
            },
            _ => panic!("Expected addition at top level"),
        }
    }

    #[test]
    fn test_comparison() {
        let result = parse_expression("x >= 10 and x <= 20");
        assert!(result.is_ok());
    }

    #[test]
    fn test_unary() {
        let (_, expr) = parse_expression("-5").unwrap();
        assert!(matches!(
            expr,
            Expr::Unary {
                op: UnaryOp::Negate,
                ..
            }
        ));
    }

    #[test]
    fn test_function_call() {
        let (_, func) = parse_function_call("sum(1, 2, 3)").unwrap();
        assert_eq!(func.name, "sum");
        assert_eq!(func.args.len(), 3);
    }

    #[test]
    fn test_rule_parsing() {
        let (_, rule) = parse_rule("age_valid: age >= 35 and age <= 88").unwrap();
        assert_eq!(rule.identifier.name, "age_valid");
    }

    #[test]
    fn test_multiple_rules_with_comments() {
        let input = r#"
# This is a comment
age_valid: age >= 35 and age <= 88

# Another comment
lvef_valid: lvef >= 10 and lvef <= 71
"#;
        let rules = parse_rules(input).unwrap();
        assert_eq!(rules.len(), 2);
        assert_eq!(rules[0].identifier.name, "age_valid");
        assert_eq!(rules[1].identifier.name, "lvef_valid");
    }
}
