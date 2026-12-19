"""Black-box tests: run real C executables, including malformed bytecode."""
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXE = Path(os.environ.get('PRACT4_EXE', str(ROOT / 'build' / ('pract4.exe' if os.name == 'nt' else 'pract4')))).resolve()

class PracticeTests(unittest.TestCase):
    def run_program(self, *args, data='', ok=True):
        result = subprocess.run([str(EXE), *map(str, args)], cwd=ROOT,
                                input=data, text=True, capture_output=True, timeout=5)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn('Error:', result.stderr)
        return result.stdout, result.stderr

    def assembly(self, source, task=4, data='', ok=True):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.asm'
            path.write_text(source)
            return self.run_program(task, path, data=data, ok=ok)

    def binary(self, instructions, data='', ok=True, suffix=b''):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'test.rvm'
            path.write_bytes(b'RVM1' + struct.pack('<I', len(instructions)) +
                             b''.join(struct.pack('<BBBBi', *x) for x in instructions) + suffix)
            return self.run_program(9, '--load', path, data=data, ok=ok)

    def test_pass1(self):
        out, _ = self.run_program(1)
        self.assertEqual(out.splitlines()[0], "{'loop': 2, 'done': 7, 'zero': 10, 'sum': 11}")
        self.assertIn("('ld', 'zero')", out)
        self.assertEqual(len(out.splitlines()), 13)
        self.assertEqual(out.splitlines()[-1], "('const', 0)")

    def test_pass2(self):
        out, _ = self.run_program(2)
        self.assertIn("0: ('ld', 10)", out)
        self.assertIn("3: ('jz', 7)", out)
        self.assertIn("6: ('j', 2)", out)
        self.assertNotIn("'zero'", out)

    def test_exact_decimal_encoding(self):
        out, _ = self.run_program(3)
        self.assertEqual(out.strip(), '[3010, 4011, 1000, 8007, 5011, 4011, 9002, 3011, 2000, 10000, 0, 0]')

    def test_all_sum_machines(self):
        for task in (4, 6, 8):
            for data, expected in [('1\n2\n3\n4\n5\n6\n7\n8\n9\n0\n', 45), ('0\n', 0), ('-7\n2\n0\n', -5)]:
                with self.subTest(task=task, data=data):
                    out, _ = self.run_program(task, data=data)
                    self.assertIn('-> '+str(expected)+'\n', out)

    def test_discriminant_machines(self):
        for task in (5, 7):
            for args, result in [([], 1), ([1, 2, 1], 0), ([1, 0, 1], -4), ([2, -7, 3], 25)]:
                with self.subTest(task=task, args=args):
                    out, _ = self.run_program(task, *args)
                    self.assertEqual(out.strip(), '-> '+str(result))

    def test_accumulator_sub_and_jpos(self):
        out, _ = self.assembly('ld a\nsub b\njpos yes\nhalt\nyes put\nhalt\na const 10\nb const 3\n')
        self.assertEqual(out.strip(), '-> 7')
        out, _ = self.assembly('ld a\njpos no\nput\nhalt\nno halt\na const -4\n')
        self.assertEqual(out.strip(), '-> -4')

    def test_forward_label_comments_and_default_const(self):
        out, _ = self.assembly('# comment\nld after # reference\nput\nhalt\nafter const\n')
        self.assertEqual(out.strip(), '-> 0')

    def test_bad_assembly(self):
        for source in ['x const 0\nx halt\n', 'ld absent\nhalt\n', 'ld\n', 'halt 5\n',
                       'ld 1000\n', 'weird command\n', 'const x\n', '', 'x\n', 'ld a b\n']:
            with self.subTest(source=source):
                self.assembly(source, task=3, ok=False)

    def test_execution_errors(self):
        self.assembly('const 0\n', ok=False)
        self.assembly('loop j loop\n', ok=False)
        self.assembly('ld a\nadd b\nput\nhalt\na const 2147483647\nb const 1\n', ok=False)

    def test_bad_input_and_eof(self):
        for task in (4, 6, 8):
            self.run_program(task, data='abc\n', ok=False)
            self.run_program(task, data='1\n', ok=False)
            self.run_program(task, data='2147483647\n1\n0\n', ok=False)

    def test_discriminant_overflow(self):
        for task in (5, 7):
            self.run_program(task, 1, 50000, 0, ok=False)

    def test_binary_roundtrip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / 'sum.rvm'
            out, _ = self.run_program(9, path, data='1\n2\n3\n0\n')
            self.assertIn('-> 6', out)
            data = path.read_bytes()
            self.assertEqual(data[:8], b'RVM1\x07\x00\x00\x00')
            self.assertEqual(len(data), 8+7*8)
            out, _ = self.run_program(9, '--load', path, data='10\n-3\n0\n')
            self.assertIn('-> 7', out)

    def test_binary_signed_and_division(self):
        out, _ = self.binary([(1,0,0,0,-7),(1,1,0,0,2),(5,2,0,1,0),(6,2,0,0,0),(10,0,0,0,0)])
        self.assertIn('-> -3', out)
        self.binary([(1,0,0,0,1),(5,2,0,1,0),(10,0,0,0,0)], ok=False)

    def test_binary_validation(self):
        for instructions in [[(99,0,0,0,0)], [(1,16,0,0,0)], [(9,0,0,0,100)], [(9,0,0,0,-1)], []]:
            self.binary(instructions, ok=False)
        self.binary([(10,0,0,0,0)], suffix=b'x', ok=False)
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'bad.rvm'
            for data in [b'', b'BAD!'+bytes(4), b'RVM1'+struct.pack('<I',1)+b'\x01', b'RVM1'+struct.pack('<I',0xffffffff)]:
                path.write_bytes(data)
                self.run_program(9,'--load',path,ok=False)

if __name__ == '__main__':
    unittest.main(verbosity=2)
