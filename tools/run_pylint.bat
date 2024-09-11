@echo off
@REM Run pylint on cadicalc and create a code score report

@REM prepare output dir
if not exist reports mkdir reports

@REM run pylint
pylint cadicalc --output-format=parseable --output reports/pylint_report.txt