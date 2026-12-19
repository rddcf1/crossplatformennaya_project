import csv
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from uvm.parser import parse
from uvm.codec import encode
from uvm.machine import Machine, initial_memory, dump_memory
from demo import read_dump
ROOT=Path(__file__).resolve().parents[1]
class VectorTests(unittest.TestCase):
    def test_all_nine_vectors_and_dump_formats(self):
        for case in json.loads((ROOT/'examples/vectors.json').read_text()):
            v=case['variant'];data=initial_memory(ROOT/'examples'/case['memory'])
            binary=encode(v,parse(v,(ROOT/'examples'/case['source']).read_text()))
            m=Machine(v,binary,data);m.run()
            start=case['result_address'];count=len(case['expected'])
            self.assertEqual(count,5 if v==3 else 8)
            actual=[m.memory.read(i) for i in range(start,start+count)]
            self.assertEqual(actual,case['expected'])
            # Independent mathematical properties, beyond saved expected values.
            for x,y in zip(case['input'],actual):
                if v==1:self.assertGreaterEqual(y,0);self.assertEqual(y*y,x*x)
                elif v==2:
                    product=1
                    for _ in range(153):product*=x
                    self.assertEqual(y,product)
                else:self.assertEqual(y,0 if x==0 else 1 if x>0 else -1)
            if v==1:self.assertEqual([m.memory.read(i) for i in range(200,208)],case['input'])
            with tempfile.TemporaryDirectory() as d:
                path=Path(d)/'dump';dump_memory(m.memory,v,path,start,start+count-1)
                self.assertEqual(list(read_dump(v,path).values()),actual)
    def test_cli_all_variants(self):
        with tempfile.TemporaryDirectory() as d:
            for v,ext in [(1,'asm'),(2,'json'),(3,'csv')]:
                binary=Path(d)/('program%d.bin'%v);dump=Path(d)/('dump%d'%v)
                def run(script,*args,ok=True):
                    result=subprocess.run([sys.executable,str(ROOT/script),*map(str,args)],capture_output=True,text=True,timeout=10)
                    self.assertEqual(result.returncode==0,ok,result.stderr)
                    return result
                source=ROOT/'examples'/('spec%d.%s'%(v,ext))
                result=run('assembler.py','--variant',v,source,binary,'--stage',1,'--test')
                self.assertIn('A=',result.stdout);self.assertFalse(binary.exists())
                result=run('assembler.py','--variant',v,source,binary,'--test')
                self.assertIn('0x',result.stdout);self.assertEqual(binary.stat().st_size,{1:24,2:12,3:18}[v])
                run('assembler.py','--variant',v,ROOT/'examples'/('copy%d.%s'%(v,ext)),binary)
                run('interpreter.py','--variant',v,binary,dump,'--start',240,'--end',242,'--memory',ROOT/'examples/copy-memory.json')
                self.assertEqual(list(read_dump(v,dump).values()),[7,-3,0])
                run('interpreter.py','--variant',v,binary,dump,'--start',4,'--end',2,ok=False)
