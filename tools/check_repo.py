#!/usr/bin/env python3
"""Validate local links, JSON data, patch ports and planning CSV files."""
from pathlib import Path
import csv,json,re,sys
ROOT=Path(__file__).resolve().parents[1]
errors=[]; count=0
def fail(message): errors.append(message)
for path in ROOT.rglob('*.md'):
    if '.git' in path.parts:continue
    text=path.read_text(encoding='utf-8')
    for dest in re.findall(r'!?\[[^\]]*\]\(([^)]+)\)',text):
        dest=dest.split('#')[0]
        if not dest or '://' in dest or dest.startswith('mailto:'):continue
        if not (path.parent/dest).exists():fail(f'{path.relative_to(ROOT)}: missing {dest}')
    count+=1
data={}
for path in ROOT.rglob('*.json'):
    if '.git' in path.parts:continue
    try:data[path]=json.loads(path.read_text(encoding='utf-8'))
    except Exception as exc:fail(f'{path}: {exc}')
catalog=json.loads((ROOT/'hardware/module-catalog.json').read_text(encoding='utf-8'))
modules={m['id']:m for m in catalog['modules']}
if len(modules)!=len(catalog['modules']):fail('duplicate module IDs')
for slug in modules:
    if not (ROOT/'modules'/f'{slug}.md').exists():fail(f'missing brief: {slug}')
for path,p in data.items():
    if path.parent.name!='patches':continue
    for instance,slug in p['instances'].items():
        if slug not in modules:fail(f'{path.name}: unknown module {slug}')
    for cable in p['connections']:
        try:
            endpoints=[]
            for key,direction in [('from','out'),('to','in')]:
                inst,port=cable[key].split('.')
                spec=modules[p['instances'][inst]]['ports'][port]
                if spec['direction']!=direction:fail(f'{path.name}: direction {cable[key]}')
                endpoints.append(spec['type'])
            if endpoints[0]!=endpoints[1]:fail(f'{path.name}: incompatible signal types {endpoints}')
        except (KeyError,ValueError) as exc:fail(f'{path.name}: invalid endpoint {exc}')
for path in ROOT.rglob('*.csv'):
    rows=list(csv.reader(path.open(encoding='utf-8-sig',newline=''),delimiter=';' if 'bench5' in path.parts else ','))
    if not rows or any(len(r)!=len(rows[0]) for r in rows):fail(f'{path}: malformed CSV')
if errors:
    print('\n'.join(errors));sys.exit(1)
print(f'PASS: {count} Markdown files, {len(data)} JSON files, {len(modules)} modules; links, patches, CSV')
