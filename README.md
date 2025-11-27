# Cadicalc

Cadicalc is a GUI application designed to help clinicians assess cardiovascular risk, generate patient reports, and communicate health information effectively. It is built using Python and PySide6 for the Qt-based interface, featuring a custom domain-specific language (DSL) for medical scoring rules.

## Quick Start

To run this app you require Python 3.12. You can install the required dependencies using the following command:

```bash
pip install -e .
```

### Running the App

To run the app you can use the following command:

```bash
python -m cadicalc
```

This will start the app and open the main window.

You can also load a patient file directly:

```bash
python -m cadicalc path/to/patient.zip
```

## Features

### Core Functionality
- **Patient Data Management**: Load, save, and manage patient data with multiple file format support
- **Medical Score Calculation**: Calculate validated clinical risk scores (CHA₂DS₂-VASc, SMART, BCN Bio-HF, HAS-BLED, ABC-AF, SMART-REACH)
- **Report Generation**: Create comprehensive medical reports with customizable sections and export to HTML
- **Data Visualization**: Generate and embed clinical visualizations in patient reports
- **Internationalization**: Full support for English and German languages

### File Format Support

#### Import Formats
- **TOML** (`.toml`): Legacy text-based patient data format
- **Excel** (`.xlsx`): Import patient data from Excel spreadsheets
- **CSV** (`.csv`): Bulk import multiple patients from CSV files
- **SaveFile** (`.zip`): New compressed archive format with embedded resources

#### Export Formats
- **SaveFile** (`.zip`): Complete patient data package with resources
- **HTML** (`.html`): Export patient reports as standalone HTML documents
- **CSV** (`.csv`): Export patient data for analysis
- **TOML** (`.toml`): Legacy format export

The new SaveFile format (`.zip`) is the recommended format as it:
- Packages patient data, configuration, and embedded resources (images, graphs) in a single file
- Supports change tracking and version history
- Tracks changes to the data as differential updates
- Maintains file integrity with validation

### Report Generation
- **Customizable Sections**: Add text, images, and score sections to reports
- **Score Integration**: Embed calculated risk scores directly in reports with custom formatting
- **HTML Export**: Generate professional HTML reports with embedded styling and images
- **Interactive Editor**: Real-time preview and editing of report content
- **Multi-section Support**: Organize reports with multiple customizable sections
- **Image Embedding**: Automatically embed images using base64 encoding in HTML reports
- **Responsive Design**: Reports adapt to different screen sizes and print layouts
- **Metadata Support**: Include author, date, and title information in reports

### Clinical Score System
- **Extensible DSL**: Custom domain-specific language for defining scoring rules
- **Validated Models**: Implementation of peer-reviewed clinical risk scores
- **Automatic Risk Stratification**: Colour-coded risk categories (low/moderate/high)
- **Customizable Output**: Configure score display labels, formats, and descriptions
- **Multi-timeframe Support**: Calculate predictions for multiple time periods (e.g., 1-year, 2-year, 3-year mortality)

See [CREATING_SCORES.md](CREATING_SCORES.md) for detailed instructions on creating new clinical scores.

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

```
implementation/
├── cadicalc/                    # Main application code
│   ├── patient/                 # Patient data models and medical parameters
│   ├── parsers/                 # DSL parser and rule evaluation engine
│   ├── score/                   # Score loading, calculation, and metadata
│   ├── gui/                     # Qt/QML bridge components
│   ├── report/                  # Report generation and HTML export
│   ├── file.py                  # File I/O and format conversion
│   └── __main__.py              # Application entry point
│
├── resources/                   # Application resources
│   ├── data/
│   │   ├── scores/              # Clinical score rule files (.txt)
│   │   └── translation/         # Internationalization files
│   └── gui/                     # QML interface definitions
│
├── docs/                        # Documentation
│   ├── *_railroad.html          # Parser grammar diagrams
│   └── ...
│
├── tests/                       # Comprehensive test suite
│   ├── unit/                    # Unit tests
│   ├── integration/             # Integration tests
│   ├── file_system/             # File I/O tests
│   └── ...
│
├── CREATING_SCORES.md           # Guide for creating new clinical scores
├── SCORE_OUTPUT_VARIABLES.md   # Score output configuration documentation
├── README.md                    # This file
└── pyproject.toml               # Project dependencies and configuration
```

