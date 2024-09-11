@echo off
@REM Run pylint on cadicalc and create a code score report

@REM prepare output dir
mkdir -p reports
pylint cadicalc --output-format=parseable --output reports/pylint_report.txt