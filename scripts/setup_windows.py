"""Set up the local viewer on Windows. Run with Python 3.11 or newer."""

import os
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ENV = ROOT / ".venv"
PYTHON = ENV / "Scripts/python.exe"
CAIRO = ENV / "cairo"
MAMBA = ENV / "Library/bin/micromamba.exe"
MODEL_URL = "https://huggingface.co/Yytsi/floorplan-to-3d-walls/resolve/main"


def run(*args):
    subprocess.run(args, cwd=ROOT, check=True)


def download(url, target):
    # A failed download should never look like a finished model on the next run.
    if target.is_file() and target.stat().st_size:
        return
    partial = target.with_suffix(target.suffix + ".part")
    run("curl.exe", "-fL", "--retry", "2", url, "-o", partial)
    partial.replace(target)


def setup_cairo():
    if (CAIRO / "Library/bin/cairo.dll").is_file():
        return
    # Running micromamba create again can remove files a live viewer still uses.
    if CAIRO.exists():
        sys.exit(f"Missing cairo.dll. Stop the viewer, rename {CAIRO} to a backup, and rerun setup.")
    if not MAMBA.is_file():
        archive = ENV / "micromamba.tar.bz2"
        download("https://micro.mamba.pm/api/micromamba/win-64/latest", archive)
        run("tar.exe", "-xjf", archive, "-C", ENV, "Library/bin/micromamba.exe")
    run(
        MAMBA, "create", "--no-rc", "-y", "-r", ENV / "mamba", "-p", CAIRO,
        "-c", "conda-forge", "cairo=1.18.4", "libfreetype6=2.14.*", "libzlib=1.3.1",
    )


def main():
    if sys.platform != "win32" or sys.version_info < (3, 11):
        sys.exit("Run this script on Windows with Python 3.11 or newer.")
    if not PYTHON.is_file():
        venv.create(ENV, with_pip=True)
    setup_cairo()
    bin_dir = str(CAIRO / "Library/bin")
    os.environ["CAIROCFFI_DLL_DIRECTORIES"] = bin_dir
    os.environ["PATH"] = bin_dir + os.pathsep + os.environ["PATH"]
    # Avoid reinstalling packages while an existing viewer may be using them.
    check = [PYTHON, "-X", "utf8", "-c", "import uvicorn, server.main"]
    if subprocess.run(check, cwd=ROOT, stderr=subprocess.DEVNULL).returncode:
        run(PYTHON, "-m", "pip", "install", "-e", ".[serve]")
        run(*check)
    weights = ROOT / "weights"
    weights.mkdir(exist_ok=True)
    for name in ("best.safetensors", "config.yaml"):
        download(f"{MODEL_URL}/{name}", weights / name)
    print(r"Setup complete. Run .\dev.cmd to start the viewer.")


if __name__ == "__main__":
    main()
