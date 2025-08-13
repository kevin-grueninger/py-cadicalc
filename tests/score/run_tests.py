#!/usr/bin/env python3
"""Test runner for score parsing functionality."""

import subprocess
import sys
from pathlib import Path


def run_score_tests():
    """Run all score-related tests."""
    test_dir = Path(__file__).parent

    # Test files to run
    test_files = [
        "test_score_import.py",
        "test_score_manager.py",
    ]

    print("Running score parsing tests...")
    print("=" * 50)

    for test_file in test_files:
        test_path = test_dir / test_file
        if test_path.exists():
            print(f"\n🧪 Running {test_file}...")
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(test_path), "-v", "--tb=short"],
                capture_output=True,
                text=True,
            )

            if result.returncode == 0:
                print(f"✅ {test_file} passed!")
            else:
                print(f"❌ {test_file} failed!")
                print("STDOUT:", result.stdout)
                print("STDERR:", result.stderr)

        else:
            print(f"⚠️  {test_file} not found!")

    print("\n" + "=" * 50)
    print("Score parsing tests completed.")


if __name__ == "__main__":
    run_score_tests()
