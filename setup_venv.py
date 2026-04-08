"""
Set up the Python virtual environment and install tools for the wiki vault.

Run once after cloning:
    python setup_venv.py          # install core packages
    python setup_venv.py --full   # install exact pinned versions
"""

import argparse
import subprocess
import sys
import venv
from pathlib import Path

VENV_DIR = Path(".venv")


def main():
    parser = argparse.ArgumentParser(description="Set up wiki vault Python environment")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Install exact pinned versions from requirements.txt",
    )
    args = parser.parse_args()

    if VENV_DIR.exists():
        print(f".venv already exists at {VENV_DIR.resolve()}. Delete it first to reinstall.")
        sys.exit(1)

    print("Creating virtual environment...")
    venv.create(str(VENV_DIR), with_pip=True)

    # Determine pip path
    if sys.platform == "win32":
        pip = VENV_DIR / "Scripts" / "pip.exe"
        activate_cmd = ".venv\\Scripts\\activate"
    else:
        pip = VENV_DIR / "bin" / "pip"
        activate_cmd = "source .venv/bin/activate"

    req_file = "requirements.txt" if args.full else "requirements-core.txt"
    print(f"Installing packages from {req_file}...")
    subprocess.check_call([str(pip), "install", "-r", req_file])

    print()
    print("=" * 60)
    print("Setup complete!")
    print()
    print(f"Activate the venv:  {activate_cmd}")
    print()
    print("GPU acceleration (recommended for large PDFs):")
    print("  NVIDIA/CUDA:")
    print(f"    {activate_cmd}")
    print("    pip install torch --index-url https://download.pytorch.org/whl/cu124")
    print()
    print("Verify:")
    print("    marker_single --help")
    print("    markitdown --help")
    print("=" * 60)


if __name__ == "__main__":
    main()
