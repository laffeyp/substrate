"""Copy frozen reviewed grammar assets into an explicitly selected staging checkout."""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile

FROZEN_MANIFEST = 'MATERIALIZATION-SOURCES.json'
ASSET_GRAMMAR = 'GRAMMAR-2026-12-14-core-substrate-r2.json'
ASSET_RATIONALE = 'GRAMMAR-2026-12-14-core-substrate-r2.md'
ASSET_SCHEMA = 'LIFECYCLE-DATA-SCHEMAS-r2.json'
OUTPUTS = (
    'process/signals/0.9.json',
    'process/signals/0.9-rationale.md',
    'process/signals/0.9-lifecycle.schema.json',
    'src/substrate/event/lifecycle-v2.schema.json',
    'process/signals/0.9-materialization.json',
)


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value: object) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode()


def reject_symlink_ancestors(root: Path, path: Path) -> None:
    current = path
    while current != root:
        if current.is_symlink():
            raise ValueError(f'symlink output path is not permitted: {current}')
        if root not in current.parents:
            raise ValueError('output escapes destination')
        current = current.parent


def load_assets(directory: Path) -> tuple[dict, dict[str, bytes]]:
    manifest = json.loads((directory / FROZEN_MANIFEST).read_text())
    data = {}
    for name, expected in manifest['assets'].items():
        payload = (directory / name).read_bytes()
        if digest(payload) != expected:
            raise ValueError(f'frozen source asset changed: {name}')
        data[name] = payload
    return manifest, data


def replace_schema_references(value: object) -> object:
    if isinstance(value, dict):
        return {key: replace_schema_references(item) for key, item in value.items()}
    if isinstance(value, list):
        return [replace_schema_references(item) for item in value]
    if isinstance(value, str):
        return value.replace(ASSET_SCHEMA, '0.9-lifecycle.schema.json')
    return value


def render_rationale(text: str, manifest: dict, timestamp: str, actor: str, review: str) -> str:
    mappings = {
        ASSET_SCHEMA: '0.9-lifecycle.schema.json',
        ASSET_GRAMMAR: '0.9.json',
        ASSET_RATIONALE: '0.9-rationale.md',
    }
    provenance = manifest['markdown_citations']

    def rebase(match: re.Match[str]) -> str:
        label, target = match.groups()
        if target.startswith(('https://', 'http://', '#')):
            return match.group(0)
        if target in mappings:
            return f'[{label}]({mappings[target]})'
        if target not in provenance:
            raise ValueError(f'new unfrozen rationale citation: {target}')
        record = provenance[target]
        return f'{label} (source `{record["path"]}`, SHA-256 `{record["sha256"]}`)'

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', rebase, text)
    # Preserve the complete reviewed body as frozen provenance rather than claiming
    # this runtime vocabulary was already installed when planning was performed.
    body = text[text.index('## Sources, precedence and notation'):]
    body = body.replace('edition: r2\ndate: 2026-12-14\nstatus: candidate\nlocked: false\nlocked_at: null\nlocked_by: null',
                        f'edition: 0.9\ndate: {timestamp[:10]}\nstatus: target-specification-ratified\nlocked: true\nlocked_at: {timestamp}\nlocked_by: {actor}')
    body = body.replace('This document does not execute K2\'s final lock/sign-off step because the requested deliverable is a candidate.',
                        'This materialization records the target vocabulary lock; it does not claim runtime compliance.')
    body = body.replace('Exact conditional schemas are resolved in r2. Independent correctness review precedes target-specification ratification; runtime tests and production vocabulary changes remain separate work.',
                        'Exact conditional schemas are resolved in the reviewed r2 source; this materialization records target-specification ratification. Runtime conformance remains separately evidenced.')
    return (f'# Substrate vocabulary 0.9 — integrated rationale\n\n'
            f'Locked at `{timestamp}` by `{actor}` against review `{review}`. Lifecycle schema version 2. '
            'Materialized from the frozen reviewed r2 sources listed in '
            '[0.9-materialization.json](0.9-materialization.json). '
            'The lock fixes target meaning; it does not certify runtime implementation. Historical 0.8/@1 evidence remains unchanged. '
            'Statements describing the planning task in the retained body refer to that source artifact, not to the present materialization.\n\n' + body)


