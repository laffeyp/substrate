"""Check card scopes, complete target ownership and executable dependency order."""
from pathlib import Path
import ast
import csv
import json
import re


def rows(path: Path) -> list[dict[str, str]]:
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))


folder = Path(__file__).resolve().parent
sprints = rows(folder / 'SPRINTS.tsv')
identifiers = {r['id'] for r in sprints}
assert len(identifiers) == len(sprints)
assert identifiers == {p.stem for p in (folder / 'cards').glob('*.md')}
done: set[str] = set()
while done != identifiers:
    ready = {r['id'] for r in sprints if set(filter(None, r['prerequisites'].split(','))) <= done}
    assert ready - done, 'dependency cycle or unknown prerequisite'
    done |= ready
scope = rows(folder / 'SPRINT-SCOPE.tsv')
operations = rows(folder / 'FILE-OPERATIONS.tsv')
assert all(r['sprint'] in identifiers for r in scope)
for operation in operations:
    if operation['scope'] != 'core':
        assert operation['action'] == 'retain' and not operation['primary_sprint']
        continue
    matches = [r for r in scope if r['current_path'] == operation['current_path'] and r['target_path'] == operation['target_path']]
    assert len(matches) == 1 and matches[0]['sprint'] == operation['primary_sprint'], operation
    card = (folder / 'cards' / (operation['primary_sprint'] + '.md')).read_text()
    assert (operation['target_path'] or operation['current_path']) in card
api_cards = {'CR-020','CR-030','CR-031','CR-032','CR-040','CR-042','CR-050','CR-060'}
for identifier in api_cards:
    card = (folder / 'cards' / (identifier+'.md')).read_text()
    assert '## Exact signature contract' in card, identifier
    assert '```python' in card
for row in rows(folder / 'CHECKPOINTS.tsv'):
    assert row['checkpoint'] in identifiers and row['pending_owner'] in identifiers
symbol_rows = rows(folder.parent / 'final-state-r1/SYMBOL-MOVES.tsv')
opening = next(r for r in symbol_rows if r['old_symbol'] == 'opening_frames')
assert opening['action'] == 'remove' and not opening['new_owner']
# Every canonical declaration must occur verbatim in its source owner's card.
api = (folder.parent / 'final-state-r1/API.py.txt').read_text()
lines = api.splitlines()
owners = {}
owner = None
for number, line in enumerate(lines, 1):
    if line.startswith('# owner: '):
        owner = 'src/substrate/' + line.removeprefix('# owner: ')
    owners[number] = owner
checked = 0
for node in ast.parse(api).body:
    if not isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef, ast.TypeAlias, ast.AnnAssign)):
        continue
    owner = owners[node.lineno]
    if owner is None:
        continue
    owner_cards = {r['primary_sprint'] for r in operations if r['target_path'] == owner and r['scope'] == 'core'}
    assert len(owner_cards) == 1, (owner, owner_cards)
    identifier = owner_cards.pop()
    start = min([node.lineno] + [d.lineno for d in getattr(node, 'decorator_list', [])])
    declaration = '\n'.join(lines[start - 1:node.end_lineno])
    assert declaration in (folder / 'cards' / (identifier + '.md')).read_text(), (identifier, owner, getattr(node, 'name', 'assignment'))
    checked += 1
print(json.dumps({'status':'pass','sprints':len(sprints),'scope_rows':len(scope),'implementation_started':False,'owned_api_declarations_checked':checked}))
