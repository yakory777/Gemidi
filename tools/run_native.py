#!/usr/bin/env python3
"""Compile and test the same core used by ESP-IDF; stdlib only."""
from pathlib import Path
import os, shutil, subprocess, sys
ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'.build'; BUILD.mkdir(exist_ok=True)
cc=os.environ.get('CC') or shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
if not cc: raise SystemExit('Install a C99 compiler (GCC or Clang).')
flags=['-std=c99','-Wall','-Wextra','-Werror','-pedantic','-I',str(ROOT/'core')]
def compile_one(source,output):
    subprocess.run([cc,*flags,str(ROOT/'core/chimera.c'),str(ROOT/source),'-lm','-o',str(BUILD/output)],check=True)
compile_one('tests/test_core.c','test_core')
subprocess.run([str(BUILD/'test_core')],check=True)
compile_one('tools/render_wav.c','render_wav')
if '--render' in sys.argv:
    out=ROOT/'examples/audio'; out.mkdir(parents=True,exist_ok=True)
    for name in ['tone','beats','pluck','vibrato','noise']:
        subprocess.run([str(BUILD/'render_wav'),str(out/(name+'.wav')),name],check=True)
    print('Rendered 5 WAV examples from C core.')
