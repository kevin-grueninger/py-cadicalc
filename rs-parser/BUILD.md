# Building and Installing rs-parser

This directory contains a high-performance Rust-based parser for the cadicalc medical calculator application. The parser is built using [PyO3](https://pyo3.rs/) and provides Python bindings.

## Prerequisites

- **Rust toolchain** (1.70+): Install from [rustup.rs](https://rustup.rs/)
- **Python 3.12+**: The main cadicalc project's Python version
- **maturin**: Python package for building Rust extensions
  ```bash
  poetry add --group dev maturin
  ```

## Quick Start

### Option 1: Automatic Build and Install (Recommended)

From the `rs-parser` directory, run:

```bash
# Build in release mode and copy to cadicalc/parsers/
python build_and_copy.py

# Or from the main implementation directory:
python rs-parser/build_and_copy.py
```

This script will:
1. ✅ Detect your Poetry virtual environment
2. ✅ Build the Rust extension for the correct Python version
3. ✅ Copy the compiled `.pyd`/`.so` file to `cadicalc/parsers/`
4. ✅ Copy the type stub (`.pyi`) file for IDE support

### Option 2: Manual Build with Maturin

```bash
# From the rs-parser directory

# Build and install into the Poetry venv
cd ..
poetry run maturin develop --release

# The extension will be installed into the venv
# Then manually copy to cadicalc/parsers/
python rs-parser/build_and_copy.py --skip-build
```

## Build Script Options

```bash
python build_and_copy.py [OPTIONS]

Options:
  --profile {debug,release}  Build profile (default: release)
  --skip-build              Skip building, only copy existing artifacts
  --no-poetry               Use system Python/maturin instead of Poetry venv
  -v, --verbose             Enable verbose logging
  -h, --help                Show help message
```

### Examples

```bash
# Debug build with verbose output
python build_and_copy.py --profile debug -v

# Use system Python/maturin (not recommended)
python build_and_copy.py --no-poetry

# Just copy existing artifacts without rebuilding
python build_and_copy.py --skip-build
```

## Development Workflow

1. **Make changes** to Rust source files in `src/`
2. **Build and install**: `python build_and_copy.py`
3. **Test**: Run cadicalc or tests from the main implementation directory

```bash
# From implementation directory
poetry run python -m pytest tests/

# Or test the parser directly
poetry run python -c "from cadicalc.parsers import rules; print(rules.parse_rules_string('x: 5'))"
```

## Troubleshooting

### "maturin not found"

Install maturin in the Poetry environment:
```bash
cd ../  # Go to implementation directory
poetry add --group dev maturin
```

### "Wrong Python version"

The build script automatically detects the Poetry virtual environment. If you see version mismatches:
1. Make sure you're running from within the Poetry environment
2. Check: `poetry env info`
3. Rebuild: `python build_and_copy.py`

### "DLL load failed" or "cannot import rs_parser"

This usually means the extension was built for a different Python version:
1. Check your Python version: `poetry run python --version`
2. Rebuild for the correct version: `python build_and_copy.py`
3. Ensure the `.pyd`/`.so` file is in `cadicalc/parsers/`

### Build errors

- **Rust compiler errors**: Check your Rust toolchain version (`rustc --version`)
- **Missing dependencies**: Run `cargo check` to see detailed errors
- **PyO3 version mismatch**: Check `Cargo.toml` dependencies

## CI/CD Integration

For continuous integration, add this to your workflow:

```yaml
- name: Build Rust parser
  run: |
    cd rs-parser
    python build_and_copy.py --profile release
```

## Performance Notes

- **Release builds** (`--profile release`) are ~10-20x faster than debug builds
- The parser is typically **5-10x faster** than the pyparsing implementation
- Build time: ~30-60 seconds for release builds

## Further Information

- [PyO3 Documentation](https://pyo3.rs/)
- [Maturin Guide](https://www.maturin.rs/)
- Main project README: `../README.md`
