# sucuri/cli.py

"""
CLI utility to create an isolated virtual environment,
install dependencies, and execute a Python script.

Usage:
    sucuri script.py

Behavior:
    - Creates a .sucuri_venv directory next to the script (if not present)
    - Upgrades pip inside the environment
    - Installs dependencies from requirements.txt (if found)
    - Executes the target script using the environment's Python interpreter

Limitations:
    - Assumes Python 3.8+ is available in PATH
    - Only installs dependencies from requirements.txt in the same directory
    - Does not yet support pyproject.toml parsing
"""

import subprocess
import sys
from pathlib import Path


def run_script_with_env(script_path: str) -> None:
    """
    Create/manage a virtual environment and execute the given script.

    Args:
        script_path (str): Path to the Python script to execute.

    Raises:
        FileNotFoundError: If the script does not exist.
        RuntimeError: If subprocess calls fail.
    """
    script = Path(script_path).resolve()

    if not script.exists():
        raise FileNotFoundError(f"Script not found: {script}")

    project_dir = script.parent
    venv_dir = project_dir / ".sucuri_venv"

    # Create virtual environment if it doesn't exist
    if not venv_dir.exists():
        print("Creating virtual environment...")
        subprocess.run(
            [sys.executable, "-m", "venv", str(venv_dir)],
            check=True
        )

    # Determine platform-specific python path
    if sys.platform == "win32":
        python_bin = venv_dir / "Scripts" / "python.exe"
    else:
        python_bin = venv_dir / "bin" / "python"

    # Upgrade pip
    print("Upgrading pip...")
    subprocess.run(
        [str(python_bin), "-m", "pip", "install", "--upgrade", "pip"],
        check=True
    )

    # Install dependencies if requirements.txt exists
    requirements_file = project_dir / "requirements.txt"
    if requirements_file.exists():
        print("Installing dependencies...")
        subprocess.run(
            [str(python_bin), "-m", "pip", "install", "-r", str(requirements_file)],
            check=True
        )
    else:
        # ASSUMPTION: Only requirements.txt is supported for dependency management
        print("No requirements.txt found. Skipping dependency installation.")

    # Execute script
    print(f"Running {script.name}...\n")
    subprocess.run(
        [str(python_bin), str(script)],
        check=True
    )


if __name__ == "__main__":
    # Minimal behavior check with mock argument
    if len(sys.argv) < 2:
        print("Usage: sucuri <script.py>")
        sys.exit(1)

    run_script_with_env(sys.argv[1])


# TODO:
# - Add support for pyproject.toml (PEP 621 parsing)
# - Add dependency caching mechanism
# - Add optional --rebuild flag
# - Improve cross-platform handling
# - Add logging instead of print statements