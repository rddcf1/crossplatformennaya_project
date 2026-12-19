"""Extension of slides/lisp.py: scan -> parse -> eval, Python 3.8+.
Special forms receive UNEVALUATED expressions; ordinary functions receive values.
"""
import json
import operator as op
import re
import sys

class LispError(Exception):
    pass

class Incomplete(LispError):
    pass

class Symbol(str):
    """Keep variable names distinct from string literals."""

class Env(dict):
    def __init__(self, values=None, parent=None):
        super().__init__(values or {})
        self.parent = parent

    def owner(self, name):
        if name in self:
            return self
        if self.parent is not None:
            return self.parent.owner(name)
        raise LispError('Unknown name: ' + str(name))

    def lookup(self, name):
        return self.owner(name)[name]


def lisp_scan(source):
    tokens = []
    i = 0
    while i < len(source):
        c = source[i]
        if c.isspace():
            i += 1
        elif c == ';':
            end = source.find('\n', i)
            i = len(source) if end < 0 else end + 1
        elif c in "()'":
            tokens.append(c)
            i += 1
        elif c == '"':
            start = i
            i += 1
            while i < len(source):
                if source[i] == '\\':
                    i += 2
                elif source[i] == '"':
                    i += 1
                    tokens.append(source[start:i])
                    break
                else:
                    i += 1
            else:
                raise Incomplete('Unclosed string literal')
        else:
            start = i
            while i < len(source) and not source[i].isspace() and source[i] not in "();'\"":
                i += 1
            tokens.append(source[start:i])
    return tokens


def lisp_parse(tokens):
    """Return all top-level expressions, rather than only the first one."""
    pos = 0
    def read():
        nonlocal pos
        if pos == len(tokens):
            raise Incomplete('Expression is incomplete')
        token = tokens[pos]
        pos += 1
        if token == '(':
            result = []
            while True:
                if pos == len(tokens):
                    raise Incomplete('Missing closing parenthesis')
                if tokens[pos] == ')':
                    pos += 1
                    return result
                result.append(read())
        if token == ')':
            raise LispError('Unexpected closing parenthesis')
        if token == "'":
            return [Symbol('quote'), read()]
        if token.startswith('"'):
            try:
                return json.loads(token)
            except ValueError as exc:
                raise LispError('Invalid string: ' + str(exc))
        if token in ('#t', '#f'):
            return token == '#t'
        if re.fullmatch(r'[+-]?\d+', token):
            return int(token)
        if re.fullmatch(r'[+-]?(?:\d+\.\d*|\d*\.\d+)(?:[eE][+-]?\d+)?', token):
            return float(token)
        return Symbol(token)
    expressions = []
    while pos < len(tokens):
        expressions.append(read())
    return expressions


def truth(value):
    # Scheme convention: only #f is false; zero and an empty array are true.
    return value is not False


def sequence(env, expressions):
    result = None
    for expression in expressions:
        result = lisp_eval(env, expression)
    return result


def expect(form, minimum, maximum=None):
    count = len(form) - 1
    if count < minimum or (maximum is not None and count > maximum):
        raise LispError('Wrong number of arguments for ' + str(form[0]))


def name(value):
    if not isinstance(value, Symbol):
        raise LispError('Expected a variable name')
    return value


def lisp_lambda(env, params, body):
    if not isinstance(params, list) or any(not isinstance(p, Symbol) for p in params):
        raise LispError('lambda requires a list of parameter names')
    if len(set(params)) != len(params):
        raise LispError('Duplicate parameter')
    def function(*args):
        if len(args) != len(params):
            raise LispError('Wrong number of lambda arguments')
        return sequence(Env(dict(zip(params, args)), env), body)
    return function


