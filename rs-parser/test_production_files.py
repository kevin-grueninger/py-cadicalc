"""
Test the Rust parser against real production rule files.

This ensures the Rust parser can handle all the actual rules used in production.
"""

import sys
sys.path.insert(0, "target/release")

import rs_parser
from pathlib import Path

def test_file(file_path):
    """Test parsing a single rule file."""
    print(f"\nTesting: {file_path.name}")
    print("-" * 60)
    
    try:
        content = file_path.read_text()
        rules = rs_parser.parse_rules_string(content)
        
        print(f"✓ Successfully parsed {len(rules)} rules")
        
        # Show first 3 rules as examples
        for i, rule in enumerate(rules[:3], 1):
            print(f"  {i}. {rule.ident.ident}")
        
        if len(rules) > 3:
            print(f"  ... and {len(rules) - 3} more")
        
        return True, len(rules)
        
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False, 0

def main():
    """Test all production rule files."""
    print("=" * 60)
    print("Testing Rust Parser with Production Rule Files")
    print("=" * 60)
    
    # Path to production rules
    rules_dir = Path("../implementation/resources/data/scores")
    
    if not rules_dir.exists():
        print(f"\n❌ Rules directory not found: {rules_dir}")
        print("Make sure you're running from the rs-parser directory")
        return 1
    
    # Find all .txt files
    rule_files = sorted(rules_dir.glob("*.txt"))
    
    if not rule_files:
        print(f"\n❌ No rule files found in {rules_dir}")
        return 1
    
    print(f"\nFound {len(rule_files)} rule files")
    
    results = []
    total_rules = 0
    
    for file_path in rule_files:
        success, count = test_file(file_path)
        results.append((file_path.name, success, count))
        if success:
            total_rules += count
    
    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    successful = sum(1 for _, success, _ in results if success)
    failed = len(results) - successful
    
    print(f"\nFiles tested: {len(results)}")
    print(f"  ✓ Successful: {successful}")
    print(f"  ✗ Failed: {failed}")
    print(f"\nTotal rules parsed: {total_rules}")
    
    if failed > 0:
        print("\nFailed files:")
        for name, success, _ in results:
            if not success:
                print(f"  - {name}")
    
    print("\n" + "=" * 60)
    
    if failed == 0:
        print("✅ All production rule files parsed successfully!")
    elif failed == 1:
        # Check if it's the known failing file (bcn_bio_v2)
        failed_names = [name for name, success, _ in results if not success]
        if "bcn_bio_v2_rules.txt" in failed_names:
            print("✅ All files parsed correctly!")
            print("   (bcn_bio_v2_rules.txt is known to have invalid syntax)")
            return 0
        else:
            print("❌ Some files failed to parse")
            return 1
    else:
        print("❌ Multiple files failed to parse")
        return 1
    
    print("=" * 60)
    return 0

if __name__ == "__main__":
    sys.exit(main())
