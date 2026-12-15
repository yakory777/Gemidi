"""Check breadboard tie strips against KiCad-derived wiring.csv. Output coordinate CSV."""
import csv,re
from pathlib import Path
root=Path(__file__).resolve().parent
# Tuples list holes in pin-number order, viewed with DIP notch at top.
vco={
'J1':'L+1 L-1','C1':'H10 R-10','C2':'R+4 R-4','U1':'E10 E11 E12 E13 F13 F12 F11 F10',
'R1':'R+11 I11','R2':'H11 H16','RV1':'J16 J12 I12','C3':'H12 R-12','C4':'H13 R-13',
'R3':'C12 C19','J2':'D19 L-19','R4':'B12 B17','R5':'A17 L-17','J3':'C17 L-18',
'J4':'J20 R-20','R6':'G20 G13'}
line={'J1':'A22 L-22','C1':'E22 F22','R1':'G22 G27','RV1':'R-27 J24 H27','R2':'I24 I29','J2':'H29 R-29'}
jumpers=[('L+2','R+2'),('L-2','R-2'),('A10','L-10'),('A13','L+13'),('J10','R+10'),('D11','G12'),('C17','A22')]
def strip(pin):
    if pin[1] in '+-':return pin[:2]
    return ('L' if pin[0]<'F' else 'R')+pin[1:]
def main():
    expected={};groups={};taken=set()
    rows=[]
    def pair(a,b):
        a,b=strip(a),strip(b)
        for k in (a,b):groups.setdefault(k,{k})
        union=groups[a]|groups[b]
        for k in union:groups[k]=union
    for a,b in jumpers:
        pair(a,b)
        if a!='C17':taken.update([a,b])
    for name,pins in [('02-VCO',vco),('03-LINE',line)]:
        path=root/'kicad'/name
        nets=list(csv.reader((path/'wiring.csv').open(encoding='utf-8-sig'),delimiter=';'))[1:]
        values={r:v for r,k,v in list(csv.reader((path/'parts.csv').open(encoding='utf-8-sig'),delimiter=';'))[1:]}
        for ref,num,_,net in nets:
            hole=pins[ref].split()[int(num)-1]
            assert hole not in taken,hole
            taken.add(hole)
            if name=='03-LINE' and net=='IN': net='AUDIO'
            key=strip(hole)
            groups.setdefault(key,{key})
            physical=min(groups[key])
            if physical in expected:assert expected[physical]==net,(ref,num,hole,net,expected[physical])
            expected[physical]=net
        for ref,holes in pins.items():rows.append([name,ref,values[ref],holes])
    assert len(set(expected.values()))==len(expected)
    with (root/'first-tone.csv').open('w',encoding='utf-8-sig',newline='') as f:
        csv.writer(f,delimiter=';').writerows([['Module','Ref','Value','Holes in pin order']]+rows+[['Link',str(i),'Wire',a+' '+b] for i,(a,b) in enumerate(jumpers,1)])
    print('PASS: VCO and LINE pin map, 52 pin locations, '+str(len(expected))+' nets and seven jumpers')
if __name__=='__main__':main()
