"""Simple runner for Report VGT tests."""

import sys
from pathlib import Path

import pytest

# Add the project root to the path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

if __name__ == "__main__":
    # Run only the Report VGT tests
    test_file = Path(__file__).parent / "test_report_vgt.py"

    # Run with verbose output and no capture for debugging
    pytest.main(
        [
            str(test_file),
            "-v",  # Verbose output
            "-s",  # No capture (print statements will show)
            "--tb=short",  # Short traceback format
            "-k",
            "TestReportComponent",  # Run only the main component tests
        ]
    )
