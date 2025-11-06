#!/bin/bash
# Run all tests with combined coverage reporting
# This script runs non-VGT tests and VGT tests separately, then combines coverage

set -e

echo ""
echo "==> Cleaning up old coverage data..."
rm -f .coverage .coverage.*

echo ""
echo "==> Running non-VGT tests (Unit, Integration, Score, etc.)..."
echo "This includes ~900 tests and should complete without issues."
echo ""
poetry run pytest tests/ --ignore=tests/vgt/ -v --tb=short

echo ""
echo "==> Running VGT tests (Qt/QML GUI tests)..."
echo "These tests run in a separate session to avoid Qt crashes."
echo ""
poetry run pytest tests/vgt/ -v --tb=short

echo ""
echo "==> Generating combined coverage reports..."
poetry run coverage html -d .coverage-dir/html
poetry run coverage lcov -o .coverage-dir/lcov.info

echo ""
echo "==> Coverage Summary:"
poetry run coverage report --skip-empty

echo ""
echo "==> All tests completed!"
echo "View coverage report: .coverage-dir/html/index.html"
