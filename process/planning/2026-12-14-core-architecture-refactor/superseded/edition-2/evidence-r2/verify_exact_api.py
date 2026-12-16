"""Check target authoring types without claiming implementation behavior."""
from pathlib import Path
import json
import re
import subprocess
import sys
import tempfile
root = Path(__file__).resolve().parent
results = []
with tempfile.TemporaryDirectory(prefix="substrate-core-r2-api-") as directory:
    target = Path(directory)
    contract = target / "core_target_api.pyi"
    contract.write_text((root.parent / "final-state-r2/API.py.txt").read_text())
    for label, source in (("positive", root.parent / "final-state-r2/AUTHORING.py.txt"), ("negative", root / "exact-api-negative.py.txt")):
        fixture = target / (label + ".py")
        fixture.write_text(source.read_text() + ("\n" + (root / "union-types.py.txt").read_text() if label == "positive" else ""))
        result = subprocess.run([sys.executable, "-m", "mypy", "--strict", "--python-version", "3.12", str(contract), str(fixture)], capture_output=True, text=True)
        output = result.stdout + result.stderr
        print(label + ":\n" + output)
        if label == "positive":
            assert result.returncode == 0, output
        else:
            expected = {number: line.split("# expect: ")[1].strip() for number, line in enumerate(source.read_text().splitlines(), 1) if "# expect: " in line}
            observed = {}
            for line in output.splitlines():
                match = re.search(r"negative\.py:(\d+): error: .*\[([^]]+)\]", line)
                if match:
                    observed.setdefault(int(match[1]), set()).add(match[2])
            assert result.returncode == 1 and observed == {n: {code} for n, code in expected.items()}, output
            assert output.count("error:") == len(expected), output
        results.append(dict(case=label, exit_code=result.returncode, output=output))
(root / "TYPE-VALIDATION.json").write_text(json.dumps(dict(observation_domain="exact target stubs and authoring fixtures only", cases=results), indent=2) + "\n")