def prepare(directory: Path, destination: Path, timestamp: str, actor: str, review: str,
            old_expected: str | None) -> tuple[dict[str, bytes], dict]:
    manifest, assets = load_assets(directory)
    old = destination / 'process/signals/0.8.json'
    old_hash = digest(old.read_bytes()) if old.is_file() else None
    if old_expected is not None and old_hash != old_expected:
        raise ValueError('existing 0.8 hash does not match supplied evidence')
    grammar = replace_schema_references(json.loads(assets[ASSET_GRAMMAR]))
    grammar.update(version='0.9', prior_version='0.8', locked=True, locked_at=timestamp,
                   locked_by=actor, status='target-specification-ratified',
                   authoritative_rationale='0.9-rationale.md', production_vocabulary_changed=True)
    grammar['ratification_reference'] = review
    grammar['sources'] = {'frozen_provenance': '0.9-materialization.json',
                          'citations': manifest['grammar_source_citations']}
    grammar['builder_contract'] = 'implementation card embeds frozen source; not a runtime dependency'
    grammar['planned_runtime_vocabulary'] = {
        'version': '0.9', 'lifecycle_schema_version': 2,
        'status': 'materialized target contract; runtime compliance separate',
        'schema': '0.9-lifecycle.schema.json',
        'historical_version': '0.8', 'historical_sha256': old_hash,
    }
    grammar['materialization'] = {'evidence': '0.9-materialization.json',
                                  'source_edition': 'core-candidate-r2'}
    schema = json.loads(assets[ASSET_SCHEMA])
    schema.update(locked=True, locked_at=timestamp, locked_by=actor,
                  status='target-specification-ratified',
                  title='Substrate vocabulary 0.9 lifecycle/data schemas')
    schema['$id'] = 'urn:substrate:vocabulary:0.9:lifecycle-data'
    schema['description'] = ('Exact lifecycle @2 target contract. Historical @1 is read-only evidence. '
                             'x-relations and x-boundary-validation require semantic checks beyond JSON Schema shape.')
    schema['sources'] = {'frozen_provenance': '0.9-materialization.json',
                         'citations': manifest['schema_source_citations']}
    schema['planned_runtime_vocabulary'] = grammar['planned_runtime_vocabulary']
    schema_bytes = encoded(schema)
    rationale = render_rationale(assets[ASSET_RATIONALE].decode(), manifest, timestamp, actor, review)
    rendered = {
        OUTPUTS[0]: encoded(grammar), OUTPUTS[1]: rationale.encode(),
        OUTPUTS[2]: schema_bytes, OUTPUTS[3]: schema_bytes,
    }
    record = {'version': '0.9', 'locked_at': timestamp, 'locked_by': actor,
              'ratification_reference': review, 'source_manifest': manifest,
              'prior_vocabulary': {'path': 'process/signals/0.8.json', 'sha256': old_hash},
              'outputs': {name: digest(payload) for name, payload in rendered.items()},
              'current_pointer': '0.9.json',
              'verification_scope': 'frozen source integrity, exact copies/references; no runtime compliance claim'}
    rendered[OUTPUTS[4]] = encoded(record)
    # These are destination-relative references, independent of where opaque assets were supplied.
    assert grammar['data_schema_contract']['file'] == '0.9-lifecycle.schema.json'
    assert all(tag['payload_schema']['$ref'].startswith('0.9-lifecycle.schema.json#/$defs/')
               for tag in grammar['tags'])
    assert grammar['locked'] and schema['locked']
    assert rendered[OUTPUTS[2]] == rendered[OUTPUTS[3]]
    for target in re.findall(r'\]\(([^)]+)\)', rationale):
        if not target.startswith(('http://', 'https://', '#')):
            assert 'process/signals/' + target in rendered, target
    return rendered, record


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--destination', required=True, type=Path)
    parser.add_argument('--locked-at', required=True, help='Actual UTC ISO-8601 timestamp, ending Z')
    parser.add_argument('--locked-by', required=True)
    parser.add_argument('--review-reference', required=True)
    parser.add_argument('--prior-0.8-sha256', dest='prior_0_8_sha256')
    parser.add_argument('--staging', action='store_true', help='Explicitly attest destination is the intended staging checkout')
    parser.add_argument('--dry-run', action='store_true', help='Validate and report exact output hashes without writing')
    args = parser.parse_args()
    if not args.staging:
        parser.error('explicit --staging is required')
    if not args.locked_at.endswith('Z'):
        parser.error('--locked-at must end Z')
    datetime.datetime.fromisoformat(args.locked_at.replace('Z', '+00:00'))
    if not args.locked_by.strip() or not args.review_reference.strip():
        parser.error('lock actor and review reference must be nonempty')
    destination = args.destination.expanduser().resolve()
    if not destination.is_dir():
        parser.error('destination must already exist')
    assets = Path(__file__).resolve().parent
    frozen = json.loads((assets / FROZEN_MANIFEST).read_text())
    source_checkout = Path(frozen['source_checkout_at_freeze']).resolve()
    if destination == source_checkout:
        parser.error('refusing source checkout; select a separate explicit staging checkout')
    outputs, record = prepare(assets, destination, args.locked_at, args.locked_by,
                              args.review_reference, args.prior_0_8_sha256)
    for name, payload in outputs.items():
        path = destination / name
        reject_symlink_ancestors(destination, path)
        if path.exists() and path.read_bytes() != payload:
            raise ValueError(f'refusing to overwrite different existing locked artifact: {name}')
    current = destination / 'process/signals/current.json'
    if current.exists() and not current.is_symlink():
        raise ValueError('current.json must be absent or a symlink; refusing to replace a real file')
    old = destination / 'process/signals/0.8.json'
    before = old.read_bytes() if old.is_file() else None
    if not args.dry_run:
        for name, payload in outputs.items():
            path = destination / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if not path.exists():
                # Exclusive creation: a concurrent/different materialization is never overwritten.
                with path.open('xb') as handle:
                    handle.write(payload)
        current.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.vocab-link-', dir=current.parent) as temporary:
            link = Path(temporary) / 'current.json'
            link.symlink_to('0.9.json')
            os.replace(link, current)
        if before is not None and old.read_bytes() != before:
            raise AssertionError('historical 0.8 changed')
        for name, payload in outputs.items():
            assert (destination / name).read_bytes() == payload
        assert current.is_symlink() and os.readlink(current) == '0.9.json'
    print(json.dumps({'dry_run': args.dry_run, 'destination': str(destination),
                      'output_sha256': {name: digest(payload) for name, payload in outputs.items()},
                      'prior_0.8_sha256': record['prior_vocabulary']['sha256'],
                      'current_pointer': '0.9.json', 'runtime_compliance_asserted': False}, indent=2))


if __name__ == '__main__':
    main()
