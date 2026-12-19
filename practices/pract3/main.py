#!/usr/bin/env python3
"""Launch each assignment without pip packages or a compiler."""
import argparse
import datetime
import os
from pathlib import Path
import pprint
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'src'))
import lisp
import mini1c
from graphics import Graphics


def main():
    parser = argparse.ArgumentParser(description='Practice 3: Lisp and Mini-1C')
    parser.add_argument('task', type=int, choices=range(1, 15))
    parser.add_argument('--headless', action='store_true', help='task 5: save SVG without opening Tkinter')
    parser.add_argument('--date', help='tasks 9-14: fixed date YYYY-MM-DD for reproducible demonstration')
    parser.add_argument('--file', type=Path, help='run a custom Lisp / Mini-1C source file')
    parser.add_argument('--ast', action='store_true', help='print tokens and syntax tree before running')
    args = parser.parse_args()
    os.chdir(ROOT)
    try:
        if args.task == 1 and args.file is None:
            lisp.repl()
            return 0
        if args.task <= 8:
            path = args.file or ROOT / 'examples/lisp' / ('task%02d.lisp' % args.task)
            source = path.read_text(encoding='utf-8')
            env = lisp.make_env()
            graphics = Graphics()
            if args.task == 5:
                graphics.install(env)
            if args.ast:
                pprint.pprint(lisp.lisp_scan(source))
                pprint.pprint(lisp.lisp_parse(lisp.lisp_scan(source)))
            lisp.run(source, env)
            if args.task == 5:
                image_path = ROOT / 'generated/stars.svg'
                graphics.save_svg(image_path)
                print('Saved:', image_path)
                headless = args.headless or (sys.platform.startswith('linux') and not os.environ.get('DISPLAY'))
                if headless:
                    print('File mode: no Tkinter window was opened. JSLinux: export_file generated/stars.svg')
                else:
                    graphics.show()
        else:
            path = args.file or ROOT / 'examples/mini1c' / ('task%02d.1c' % args.task)
            source = path.read_text(encoding='utf-8')
            now = None
            if args.date:
                fixed = datetime.datetime.strptime(args.date, '%Y-%m-%d')
                now = lambda: fixed
                print('Demo date override:', args.date)
            if args.ast:
                pprint.pprint(mini1c.tokenize(source))
                pprint.pprint(mini1c.parse(source))
            mini1c.Interpreter(now=now).run(source)
        return 0
    except (lisp.LispError, mini1c.MiniError, OSError, ValueError, TypeError, ArithmeticError, RuntimeError) as exc:
        print('Error:', exc, file=sys.stderr)
        return 1

if __name__ == '__main__':
    sys.exit(main())
