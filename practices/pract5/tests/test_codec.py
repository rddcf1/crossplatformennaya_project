import unittest
from pathlib import Path
from uvm.parser import parse
from uvm.codec import encode, decode_one
from uvm.spec import SPECS, instruction
ROOT=Path(__file__).resolve().parents[1]
EXPECTED={
 1:['1A 67 05 00 00 00','6E E2 06 00 00 00','B1 3B 80 47 01 00','FB 25 08 00 00 00'],
 2:['98 09','6E 4D 00 00 00','26','3D 2D 02 00'],
 3:['8F 7B 02 00 00','E3 05 02','FB 20 00 00 00','30 E3 02 00 00']}
class CodecTests(unittest.TestCase):
    def test_all_twelve_specification_sequences(self):
        for variant,ext in [(1,'asm'),(2,'json'),(3,'csv')]:
            program=parse(variant,(ROOT/'examples'/('spec%d.%s'%(variant,ext))).read_text())
            for ins,expected in zip(program,EXPECTED[variant]):
                with self.subTest(variant=variant,op=ins.op):
                    data=encode(variant,[ins]);self.assertEqual(data,bytes.fromhex(expected))
                    self.assertEqual(decode_one(variant,data.__getitem__,0,len(data)),(ins,len(data)))
    def test_boundary_fields(self):
        for variant,specs in SPECS.items():
            for name,spec in specs.items():
                for high in (False,True):
                    args=[(1<<width)-1 if high else 0 for _,_,width in spec.fields]
                    ins=instruction(variant,name,args);data=encode(variant,[ins])
                    self.assertEqual(decode_one(variant,data.__getitem__,0,len(data))[0],ins)
                for i,(_,_,width) in enumerate(spec.fields):
                    for bad in (-1,1<<width,True,1.5):
                        args=[0]*len(spec.fields);args[i]=bad
                        with self.assertRaises(ValueError):instruction(variant,name,args)
    def test_invalid_source(self):
        for variant,text in [(1,'const 1'),(1,'const 1,,2'),(1,'halt'),(2,'{}'),(2,'[{"op":"write","args":[],"extra":0}]'),(2,'[{"op":"write","op":"write","args":[]}]'),(2,'[{"op":"const","args":[true]}]'),(3,'const,no'),(3,'read,1,2'),(1,'')]:
            with self.subTest(text=text),self.assertRaises(ValueError):parse(variant,text)
    def test_invalid_binary(self):
        for variant,data in [(1,b'\x00'),(1,b'\x1a'),(2,b'\xe6'),(3,bytes.fromhex('8f 00 00 00 80'))]:
            with self.assertRaises(ValueError):decode_one(variant,data.__getitem__,0,len(data))