## Documentation

- **[CREATING_SCORES.md](CREATING_SCORES.md)** - Complete guide to creating new clinical scores using the DSL
- **[SCORE_OUTPUT_VARIABLES.md](SCORE_OUTPUT_VARIABLES.md)** - Score output configuration and customization
- **[SCORE_CUSTOMIZATION_FEATURES.md](SCORE_CUSTOMIZATION_FEATURES.md)** - Report customization features
- **[UNIFIED_SCORE_OUTPUT_FORMAT.md](UNIFIED_SCORE_OUTPUT_FORMAT.md)** - Standardized score output format
- **`docs/*_railroad.html`** - Visual grammar diagrams for the DSL parser

## Usage Examples

### Loading Patient Data

```python
from cadicalc.file import import_patient_data

# Load from any supported format
patient = import_patient_data("patient.zip")  # SaveFile format
patient = import_patient_data("patient.toml")  # TOML format
patient = import_patient_data("patient.xlsx")  # Excel format
```

### Calculating a Score

```python
from cadicalc.score.importer import ScoreImporter

# Import scores
importer = ScoreImporter("resources/data/scores")
score, metadata = importer.import_score_from_file("chads_vasc_rules.txt")

# Calculate score
parameters = {
    "age": 75,
    "sex": 1,  # Female
    "congestive_heart_failure": True,
    "arterial_hypertension": True,
    "diabetes_mellitus": False,
    "stroke": False,
    "vascular_disease": False
}

results = score.calculate(parameters)
print(f"CHA₂DS₂-VASc Score: {results['total_score']}")  # Output: 5
print(f"Risk Category: {'High' if results['high_risk'] else 'Low'}")
```

### Exporting Reports

```python
from cadicalc.report import export_report_to_html

report_data = {
    "title": "Cardiovascular Risk Assessment",
    "author": "Dr. Smith",
    "date": "2025-11-27",
    "sections": [
        {
            "name": "Patient Summary",
            "type": "text",
            "content": "Patient shows elevated cardiovascular risk..."
        },
        {
            "name": "Risk Scores",
            "type": "text",
            "content": "CHA₂DS₂-VASc: 5 points (High Risk)"
        }
    ]
}

export_report_to_html(report_data, Path("report.html"))
```

## Creating Custom Scores

Cadicalc uses a custom domain-specific language (DSL) for defining clinical scoring rules. To create a new score:

1. Create a new `.txt` file in `resources/data/scores/`
2. Add metadata header with score information
3. Define calculation rules using the DSL syntax
4. Test your score with sample data

Example score structure:

```
# Score Title
# Reference: https://doi.org/...

# SCORE_METADATA:
# SCORE_NAME: My Score
# RANGE: 0-10
# TYPE: discrete
# UNIT: points
# PERFORMANCE: lower_better
# PRIMARY_OUTPUT: total_score
# OUTPUT_LABEL: My Score
# OUTPUT_FORMAT: {value:.0f}
# GRADE_VARIABLES: low_risk, high_risk

# Parameter validation
age_valid: age >= 0 and age <= 120

# Score calculation
risk_factor_1: age >= 65
risk_factor_2: systolic_bp > 140
total_score: risk_factor_1 + risk_factor_2

# Risk categories
low_risk: total_score == 0
high_risk: total_score >= 1
```

For complete documentation, see **[CREATING_SCORES.md](CREATING_SCORES.md)**.

## References

