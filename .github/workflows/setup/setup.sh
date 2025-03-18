#!/bin/bash
set -e

# Setup Python environment
python -m pip install --upgrade pip
python -m pip install pytest pytest-cov ruff mypy pylint poetry
poetry config virtualenvs.create false
poetry lock
poetry install --with dev