import unittest
import tempfile
from pathlib import Path
from uvm.parser import parse
from uvm.codec import encode
from uvm.machine import Machine, Memory, initial_memory, dump_memory
ROOT=Path(__file__).resolve().parents[1]
class MemoryTests(unittest.TestCase):
    def test_copy_all_three_models(self):
        for v,ext in [(1,'asm'),(2,'json'),(3,'csv')]:
            code=encode(v,parse(v,(ROOT/'examples'/('copy%d.%s'%(v,ext))).read_text()))
            machine=Machine(v,code,initial_memory(ROOT/'examples/copy-memory.json'));machine.run()
            self.assertEqual([machine.memory.read(i) for i in range(240,243)],[7,-3,0])
            self.assertEqual([machine.memory.read(i) for i in range(200,203)],[7,-3,0])
    def test_unified_memory_read_code(self):
        # Read the very first instruction byte as data: opcode 46.
        code=encode(2,parse(2,'[{"op":"read","args":[0]}]'))
        m=Machine(2,code);m.run();self.assertEqual(m.stack,[46])
    def test_unified_memory_self_modification(self):
        # Overwrite future const opcode with write. Fetch MUST observe the change.
        code=encode(2,parse(2,'[{"op":"const","args":[5]},{"op":"const","args":[38]},{"op":"write","args":[]},{"op":"const","args":[0]}]'))
        m=Machine(2,code)
        with self.assertRaisesRegex(ValueError,'underflow'):m.run()
        self.assertEqual(m.memory.read(5),38)
    def test_memory_validation(self):
        with self.assertRaises(ValueError):Memory(b'x',{0:1})
        m=Memory(b'x')
        for address in [-1,2**31,True]:
            with self.assertRaises(ValueError):m.read(address)
        with self.assertRaises(ValueError):Machine(2,bytes([38])).run()
        m.write(0,999)
        with self.assertRaises(ValueError):m.byte(0)
    def test_initial_memory_errors(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'m.json'
            for text in ['[]','{"1":true}','{"-1":5}','{"1":2,"01":3}','{"1":2,"1":3}']:
                p.write_text(text)
                with self.assertRaises(ValueError):initial_memory(p)
