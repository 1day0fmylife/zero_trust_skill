#!/usr/bin/env python3
"""Structural checks only; does not assess implementation security."""
from pathlib import Path
import re
import json

root = Path(__file__).resolve().parents[1]
required = ['README.md','SKILL.md','GUIDE.md','references/controls.md',
            'references/enterprise.md','references/cloud-native.md',
            'references/isolated.md','references/operations.md',
            'templates/architecture.md','templates/audit.md','templates/pr-review.md',
            'templates/migration.md','examples/inventory-access.md',
            'sources/README.md','scripts/fetch-sources.sh','tests/skill-evaluation.md',
            'references/implementation.md', 'references/identity.md', 'references/control-crosswalk.md', 'references/ot-ics.md', 'references/maturity.md', 'references/nsa-pillars.md', 'templates/maturity-assessment.md', 'templates/control-assessment.md', '.github/workflows/validate.yml', 'data/catalog.json', 'data/crosswalk.json', 'references/evidence.md', 'sources/oscal-lock.json', 'scripts/oscal_sources.py', 'scripts/audit.py', 'scripts/catalog.py', 'tests/test_validation.py', 'examples/assessment.example.json', 'references/profiles/network.md', 'references/profiles/device.md', 'references/profiles/application.md', 'references/profiles/infrastructure.md', 'references/profiles/data.md', 'references/profiles/administration.md', 'data/profiles.json', 'templates/profile-review.md', 'scripts/profile_scope.py', 'tests/test_profiles.py', 'references/profiles/policy.md', 'policies/README.md', 'policies/contract.md', 'policies/vectors.json', 'policies/rego/inventory.rego', 'policies/cedar/inventory.cedar', 'policies/cedar/schema.json', 'policies/tools-lock.json', 'scripts/policy_lab.py', 'scripts/fetch_policy_tools.py', 'tests/test_policy_lab.py', 'templates/policy-review.md', 'references/profiles/assurance.md', 'assurance/README.md', 'assurance/model.example.json', 'scripts/assurance.py', 'tests/test_assurance.py', 'templates/architecture-assurance.md', 'references/profiles/compliance.md', 'oscal/README.md', 'oscal/schemas-lock.json', 'requirements-oscal.txt', 'scripts/oscal_schema.py', 'tests/test_oscal_schema.py', 'templates/oscal-review.md', 'oscal/examples/catalog.json', 'oscal/examples/profile.json', 'oscal/examples/component-definition.json', 'oscal/examples/ssp.json', 'oscal/examples/ap.json', 'oscal/examples/ar.json', 'oscal/examples/poam.json', 'references/profiles/scm.md', 'integrations/scm/README.md', 'scripts/scm_import.py', 'tests/test_scm_import.py', 'references/profiles/config-review.md', 'review/README.md', 'review/rules.json', 'review/fixtures/pod.json', 'review/fixtures/compose.json', 'scripts/config_review.py', 'tests/test_config_review.py', 'templates/config-review.md', 'evaluation/README.md', 'evaluation/prompts.json', 'evaluation/answer-key.json', 'evaluation/fixtures/reference.synthetic.json', 'evaluation/fixtures/partial.synthetic.json', 'scripts/evaluate_agent.py', 'scripts/evaluation_fixtures.py', 'tests/test_evaluate_agent.py', 'templates/agent-evaluation.md']
for f in required:
    assert (root / f).is_file(), f'Missing {f}'
    assert (root / f).stat().st_size > 0, f'Empty {f}'
