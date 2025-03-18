# Cadicalc

Cadicalc is a GUI application designed to help clinicians generate graphics and action plans to communicate with patients about their cardiovascular risk and health. It is built using Python and PySide6 for the Qt-based interface.

To run this app you require Python 3.12. You can install the required dependencies using the following command:

```bash
pip install -e .
```

## Running the app

To run the app you can use the following command:

```bash
python -m cadicalc
```

This will start the app and open the main window.

## Features

- Patient data management (load/save in TOML format)
- Medical data visualization
- Cardiovascular risk calculation based on validated clinical models
- Rule-based analysis of patient data
- Internationalization support (English and German)
- Clinical data table views

## Testing

The tests are written using the `pytest` framework with `pycoverage` for coverage. To run the tests you can use the following command:

```bash
pytest --config=pyproject.toml
```

This will run the tests and generate a coverage report in the `.coverage-dir` directory. You can see the HTML coverage report by opening the `index.html` file in the `.coverage-dir/dir` directory.

## Docker

The provided Dockerfile sets up `Cadicalc` in a docker container.

You can run the tests in a Docker container. For this you need to have Docker installed on your machine and build the Docker image using the following command:

```bash
docker build -t cadicalc:0.1 .
```

Then you can build and run the tests using the following command:

```bash
docker-compose up --build
```

## Project Structure

- `cadicalc/` - Main application code
    - `patient/` - Patient data models
    - `rules/` - Expression parsing and rule evaluation
    - `gui/` - Qt GUI implementation
- `resources/` - Application resources
    - `data/` - Reference data and translations
    - `gui/` - QML interface files
- `docs/` - Documentation including railroad diagrams for expressions
- `tests/` - Test files

## References

- [PySide6](https://doc.qt.io/qtforpython/)
- [Pytest](https://docs.pytest.org/en/6.2.x/)
- [Pytest-cov](https://pytest-cov.readthedocs.io/en/latest/)
- [Docker](https://docs.docker.com/)

## Development Dependencies

- See [pyproject.toml](pyproject.toml) for the full list of dependencies

The project uses several development dependencies to maintain code quality and assist in testing:

- **build (1.2.2.post1)**: Python package builder that helps package the application for distribution
- **black (24.8.0)**: Code formatter that ensures consistent code style throughout the project
- **ruff (0.8.0)**: Fast Python linter and formatter that helps identify and fix code quality issues
- **pytest (8.3.3)**: Testing framework for writing and running unit and integration tests
- **pytest-cov (6.0.0)**: Plugin for pytest that generates code coverage reports
- **mypy (1.11.2)**: Static type checker to verify type annotations and reduce runtime errors
- **pre-commit (4.0.1)**: Framework for managing and maintaining pre-commit hooks
- **pytest-qt (4.4.0)**: Plugin for pytest that provides fixtures for testing Qt applications
- **ujson (5.10.0)**: Ultra-fast JSON encoder and decoder for Python
- **pylint (3.3.1)**: Static code analyzer that identifies programming errors and enforces coding standards
- **graphviz (0.20.3)**: Interface to Graphviz for generating graphs and diagrams
- **hypothesis (6.118.8)**: Property-based testing library for generating test cases
- **railroad-diagrams (3.0.1)**: Library for generating syntax diagrams used in expression documentation
- **jinja2 (3.1.5)**: Used by `railroad-diagrams` to generate diagrams from templates

If you want to install all development dependencies, you can use the following command:

```bash
pip install -e ".[dev]"
```

Or if using Poetry:

```bash
poetry install --with dev
```

## Paper References

- [Cardiovascular risk communication strategies in primary prevention. A systematic review with narrative synthesis](https://onlinelibrary.wiley.com/doi/10.1111/jan.15327)
- [Development and validation of a prediction rule for recurrent vascular events based on a cohort study of patients with arterial disease: the SMART risk score](http://dx.doi.org/10.1136/heartjnl-2013-303640) - SMART
- [Estimation of recurrent atherosclerotic cardiovascular event risk in patients with established cardiovascular disease: the updated SMART2 algorithm](https://doi.org/10.1093/eurheartj/ehac056) - SMART 2
- [Development of a Novel Heart Failure Risk Tool: The Barcelona Bio-Heart Failure Risk Calculator (BCN Bio-HF Calculator)](https://doi.org/10.1371/journal.pone.0085466) - BCN Bio-HF
- [Refining Clinical Risk Stratification for Predicting Stroke and Thromboembolism in Atrial Fibrillation Using a Novel Risk Factor-Based Approach: The Euro Heart Survey on Atrial Fibrillation](https://doi.org/10.1378/chest.09-1584) - CHA2DS2-VASc
- [Estimated Life Expectancy Without Recurrent Cardiovascular Events in Patients With Vascular Disease: The SMART‐REACH Model](https://doi.org/10.1161/JAHA.118.009217) - SMART-REACH