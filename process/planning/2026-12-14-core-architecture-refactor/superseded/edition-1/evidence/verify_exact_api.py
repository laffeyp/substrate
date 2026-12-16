"""Static feasibility only; this does not execute the target implementation."""
from pathlib import Path
import subprocess
import sys
import tempfile
root = Path(__file__).resolve().parent
with tempfile.TemporaryDirectory(prefix="substrate-core-api-") as directory:
    target = Path(directory)
    (target / "core_target_api.pyi").write_text((root.parent / "final-state-r1/API.py.txt").read_text())
    for name in ("positive", "negative"):
        fixture = target / (name + ".py")
        fixture.write_text((root / ("exact-api-" + name + ".py.txt")).read_text())
        result = subprocess.run([sys.executable, "-m", "mypy", "--strict", "--python-version", "3.12", str(target / "core_target_api.pyi"), str(fixture)], capture_output=True, text=True)
        print(name + ":\n" + result.stdout + result.stderr)
        if name == "positive":
            assert result.returncode == 0
        else:
            assert result.returncode == 1 and result.stdout.count("error:") == 4
            assert result.stdout.count("[arg-type]") == 2
            assert result.stdout.count("[attr-defined]") == 2
