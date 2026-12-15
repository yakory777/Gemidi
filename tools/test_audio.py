#!/usr/bin/env python3
from pathlib import Path
import array,sys,wave,math
root=Path(__file__).resolve().parents[1]
for name in ['tone','beats','pluck','vibrato','noise']:
    with wave.open(str(root/'examples/audio'/f'{name}.wav'),'rb') as f:
        assert (f.getnchannels(),f.getsampwidth(),f.getframerate(),f.getnframes())==(1,2,24000,96000)
        a=array.array('h');a.frombytes(f.readframes(f.getnframes()))
        if sys.byteorder!='little':a.byteswap()
        peak=max(abs(x) for x in a)
        assert 100<peak<=8192,(name,peak)
        rms=math.sqrt(sum(x*x for x in a)/len(a))
        assert rms>20,(name,rms)
        assert max(abs(x) for x in a[-2400:])<=1,(name,'tail should be silent')
print('PASS: 5 WAV files: format, duration, level, non-silence and release tails')
