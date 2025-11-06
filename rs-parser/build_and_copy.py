#!/usr/bin/env python3
"""Build the Rust parser using maturin and copy to cadicalc/parsers.

This script:
1. Detects the Poetry virtual environment from the parent project
2. Uses maturin to build the Rust extension for the correct Python version
3. Copies the built .pyd/.so file to cadicalc/parsers/
4. Copies the type stub (.pyi) file
"""

import argparse
import logging
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
IMPL_DIR = PROJECT_ROOT.parent  # implementation directory
TARGET_DIR = PROJECT_ROOT / "target"
DEFAULT_PROFILE = "release"
PY_PACKAGE_DIR = IMPL_DIR / "cadicalc" / "parsers"
VENV_DIR = IMPL_DIR / ".venv"
LOGGER = logging.getLogger("rs_parser.build")


def get_poetry_python() -> Path | None:
    """Get the Python executable from Poetry's virtual environment."""
    if not VENV_DIR.exists():
        LOGGER.warning("Poetry venv not found at %s", VENV_DIR)
        return None
    
    if platform.system() == "Windows":
        python_exe = VENV_DIR / "Scripts" / "python.exe"
    else:
        python_exe = VENV_DIR / "bin" / "python"
    
    if python_exe.exists():
        return python_exe
    return None


def get_maturin_path() -> Path | None:
    """Get the maturin executable from Poetry's virtual environment."""
    if not VENV_DIR.exists():
        return None
    
    if platform.system() == "Windows":
        maturin_exe = VENV_DIR / "Scripts" / "maturin.exe"
    else:
        maturin_exe = VENV_DIR / "bin" / "maturin"
    
    if maturin_exe.exists():
        return maturin_exe
    return None


def run_maturin_build(profile: str, use_poetry_env: bool = True, develop: bool = False) -> None:
    """Build the extension using maturin.
    
    Args:
        profile: Build profile (debug or release)
        use_poetry_env: Whether to use Poetry's virtual environment
        develop: If True, use 'maturin develop' for faster iteration (installs directly to venv)
    """
    # Try to use maturin from Poetry's venv first
    maturin_cmd = None
    
    if use_poetry_env:
        maturin_path = get_maturin_path()
        python_path = get_poetry_python()
        
        if maturin_path and python_path:
            LOGGER.info("Using maturin from Poetry venv: %s", maturin_path)
            LOGGER.info("Building for Python: %s", python_path)
            maturin_cmd = str(maturin_path)
            # Set environment to use the Poetry Python
            os.environ["VIRTUAL_ENV"] = str(VENV_DIR)
        else:
            LOGGER.warning("Maturin not found in Poetry venv, falling back to system maturin")
    
    # Fall back to system maturin
    if maturin_cmd is None:
        maturin_cmd = "maturin"
    
    # Choose between 'develop' (fast dev iteration) and 'build' (production wheels)
    if develop:
        cmd = [maturin_cmd, "develop"]
        LOGGER.info("Using 'maturin develop' mode (installs directly to venv)")
    else:
        cmd = [maturin_cmd, "build"]
    
    if profile == "release":
        cmd.append("--release")
    
    LOGGER.info("Running: %s", " ".join(cmd))
    result = subprocess.run(cmd, cwd=PROJECT_ROOT, check=False)
    
    if result.returncode != 0:
        mode = 'develop' if develop else 'build'
        raise RuntimeError(
            f"Maturin {mode} failed with exit code {result.returncode}. "
            "Make sure maturin is installed: poetry add --group dev maturin"
        )


def detect_artifact(profile: str) -> Path:
    """Locate the freshly built shared library.
    
    Maturin puts the build artifacts in target/wheels/ as .whl files,
    but we can also find the .pyd/.so in target/{profile}/
    """
    # First, try the standard cargo build output location
    search_dir = TARGET_DIR / profile
    
    platform_name = platform.system()
    patterns: list[str]
    if platform_name == "Windows":
        patterns = ["rs_parser*.pyd", "rs_parser.pyd"]
    elif platform_name == "Darwin":
        patterns = ["rs_parser*.so", "librs_parser*.dylib", "rs_parser*.dylib"]
    else:
        patterns = ["rs_parser*.so", "librs_parser*.so"]

    candidates: list[Path] = []
    
    # Search in target/{profile}
    if search_dir.exists():
        for pattern in patterns:
            candidates.extend(search_dir.glob(pattern))
    
    # Also check target/wheels/ for maturin builds
    wheels_dir = TARGET_DIR / "wheels"
    if wheels_dir.exists() and not candidates:
        LOGGER.info("Checking wheels directory: %s", wheels_dir)
        # Extract the .whl if needed (for now, just look for extracted files)
    
    if not candidates:
        raise FileNotFoundError(
            f"No compiled extension found in {search_dir}. "
            "Build the project first with maturin build."
        )

    # Return the most recently modified file
    artifact = max(candidates, key=lambda p: p.stat().st_mtime)
    LOGGER.info("Found artifact: %s (%.2f KB)", artifact, artifact.stat().st_size / 1024)
    return artifact


