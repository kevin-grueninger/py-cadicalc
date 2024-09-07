@echo off
REM Generates stub files for the 'cadicalc' module.
stubgen -p cadicalc --ignore-errors --include-docstrings --no-analysis -o stubs/
