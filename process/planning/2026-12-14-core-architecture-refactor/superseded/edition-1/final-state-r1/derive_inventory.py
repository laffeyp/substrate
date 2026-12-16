"""Report frozen core source structure without deriving architectural decisions."""
from pathlib import Path
import json
from verify_inventory import definitions

folder = Path(__file__).resolve().parent
repository = folder.parents[3]
coverage = json.loads((folder / 'COVERAGE.json').read_text())
print(json.dumps({path: sorted(definitions(repository / path)) for path in coverage['source_paths']}, indent=2))
