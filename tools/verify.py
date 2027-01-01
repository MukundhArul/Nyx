"""Run Windows checks in isolated Qt processes and optionally package Nyx."""
import argparse
import hashlib
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("cat.ico", "sprites/nyx.png", "sprites/nyx.json",
          "sprites/billy.png", "sprites/billy.json")


def run_tests():
    for name in ASSETS:
        if not (ROOT / name).is_file():
            raise FileNotFoundError(f"Missing required asset: {name}")
    tests = sorted((ROOT / "tests").glob("test_*.py"))
    if not tests:
        raise RuntimeError("No test scripts found")
    for test in tests:
        print(f"Running {test.name}", flush=True)
        # The fullscreen test needs native Windows handles. The keyboard tests
        # choose their own offscreen backend. Never disable Python assertions.
        env = os.environ.copy()
        for key in ("QT_QPA_PLATFORM", "PYTHONOPTIMIZE"):
            env.pop(key, None)
        subprocess.run([sys.executable, "-E", str(test)], cwd=ROOT,
                       env=env, check=True, timeout=120)


def validate(exe):
    import pefile
    from PyInstaller.archive.readers import CArchiveReader

    with pefile.PE(str(exe), fast_load=True) as pe:
        if pe.FILE_HEADER.Machine != 0x8664 or pe.OPTIONAL_HEADER.Subsystem != 2:
            raise ValueError("Expected a Windows x64 GUI executable")
    archive = CArchiveReader(str(exe))
    for name in ASSETS:
        if archive.extract(str(Path(name))) != (ROOT / name).read_bytes():
            raise ValueError(f"Bundled asset differs from source: {name}")
    for name in archive.toc:
        if Path(name).name.lower() in {"settings.json", "settings.json.bak", "nyx.portable"}:
            raise ValueError(f"Unexpected profile file: {name}")
    # No adjacent source, virtual environment, sprites or developer profile.
    env = os.environ.copy()
    for key in ("PYTHONHOME", "PYTHONPATH", "QT_PLUGIN_PATH", "QT_QPA_PLATFORM",
                "QT_QPA_PLATFORM_PLUGIN_PATH", "VIRTUAL_ENV"):
        env.pop(key, None)
    env["PATH"] = os.pathsep.join([os.environ["SystemRoot"] + r"\System32", os.environ["SystemRoot"]])
    env["LOCALAPPDATA"] = str(exe.parent)
    subprocess.run([str(exe), "--smoke-test"], cwd=exe.parent, env=env, timeout=45, check=True)
    if (exe.parent / "Nyx").exists() or (exe.parent / "settings.json").exists():
        raise RuntimeError("Smoke test wrote a persistent profile")


def build():
    output = ROOT / "dist"
    output.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as temp:
        stage = Path(temp)
        command = [sys.executable, "-m", "PyInstaller", "--onefile", "--windowed",
                   "--name", "Nyx", "--icon", str(ROOT / "cat.ico"), "--noupx", "--clean",
                   "--distpath", str(stage / "package"), "--workpath", str(stage / "work"),
                   "--specpath", str(stage), "--log-level", "WARN"]
        for name in ASSETS:
            command.extend(["--add-data", f"{ROOT / name};{Path(name).parent}"])
        subprocess.run([*command, str(ROOT / "app.py")], cwd=ROOT, check=True, timeout=600)
        exe = stage / "package" / "Nyx.exe"
        validate(exe)
        with exe.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        checksum = exe.with_suffix(".exe.sha256")
        checksum.write_text(f"{digest}  Nyx.exe\n", encoding="ascii")
        exe.replace(output / exe.name)
        checksum.replace(output / checksum.name)
        print(f"Verified dist/Nyx.exe  SHA-256 {digest}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build", action="store_true", help="also build and smoke-test the executable")
    args = parser.parse_args()
    run_tests()
    if args.build:
        build()