def destination_name() -> str:
    """Return the expected filename inside the Python package."""
    return "rs_parser.pyd" if platform.system() == "Windows" else "rs_parser.so"


def copy_artifact(artifact: Path) -> Path:
    """Copy and rename the compiled artifact into cadicalc/parsers."""
    PY_PACKAGE_DIR.mkdir(parents=True, exist_ok=True)
    dest = PY_PACKAGE_DIR / destination_name()

    if dest.exists():
        dest.unlink()

    shutil.copy2(artifact, dest)
    return dest


def copy_stub(profile: str) -> Path | None:
    """Copy the .pyi stub if available for the chosen profile."""
    candidates = [
        PROJECT_ROOT / "rs_parser.pyi",
        TARGET_DIR / profile / "rs_parser.pyi",
    ]

    for candidate in candidates:
        if candidate.exists():
            stub_dest = PY_PACKAGE_DIR / "rs_parser.pyi"
            shutil.copy2(candidate, stub_dest)
            return stub_dest
    return None


def main(argv: list[str]) -> int:
    """Parse CLI arguments, build the crate, and install the artifact."""
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--profile",
        choices=["debug", "release"],
        default=DEFAULT_PROFILE,
        help="Build profile (default: release)",
    )
    parser.add_argument(
        "--release",
        action="store_const",
        const="release",
        dest="profile",
        help="Shorthand for --profile release",
    )
    parser.add_argument(
        "--debug",
        action="store_const",
        const="debug",
        dest="profile",
        help="Shorthand for --profile debug",
    )
    parser.add_argument(
        "--develop",
        action="store_true",
        help="Use 'maturin develop' for fast iteration (installs to venv)",
    )
    parser.add_argument(
        "--skip-build",
        action="store_true",
        help="Skip building and only copy existing artifacts",
    )
    parser.add_argument(
        "--no-poetry",
        action="store_true",
        help="Don't use Poetry venv, use system Python/maturin",
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="Enable verbose logging",
    )
    args = parser.parse_args(argv)
    
    if args.verbose:
        LOGGER.setLevel(logging.DEBUG)

    LOGGER.info("=" * 60)
    LOGGER.info("Building rs-parser for cadicalc")
    LOGGER.info("=" * 60)
    
    # Show environment info
    if not args.no_poetry:
        poetry_python = get_poetry_python()
        if poetry_python:
            result = subprocess.run(
                [str(poetry_python), "--version"],
                capture_output=True,
                text=True
            )
            LOGGER.info("Target Python: %s", result.stdout.strip())
        else:
            LOGGER.warning("Poetry Python not found, will use system Python")
    
    if not args.skip_build:
        LOGGER.info("Building with maturin (profile: %s)...", args.profile)
        run_maturin_build(
            args.profile,
            use_poetry_env=not args.no_poetry,
            develop=args.develop
        )
        LOGGER.info("Build complete!")
    else:
        LOGGER.info("Skipping build, looking for existing artifacts...")

    # Skip artifact copying if using maturin develop (it installs directly)
    if args.develop:
        LOGGER.info("=" * 60)
        LOGGER.info("✓ Extension installed directly to venv via 'maturin develop'")
        LOGGER.info("=" * 60)
        return 0

    artifact = detect_artifact(args.profile)
    dest = copy_artifact(artifact)
    stub = copy_stub(args.profile)

    LOGGER.info("=" * 60)
    LOGGER.info("✓ Copied extension: %s", dest.relative_to(IMPL_DIR))
    if stub:
        LOGGER.info("✓ Copied type stub: %s", stub.relative_to(IMPL_DIR))
    else:
        LOGGER.warning("⚠ No type stub found")
    LOGGER.info("=" * 60)
    LOGGER.info("Installation complete! You can now use the parser.")

    return 0


if __name__ == "__main__":
    try:
        logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
        sys.exit(main(sys.argv[1:]))
    except Exception as exc:
        LOGGER.error("%s", exc)
        sys.exit(1)