def lisp_eval(env, expr):
    if isinstance(expr, Symbol):
        return env.lookup(expr)
    if not isinstance(expr, list):
        return expr
    if not expr:
        raise LispError('Empty function call')
    head = str(expr[0]) if isinstance(expr[0], Symbol) else None
    if head == 'quote':
        expect(expr, 1, 1)
        return expr[1]
    if head == 'begin':
        return sequence(env, expr[1:])
    if head == 'define':
        expect(expr, 2, 2)
        key = name(expr[1])
        env[key] = lisp_eval(env, expr[2])
        return None
    if head == 'set!':
        expect(expr, 2, 2)
        key = name(expr[1])
        env.owner(key)[key] = lisp_eval(env, expr[2])
        return None
    if head == 'lambda':
        expect(expr, 2)
        return lisp_lambda(env, expr[1], expr[2:])
    if head == 'if':
        expect(expr, 3, 3)
        # Crucially, evaluate ONLY the selected branch.
        return lisp_eval(env, expr[2] if truth(lisp_eval(env, expr[1])) else expr[3])
    if head == 'for':
        expect(expr, 4)
        key = name(expr[1])
        start, stop = integer(lisp_eval(env, expr[2])), integer(lisp_eval(env, expr[3]))
        local = Env(parent=env)
        result = None
        for counter in range(start, stop + 1):
            local[key] = counter
            result = sequence(local, expr[4:])
        return result
    if head in ('and', 'or'):
        result = head == 'and'
        for arg in expr[1:]:
            result = lisp_eval(env, arg)
            if (head == 'and' and not truth(result)) or (head == 'or' and truth(result)):
                break
        return result
    function = lisp_eval(env, expr[0])
    if not callable(function):
        raise LispError('First element is not a function')
    return function(*[lisp_eval(env, arg) for arg in expr[1:]])


def integer(value):
    if not isinstance(value, int) or isinstance(value, bool):
        raise LispError('Expected an integer')
    return value


def array(value):
    if not isinstance(value, list):
        raise LispError('Expected an array')
    return value


def index(values, i):
    array(values)
    integer(i)
    if not 0 <= i < len(values):
        raise LispError('Array index out of bounds')
    return i


def aset(values, i, value):
    values[index(values, i)] = value
    return value


def format_value(value):
    if value is True:
        return '#t'
    if value is False:
        return '#f'
    if isinstance(value, list):
        return '(' + ' '.join(format_value(v) for v in value) + ')'
    return str(value)


def make_env(output=None):
    output = output or sys.stdout
    def emit(value):
        print(format_value(value), end='', file=output)
    def emit_number(value):
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            raise LispError('print-number requires a number')
        emit(value)
    def emit_char(code):
        if not 0 <= integer(code) <= 127:
            raise LispError('ASCII code must be in [0, 127]')
        print(chr(code), end='', file=output)
    def pair(key, value):
        if not isinstance(key, str) or isinstance(key, Symbol):
            raise LispError('Configuration key must be a string')
        return (key, value)
    def section(key, *options):
        return pair(key, dict(options))
    env = Env({
        '+': op.add, '-': op.sub, '*': op.mul, '/': op.truediv,
        'quotient': op.floordiv, 'mod': op.mod,
        '=': op.eq, '<': op.lt, '>': op.gt, '<=': op.le, '>=': op.ge,
        'not': lambda x: not truth(x),
        'bit-xor': op.xor, 'bit-and': op.and_, 'shl': op.lshift, 'shr': op.rshift,
        'print-number': emit_number, 'print-char': emit_char,
        'display': emit, 'newline': lambda: print(file=output),
        'array': lambda *args: list(args),
        'length': lambda xs: len(array(xs)),
        'aref': lambda xs, i: xs[index(xs, i)], 'aset!': aset,
        'append!': lambda xs, x: array(xs).append(x),
        'map': lambda fn, xs: [fn(x) for x in array(xs)],
        'filter': lambda fn, xs: [x for x in array(xs) if truth(fn(x))],
        'option': pair, 'section': section, 'config': lambda *sections: dict(sections),
        'to-json': lambda obj: json.dumps(obj, ensure_ascii=False, indent=2),
    })
    return env


def run(source, env=None):
    if env is None:
        env = make_env()
    return sequence(env, lisp_parse(lisp_scan(source)))


def repl(env=None, input_stream=None, output=None):
    output = output or sys.stdout
    input_stream = input_stream or sys.stdin
    if env is None:
        env = make_env(output)
    print('Lisp REPL. :quit to exit. Multiline expressions are supported.', file=output)
    pending = ''
    while True:
        print('... ' if pending else 'lisp> ', end='', file=output, flush=True)
        line = input_stream.readline()
        if not line:
            if pending.strip():
                print('\nError: incomplete expression at end of input', file=output)
            else:
                print(file=output)
            return
        if not pending and line.strip() in (':quit', ':q'):
            return
        pending += line
        try:
            forms = lisp_parse(lisp_scan(pending))
        except Incomplete:
            continue
        except LispError as exc:
            print('Error:', exc, file=output)
            pending = ''
            continue
        try:
            for form in forms:
                result = lisp_eval(env, form)
                if result is not None:
                    print(format_value(result), file=output)
        except (LispError, ArithmeticError, TypeError, ValueError, RecursionError) as exc:
            print('Error:', exc, file=output)
        pending = ''
