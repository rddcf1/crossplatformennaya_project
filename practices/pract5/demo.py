#!/usr/bin/env python3
"""Run all five stages for one chosen VM. Use --stage to show one stage."""
import argparse
import csv
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
EXT={1:'asm',2:'json',3:'csv'}
DUMP={1:'xml',2:'csv',3:'json'}
def call(script,*args):
    subprocess.run([sys.executable,str(ROOT/script),*map(str,args)],check=True)
def read_dump(variant,path):
    if variant==1:return {int(cell.attrib['address']):int(cell.text) for cell in ET.parse(path).getroot()}
    if variant==2:
        with path.open(newline='',encoding='utf-8') as f:return {int(r['address']):int(r['value']) for r in csv.DictReader(f)}
    return {int(k):v for k,v in json.loads(path.read_text())['memory'].items()}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('variant',type=int,choices=(1,2,3))
    p.add_argument('--stage',type=int,choices=range(1,6))
    args=p.parse_args();v=args.variant
    out=ROOT/'generated'/('task%d'%v);out.mkdir(parents=True,exist_ok=True)
    stages=[args.stage] if args.stage else range(1,6)
    try:
        for stage in stages:
            print('\n=== TASK %d / STAGE %d ==='%(v,stage),flush=True)
            if stage<=2:
                call('assembler.py','--variant',v,ROOT/'examples'/('spec%d.%s'%(v,EXT[v])),out/'spec.bin','--test','--stage',stage)
                continue
            if stage==3:cases=[{'name':'copy%d'%v,'source':'copy%d.%s'%(v,EXT[v]),'memory':'copy-memory.json','result_address':240,'expected':[7,-3,0]}]
            elif stage==4:cases=[{'name':'alu%d'%v,'source':'alu%d.%s'%(v,EXT[v]),'memory':'alu%d-memory.json'%v,'result_address':240,'expected':[{1:17,2:8,3:-1}[v]]}]
            else:cases=[c for c in json.loads((ROOT/'examples/vectors.json').read_text()) if c['variant']==v]
            for case in cases:
                binary=out/(case['name']+'.bin');dump=out/(case['name']+'.'+DUMP[v])
                call('assembler.py','--variant',v,ROOT/'examples'/case['source'],binary)
                start=case['result_address'];end=start+len(case['expected'])-1
                call('interpreter.py','--variant',v,binary,dump,'--start',start,'--end',end,'--memory',ROOT/'examples'/case['memory'])
                actual=read_dump(v,dump)
                print('Result:',[actual[i] for i in range(start,end+1)],flush=True)
                if [actual[i] for i in range(start,end+1)]!=case['expected']:
                    raise ValueError('result differs from expected vector')
                print('CHECK OK:',case['name'],flush=True)
    except (subprocess.CalledProcessError,ValueError) as exc:
        p.exit(1,'Error: %s\n'%exc)
if __name__=='__main__':main()
