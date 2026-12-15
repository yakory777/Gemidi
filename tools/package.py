#!/usr/bin/env python3
"""Build a clean source archive with SHA256 manifest; no git/build/secrets."""
from pathlib import Path
import hashlib,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
EXCLUDE={'.git','.build','build','__pycache__','.venv','managed_components'}
def included(path):
    rel=path.relative_to(ROOT)
    return not any(x in EXCLUDE for x in rel.parts) and path.suffix not in {'.zip','.pyc','.log','.kicad_prl','.lck'} and path.name not in {'sdkconfig','sdkconfig.old'} and not path.name.startswith('.env')
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and included(p) and p.name!='SHA256SUMS.txt')
manifest=ROOT/'SHA256SUMS.txt'
manifest.write_text(''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}\n' for p in files),encoding='utf-8')
files.append(manifest)
dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else ROOT.parent/'CHIMERA_Synth_KiCad_v0.2.0.zip'
if dest.is_relative_to(ROOT):raise SystemExit('Choose an output path outside the repository.')
with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
    for path in files:z.write(path,ROOT.name+'/'+path.relative_to(ROOT).as_posix())
with zipfile.ZipFile(dest) as z:assert z.testzip() is None
print(f'{dest}\n{len(files)} files; {dest.stat().st_size} bytes')
