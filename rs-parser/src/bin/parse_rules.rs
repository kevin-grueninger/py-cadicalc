//! Rule file parser utility
//!
//! This utility reads a rule file, parses it, and displays detailed information
//! about the parsed rules and their structure.
//!
//! Usage: parse_rules <file_path>

use rs_parser::*;
use std::env;
use std::fs;
use std::process;

fn main() {
    // Parse command line arguments
    let args: Vec<String> = env::args().collect();
    
    if args.len() != 2 {
        eprintln!("Usage: {} <rule_file>", args[0]);
        eprintln!("\nExample: {} rules.txt", args[0]);
        process::exit(1);
    }
    
    let file_path = &args[1];
    
    println!("=== Rule File Parser ===\n");
    println!("Reading file: {}", file_path);
    
    // Read the file
    let content = match fs::read_to_string(file_path) {
        Ok(content) => {
            println!("✓ File read successfully ({} bytes)\n", content.len());
            content
        }
        Err(e) => {
            eprintln!("✗ Error reading file: {}", e);
            process::exit(1);
        }
    };
    
    // Display the file content
    println!("--- File Content ---");
    for (i, line) in content.lines().enumerate() {
        println!("{:3}: {}", i + 1, line);
    }
    println!("--- End of File ---\n");
    
    // Parse the rules
    println!("--- Parsing Rules ---");
    let rules = match parse_rules(&content) {
        Ok(rules) => {
            println!("✓ Parsing successful!");
            println!("✓ Found {} rule(s)\n", rules.len());
            rules
        }
        Err(e) => {
            eprintln!("✗ Parsing failed!");
            eprintln!("Error: {:?}\n", e);
            process::exit(1);
        }
    };
    
    // Display parsed rules
    if rules.is_empty() {
        println!("⚠ No rules found in file");
        return;
    }
    
    println!("--- Parsed Rules ---\n");
    for (i, rule) in rules.iter().enumerate() {
        println!("Rule #{}: {}", i + 1, rule.identifier.name);
        println!("  Identifier: {}", rule.identifier.name);
        println!("  Expression: {}", rule.expression);
        println!("  AST Structure:");
        print_ast_tree(&rule.expression, 4);
        println!();
    }
    
    // Summary
    println!("--- Summary ---");
    println!("Total rules parsed: {}", rules.len());
    println!("Rule identifiers:");
    for (i, rule) in rules.iter().enumerate() {
        println!("  {}. {}", i + 1, rule.identifier.name);
    }
    
    println!("\n✓ Parsing complete!");
}

/// Print AST tree structure with indentation
fn print_ast_tree(expr: &Expr, indent: usize) {
    let prefix = " ".repeat(indent);
    
    match expr {
        Expr::Number(n) => {
            println!("{}Number: {}", prefix, n);
        }
        Expr::Boolean(b) => {
            println!("{}Boolean: {}", prefix, b);
        }
        Expr::Identifier(id) => {
            println!("{}Identifier: {}", prefix, id.name);
        }
        Expr::FunctionCall(fc) => {
            println!("{}FunctionCall: {}()", prefix, fc.name);
            if !fc.args.is_empty() {
                println!("{}  Arguments:", prefix);
                for (i, arg) in fc.args.iter().enumerate() {
                    println!("{}    Arg #{}:", prefix, i + 1);
                    print_ast_tree(arg, indent + 6);
                }
            }
        }
        Expr::Unary { op, operand } => {
            println!("{}Unary: {}", prefix, op);
            println!("{}  Operand:", prefix);
            print_ast_tree(operand, indent + 4);
        }
        Expr::Binary { left, op, right } => {
            println!("{}Binary: {}", prefix, op);
            println!("{}  Left:", prefix);
            print_ast_tree(left, indent + 4);
            println!("{}  Right:", prefix);
            print_ast_tree(right, indent + 4);
        }
        Expr::Ternary { condition, true_expr, false_expr } => {
            println!("{}Ternary: ? :", prefix);
            println!("{}  Condition:", prefix);
            print_ast_tree(condition, indent + 4);
            println!("{}  True branch:", prefix);
            print_ast_tree(true_expr, indent + 4);
            println!("{}  False branch:", prefix);
            print_ast_tree(false_expr, indent + 4);
        }
    }
}