skill = (root/'SKILL.md').read_text()
assert skill.startswith('---\nname: zero-trust-architecture\ndescription: ')
assert '\n---\n' in skill[4:]
controls = (root/'references/controls.md').read_text()
expected = {f'ZT-{i:02d}' for i in range(1,14)} | {f'ZTA-{i}' for i in range(14,17)} | {f'ID-SEG-REC-{i}' for i in range(1,6)} | {f'MON-CNA-REQ-{i}' for i in range(1,5)} | {f'MON-DATA-USE-{i}' for i in range(1,3)} | {f'ENG-{i:02d}' for i in range(1,90)}
ids = re.findall(r'^\| ([A-Z][A-Z0-9-]+) \|', controls, flags=re.M)
ids = [i for i in ids if i != "ID"]
assert len(ids) == len(set(ids)), 'Duplicate control IDs'
assert set(ids) == expected, (set(ids)-expected, expected-set(ids))
# Ensure the rendered table is contiguous and JSON mirrors the Markdown.
assert not re.search(r"^\| [A-Z][A-Z0-9-]+ \|[^\n]*\n\s*\n\| [A-Z][A-Z0-9-]+ \|", controls, flags=re.M), "split control table"
catalog = json.loads((root/'data/catalog.json').read_text(encoding='utf-8'))
rows = [m for m in re.findall(r'^\| ([A-Z][A-Z0-9-]+) \| ([^|\n]+) \| ([^|\n]+) \| ([^|\n]+) \|$', controls, flags=re.M) if m[0] != 'ID']
assert [(c['id'],c['source'],c['result'],c['evidence']) for c in catalog['controls']] == [tuple(s.strip() for s in row) for row in rows], 'catalog drift'
crosswalk = json.loads((root/'data/crosswalk.json').read_text(encoding='utf-8'))
mapping_md = (root/'references/control-crosswalk.md').read_text(encoding='utf-8')
mapping_rows = re.findall(r'^\| ([A-Z][A-Z0-9,-]+(?: [A-Z0-9,-]+)*) \| ([A-Z][A-Z0-9,-]+(?: [A-Z0-9,-]+)*) \| ([^|\n]+) \|$', mapping_md, flags=re.M)
assert crosswalk['mappings'] == [dict(local_ids=[s.strip() for s in a.split(',')],nist_ids=[s.strip().lower() for s in b.split(',')],evidence=c.strip(),relation='related') for a,b,c in mapping_rows], 'crosswalk drift'
for mapping in crosswalk['mappings']:
    assert set(mapping['local_ids']) <= expected
    assert all(re.fullmatch(r'[a-z]{2}-[0-9]+(?:\.[0-9]+)?', cid) for cid in mapping['nist_ids'])
profiles = json.loads((root/'data/profiles.json').read_text(encoding='utf-8'))
assert profiles['catalog_version'] == catalog['version'] == '0.9.0'
assert {p['id'] for p in profiles['profiles']} == {'network','device','application','infrastructure','data','administration','policy','assurance','compliance','scm','config-review'}
assert len(profiles['profiles']) == 11
new_ids = []
for p in profiles['profiles']:
    scope = p['control_ids']
    assert len(scope) == len(set(scope)) and set(scope) <= expected
    profile_path = root / p['reference']
    assert p['reference'] in required and profile_path.is_file()
    profile_text = profile_path.read_text(encoding='utf-8')
    own_ids = re.findall(r'^\| (ENG-[0-9]+) \|', profile_text, flags=re.M)
    assert len(own_ids) == (10 if p['id'] in {'policy','assurance'} else 5) and set(own_ids) <= set(scope)
    new_ids.extend(own_ids)
assert len(new_ids) == 65 and set(new_ids) == {f'ENG-{i}' for i in range(25,90)}
for file in root.rglob('*.md'):
    if '.git' in file.relative_to(root).parts:
        continue
    content = file.read_text(encoding='utf-8')
    for target in re.findall(r'\]\(([^)]+)\)', content):
        if target.startswith(('https://','http://','#')):
            continue
        assert (file.parent / target.split('#')[0]).exists(), f'Broken link: {file}: {target}'
print(f'PASS: {len(required)} required files, {len(ids)} unique controls, synchronized catalog/crosswalk, relative Markdown links and skill metadata')
