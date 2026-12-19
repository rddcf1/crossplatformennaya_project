import unittest
from pathlib import Path
from uvm.parser import parse
from uvm.codec import encode
from uvm.machine import Machine, initial_memory
ROOT=Path(__file__).resolve().parents[1]
class AluTests(unittest.TestCase):
    def test_alu_examples(self):
        for v,ext,want in [(1,'asm',17),(2,'json',8),(3,'csv',-1)]:
            code=encode(v,parse(v,(ROOT/'examples'/('alu%d.%s'%(v,ext))).read_text()))
            m=Machine(v,code,initial_memory(ROOT/'examples'/('alu%d-memory.json'%v)));m.run()
            self.assertEqual(m.memory.read(240),want)
    def test_abs_register_operand_and_memory_destination(self):
        m=Machine(1,b'\x00');m.regs[3]=250;m.regs[4]=-23
        from uvm.spec import instruction
        m.execute(instruction(1,'abs',[3,4]));self.assertEqual(m.memory.read(250),23)
        self.assertEqual(m.regs[4],-23)
    def test_pow_operand_order_and_both_offsets(self):
        from uvm.spec import instruction
        m=Machine(2,b'\x00',{205:3});m.stack=[240,200,2]
        m.execute(instruction(2,'pow',[7,5]))
        self.assertEqual(m.memory.read(247),8);self.assertEqual(m.stack,[])
    def test_sgn_all_cases(self):
        from uvm.spec import instruction
        for value,want in [(-100,-1),(0,0),(100,1)]:
            m=Machine(3,b'\x00',{200:value});m.execute(instruction(3,'sgn',[200]))
            self.assertEqual(m.acc,want);self.assertEqual(m.memory.read(200),value)
    def test_pow_large_integer_exact(self):
        from uvm.spec import instruction
        m=Machine(2,b'\x00',{220:153});m.stack=[200,220,10]
        m.execute(instruction(2,'pow',[0,0]));self.assertEqual(m.memory.read(200),10**153)
    def test_pow_errors_and_special_cases(self):
        from uvm.spec import instruction
        for base,exponent,want in [(0,0,1),(0,153,0),(-1,153,-1),(-2,3,-8)]:
            m=Machine(2,b'\x00',{220:exponent});m.stack=[200,220,base]
            m.execute(instruction(2,'pow',[0,0]));self.assertEqual(m.memory.read(200),want)
        for exponent in (-1,1000000000):
            m=Machine(2,b'\x00',{220:exponent});m.stack=[200,220,2]
            with self.assertRaises(ValueError):m.execute(instruction(2,'pow',[0,0]))