### Technical Documentation
- [PySide6](https://doc.qt.io/qtforpython/) - Qt for Python GUI framework
- [Pytest](https://docs.pytest.org/en/6.2.x/) - Testing framework
- [Pytest-cov](https://pytest-cov.readthedocs.io/en/latest/) - Coverage reporting
- [Docker](https://docs.docker.com/) - Containerization
- [PyParsing](https://pyparsing-docs.readthedocs.io/) - DSL parser library

### Clinical Score References

## File Format Details

### SaveFile Format (`.zip`)

The SaveFile format is a comprehensive archive that packages all patient-related data:

**Structure:**
```
patient.zip
├── metadata.json          # File format version and timestamps
├── patient.toml          # Patient data in TOML format
├── config.toml           # Application configuration
└── resources/            # Embedded resources (images, graphs)
    ├── graph_001.png
    └── report_image.jpg
```

**Features:**
- **Change Tracking**: Maintains modification history and unsaved changes flag
- **Resource Embedding**: Stores images and visualizations within the archive
- **Version Control**: Tracks format version for compatibility
- **Validation**: Automatic integrity checking on load

**Usage:**
```python
from cadicalc.file import save_patient_data_simple, load_patient_data_simple

# Save with automatic format detection
save_patient_data_simple(patient, "patient.zip")

# Load with automatic format detection
patient = load_patient_data_simple("patient.zip")
```

### CSV Bulk Import

Import multiple patients from CSV files with extensive field support:

**Supported Fields:**
- Demographics: name, date_of_birth, sex, region, height, weight, BMI
- Medical History: arterial_hypertension, diabetes_mellitus, smoking_status, etc.
- Medications: ACE inhibitors, beta blockers, statins, antiplatelet therapy
- Lab Values: sodium, creatinine, eGFR, NT-proBNP, troponin, etc.
- Clinical Parameters: systolic/diastolic BP, heart rate, NYHA class

**Example CSV:**
```csv
name,date_of_birth,sex,age,height,weight,systolic_blood_pressure
John Doe,1960-05-15,male,65,180,85,145
Jane Smith,1955-03-20,female,70,165,70,138
```

**Import:**
```python
from cadicalc.file import import_patients_from_csv

patients = import_patients_from_csv("patients.csv")
for patient in patients:
    print(f"Loaded: {patient.name}")
```

### Legacy Format Migration

Automatically migrate from legacy TOML format to new SaveFile format:

```python
from cadicalc.file import migrate_legacy_file

# Migrate old format to new
migrate_legacy_file("old_patient.toml", "new_patient.zip")
```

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

#### Implemented Clinical Scores

1. **CHA₂DS₂-VASc** - Stroke risk in atrial fibrillation  
   [Refining Clinical Risk Stratification for Predicting Stroke and Thromboembolism in Atrial Fibrillation](https://doi.org/10.1378/chest.09-1584)

2. **HAS-BLED** - Bleeding risk assessment  
   [A novel user-friendly score (HAS-BLED) to assess 1-year risk of major bleeding](https://doi.org/10.1378/chest.10-0134)

3. **SMART** - 10-year cardiovascular risk for vascular disease patients  
   [Development and validation of a prediction rule for recurrent vascular events](http://dx.doi.org/10.1136/heartjnl-2013-303640)

4. **SMART-REACH** - Life expectancy in vascular disease  
   [Estimated Life Expectancy Without Recurrent Cardiovascular Events](https://doi.org/10.1161/JAHA.118.009217)

5. **BCN Bio-HF** - Heart failure mortality prediction  
   [The Barcelona Bio-Heart Failure Risk Calculator](https://doi.org/10.1371/journal.pone.0085466)

6. **ABC-AF Stroke** - Atrial fibrillation stroke risk  
   [The ABC (age, biomarkers, clinical history) stroke risk score](https://doi.org/10.1093/eurheartj/ehw054)

7. **ABC-AF Bleeding** - Atrial fibrillation bleeding risk  
   [The ABC (age, biomarkers, clinical history) bleeding risk score](https://doi.org/10.1016/S0140-6736(16)00741-8)

#### General References

- [Cardiovascular risk communication strategies in primary prevention - A systematic review](https://onlinelibrary.wiley.com/doi/10.1111/jan.15327)
- [Estimation of recurrent atherosclerotic cardiovascular event risk - SMART2 algorithm](https://doi.org/10.1093/eurheartj/ehac056)