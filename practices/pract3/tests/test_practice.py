import ast
import datetime
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'src'))
import lisp
import mini1c
from graphics import Graphics

def run_lisp(source):
    out = io.StringIO()
    env = lisp.make_env(out)
    return lisp.run(source, env), env, out.getvalue()

def run_mini(source, date=None, limit=1000000):
    out = io.StringIO()
    runner = mini1c.Interpreter(out, now=(lambda: date) if date else None, max_steps=limit)
    return runner.run(source), out.getvalue()

def example(language, task):
    ext = 'lisp' if language == 'lisp' else '1c'
    return (ROOT/'examples'/language/('task%02d.%s' % (task,ext))).read_text(encoding='utf-8')

class LispTests(unittest.TestCase):
    def test_original_lecture(self):
        tree = ast.parse((ROOT/'reference/lisp_original.py').read_text())
        call = next(n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id=='lisp_scan')
        self.assertEqual(run_lisp(ast.literal_eval(call.args[0]))[0],9)

    def test_arithmetic(self):
        self.assertEqual(run_lisp('(+ -2 (* 3 4))')[0],10)
        self.assertEqual(run_lisp('(/ 3 2)')[0],1.5)
        self.assertEqual(run_lisp('(quotient 3 2)')[0],1)

    def test_lazy_if(self):
        for code, result in [('(if #t 42 (/ 1 0))',42),('(if #f (/ 1 0) 7)',7),('(if 0 1 2)',1),('(and #f (/ 1 0))',False)]:
            self.assertEqual(run_lisp(code)[0],result)

    def test_factorials(self):
        for task, name in [(3,'factorial'),(4,'factorial-loop')]:
            _, env, _ = run_lisp(example('lisp',task))
            self.assertEqual([env[name](n) for n in range(7)],[1,1,2,6,24,120,720])

    def test_lexical_closure(self):
        result, env, _ = run_lisp('(define x 100)(define maker (lambda (x) (lambda (y) (+ x y))))(define add5 (maker 5))(add5 8)')
        self.assertEqual(result,13)
        self.assertEqual(env['x'],100)
        with self.assertRaises(lisp.LispError): env['add5']()

    def test_strings_comments_config(self):
        self.assertEqual(run_lisp('(display "a;b (c)"); ignored\n')[2],'a;b (c)')
        _,env,_ = run_lisp(example('lisp',6))
        self.assertEqual(env['settings']['server']['port'],8080)
        self.assertIn('"student"',env['settings']['application']['greeting'])

    def test_ascii(self):
        self.assertEqual(run_lisp('(print-number 42)(print-char 65)(newline)')[2],'42A\n')
        with self.assertRaises(lisp.LispError): run_lisp('(print-char 128)')

    def test_arrays(self):
        _, env, _ = run_lisp(example('lisp',7))
        self.assertEqual(env['squares'],[1,4,9,16,25,36])
        self.assertEqual(env['even'],[2,4,6])
        self.assertEqual(env['numbers'],[99,2,3,4,5,6,7])
        self.assertEqual(run_lisp('(map (lambda (x) x) (array))')[0],[])
        with self.assertRaises(lisp.LispError): run_lisp('(aref (array 1) -1)')

    def test_errors(self):
        for code in ['(', '(+ 1', '"unfinished']:
            with self.assertRaises(lisp.Incomplete): run_lisp(code)
        for code in [')','unknown-name']:
            with self.assertRaises(lisp.LispError): run_lisp(code)

    def test_repl(self):
        out = io.StringIO()
        lisp.repl(input_stream=io.StringIO('(define x 7)\n(+ x\n 5)\n(/ 1 0)\n(+ x 1)\n:quit\n'),output=out)
        for text in ['12','8','Error:', '... ']: self.assertIn(text,out.getvalue())

    def test_rng_and_svg(self):
        env = lisp.make_env()
        graphics = Graphics()
        graphics.install(env)
        lisp.run(example('lisp',5),env)
        env['state']=1
        self.assertEqual([env['rnd']() for _ in range(3)],[270369,67634689,2647435461])
        self.assertEqual(len(graphics.stars),220)
        self.assertTrue(all(0<=x<640 and 0<=y<400 for x,y,r,c in graphics.stars))
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'stars.svg'
            graphics.save_svg(path)
            self.assertEqual(len(ET.parse(path).findall('{http://www.w3.org/2000/svg}circle')),220)

    def test_mandelbrot(self):
        _,env,out=run_lisp(example('lisp',8))
        rows=out.splitlines()
        self.assertEqual(len(rows),24)
        self.assertTrue(all(len(row)==72 for row in rows))
        self.assertEqual(rows,rows[::-1])
        self.assertEqual(env['escape'](0,0),64)
        self.assertNotEqual(env['escape'](3,0),64)

class MiniTests(unittest.TestCase):
    def test_original_lecture(self):
        tree=ast.parse((ROOT/'reference/mini1c_original.py').read_text())
        assignment=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='code' for t in n.targets))
        _,out=run_mini(ast.literal_eval(assignment.value))
        self.assertIn('Привет, 1С!',out)
        self.assertIn('Данные удалены.',out)

    def test_case(self):
        _,out=run_mini('Ёж=42; сООБЩИТЬ(ёЖ,"Не ИзМенЯтЬ");')
        self.assertEqual(out,'42 Не ИзМенЯтЬ\n')
        self.assertIn('42',run_mini(example('mini1c',9))[1])

    def test_date(self):
        date=datetime.datetime(2026,11,6,12,30)
        env,_=run_mini('А=ТекущаяДата(); Б=ДеньНедели(А);',date)
        self.assertEqual(env['а'],date)
        self.assertEqual(env['б'],5)
        with self.assertRaises(mini1c.MiniError): run_mini('А=ДеньНедели(42);')

    def test_branches(self):
        for day,text in [(6,'рабочий'),(7,'суббота'),(8,'воскресенье')]:
            self.assertIn(text,run_mini(example('mini1c',11),datetime.datetime(2026,11,day))[1])
        _,out=run_mini('Если 1=1 Тогда Если Ложь Тогда Сообщить(1/0); Иначе Сообщить(42); КонецЕсли; Иначе Сообщить(1/0); КонецЕсли;')
        self.assertEqual(out,'42\n')

    def test_functions(self):
        env,_=run_mini(example('mini1c',12))
        self.assertEqual([env['факториал'](n) for n in range(7)],[1,1,2,6,24,120,720])
        env,out=run_mini('Н=99; Функция Ф(Н) Возврат Н+1; Сообщить(999); КонецФункции Сообщить(Ф(4)); Сообщить(Н);')
        self.assertEqual(out,'5\n99\n')
        with self.assertRaises(mini1c.MiniError): env['ф']()
        with self.assertRaises(mini1c.MiniError): run_mini('Возврат 1;')

    def test_loops(self):
        env,_=run_mini(example('mini1c',13))
        self.assertEqual((env['результат'],env['сумма']),(120,55))
        self.assertEqual(run_mini('С=0; Для Индекс=3 По 1 Цикл С=99; КонецЦикла;')[0]['с'],0)
        with self.assertRaises(mini1c.MiniError): run_mini('Пока Истина Цикл КонецЦикла;',limit=100)

    def test_arrays(self):
        env,_=run_mini(example('mini1c',14))
        self.assertEqual(env['числа'],[10,25,30])
        self.assertEqual(env['сумма'],65)
        env,_=run_mini('А=[1,2]; А[0]=5; А.Установить(1,7);')
        self.assertEqual(env['а'],[5,7])
        for code in ['А=[1]; Сообщить(А[-1]);','А=Новый Массив(-1);']:
            with self.assertRaises(mini1c.MiniError): run_mini(code)

    def test_precedence(self):
        env,_=run_mini('А=2+3*4; Б=(2+3)*4; В=Ложь И 1/0; Г=Истина Или 1/0; Д=Не 1=2;')
        self.assertEqual((env['а'],env['б'],env['в'],env['г']),(14,20,False,True))
        self.assertTrue(env['д'])

    def test_syntax_errors(self):
        for code in ['Если Истина Тогда А=1;', 'А=1', 'А=@;', 'А=Новый Массив(1,2);']:
            with self.assertRaises(mini1c.MiniError): run_mini(code)

class CliTests(unittest.TestCase):
    def test_all_examples(self):
        for task in range(2,15):
            command=[sys.executable,str(ROOT/'main.py'),str(task),'--headless']
            if task==11: command+=['--date','2026-11-07']
            result=subprocess.run(command,capture_output=True,text=True,timeout=40)
            self.assertEqual(result.returncode,0,'Task %d: %s' % (task,result.stderr))

    def test_missing_file(self):
        result=subprocess.run([sys.executable,str(ROOT/'main.py'),'2','--file','missing.lisp'],capture_output=True,text=True)
        self.assertNotEqual(result.returncode,0)
        self.assertIn('Error:',result.stderr)

if __name__=='__main__': unittest.main()
