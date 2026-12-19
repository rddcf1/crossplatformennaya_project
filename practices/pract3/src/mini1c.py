"""Mini-1C: lecture AST/interpreter model, dependency-free recursive descent.
A teaching subset, not an implementation of the full 1C platform.
"""
import datetime
import operator
import re
import sys
from collections import namedtuple

class MiniError(Exception):
    pass

Token = namedtuple('Token', 'kind value line')
KEYWORDS = set(('процедура конецпроцедуры функция конецфункции возврат '
                'если тогда иначеесли иначе конецесли пока цикл конеццикла '
                'для по каждого из новый массив истина ложь и или не').split())
PATTERN = re.compile(
    r'(?P<space>\s+)|(?P<comment>//[^\n]*)|'
    r'(?P<string>"(?:""|[^"\n])*"|\'(?:\'\'|[^\'\n])*\')|'
    r'(?P<number>\d+(?:\.\d+)?)|(?P<id>[^\W\d]\w*)|'
    r'(?P<symbol><>|<=|>=|[=<>+*/%()\[\],;.\-])', re.UNICODE)


def tokenize(source):
    result = []
    pos, line = 0, 1
    while pos < len(source):
        match = PATTERN.match(source, pos)
        if not match:
            raise MiniError('Unexpected character at line %d: %r' % (line, source[pos]))
        kind, value = match.lastgroup, match.group()
        if kind == 'id':
            # Normalize only names/keywords, NEVER string literal contents.
            value = value.casefold()
            kind = value if value in KEYWORDS else 'id'
        elif kind == 'string':
            quote = value[0]
            value = value[1:-1].replace(quote * 2, quote)
        elif kind == 'number':
            value = float(value) if '.' in value else int(value)
        elif kind == 'symbol':
            kind = value
        if kind not in ('space', 'comment'):
            result.append(Token(kind, value, line))
        line += match.group().count('\n')
        pos = match.end()
    result.append(Token('EOF', '', line))
    return result


class Parser:
    def __init__(self, tokens):
        self.tokens, self.pos = tokens, 0

    @property
    def current(self):
        return self.tokens[self.pos]

    def accept(self, kind):
        if self.current.kind == kind:
            token = self.current
            self.pos += 1
            return token
        return None

    def take(self, kind):
        token = self.accept(kind)
        if token is None:
            raise MiniError('Line %d: expected %s, got %s' %
                            (self.current.line, kind, self.current.kind))
        return token

    def block(self, endings=('EOF',)):
        items = []
        while self.current.kind not in endings:
            if self.current.kind == 'EOF':
                raise MiniError('Unexpected end of program; missing block terminator')
            if self.accept(';'):
                continue
            items.append(self.statement())
        return ('block', items)

    def arguments(self, end=')'):
        args = []
        if self.current.kind != end:
            args.append(self.expr())
            while self.accept(','):
                args.append(self.expr())
        self.take(end)
        return args

    def statement(self):
        kind = self.current.kind
        if kind in ('процедура', 'функция'):
            self.pos += 1
            name = self.take('id').value
            self.take('(')
            params = []
            if self.current.kind != ')':
                params.append(self.take('id').value)
                while self.accept(','):
                    params.append(self.take('id').value)
            self.take(')')
            if len(set(params)) != len(params):
                raise MiniError('Duplicate parameter')
            end = 'конецпроцедуры' if kind == 'процедура' else 'конецфункции'
            body = self.block((end,))
            self.take(end)
            self.accept(';')
            return ('proc' if kind == 'процедура' else 'func', name, params, body)
        if self.accept('возврат'):
            value = ('literal', None) if self.current.kind == ';' else self.expr()
            self.take(';')
            return ('return', value)
        if self.accept('если'):
            branches = []
            condition = self.expr()
            self.take('тогда')
            branches.append((condition, self.block(('иначеесли', 'иначе', 'конецесли'))))
            while self.accept('иначеесли'):
                condition = self.expr()
                self.take('тогда')
                branches.append((condition, self.block(('иначеесли', 'иначе', 'конецесли'))))
            otherwise = self.block(('конецесли',)) if self.accept('иначе') else ('block', [])
            self.take('конецесли')
            self.accept(';')
            return ('if', branches, otherwise)
        if self.accept('пока'):
            condition = self.expr()
            self.take('цикл')
            body = self.block(('конеццикла',))
            self.take('конеццикла')
            self.accept(';')
            return ('while', condition, body)
        if self.accept('для'):
            each = self.accept('каждого')
            name = self.take('id').value
            if each:
                self.take('из')
                values = self.expr()
                prefix = ('foreach', name, values)
            else:
                self.take('=')
                start = self.expr()
                self.take('по')
                stop = self.expr()
                prefix = ('for', name, start, stop)
            self.take('цикл')
            body = self.block(('конеццикла',))
            self.take('конеццикла')
            self.accept(';')
            return prefix + (body,)
        # Assignment is a statement; '=' in an expression is comparison.
        lhs = self.primary()
        if self.accept('='):
            if lhs[0] not in ('var', 'index'):
                raise MiniError('Invalid assignment target')
            rhs = self.expr()
            self.take(';')
            return ('assign', lhs, rhs)
        if lhs[0] not in ('call', 'method'):
            raise MiniError('Expected assignment or function call')
        self.take(';')
        return ('expr', lhs)

    PRECEDENCE = {'или': 1, 'и': 2, '=': 3, '<>': 3, '<': 3, '>': 3,
                  '<=': 3, '>=': 3, '+': 4, '-': 4, '*': 5, '/': 5, '%': 5}

    def expr(self, minimum=1):
        if self.current.kind in ('-', '+', 'не'):
            operation = self.current.kind
            self.pos += 1
            left = ('unary', operation, self.expr(3 if operation == 'не' else 6))
        else:
            left = self.primary()
        while self.PRECEDENCE.get(self.current.kind, 0) >= minimum:
            operation = self.current.kind
            priority = self.PRECEDENCE[operation]
            self.pos += 1
            left = ('binary', operation, left, self.expr(priority + 1))
        return left

    def primary(self):
        token = self.current
        if token.kind in ('number', 'string'):
            self.pos += 1
            node = ('literal', token.value)
        elif token.kind in ('истина', 'ложь'):
            self.pos += 1
            node = ('literal', token.kind == 'истина')
        elif self.accept('id'):
            node = ('var', token.value)
        elif self.accept('('):
            node = self.expr()
            self.take(')')
        elif self.accept('['):
            node = ('array', self.arguments(']'))
        elif self.accept('новый'):
            self.take('массив')
            args = self.arguments() if self.accept('(') else []
            if len(args) > 1:
                raise MiniError('Only one-dimensional arrays are supported')
            node = ('newarray', args)
        else:
            raise MiniError('Line %d: expected expression, got %s' % (token.line, token.kind))
        while True:
            if self.accept('('):
                node = ('call', node, self.arguments())
            elif self.accept('['):
                subscript = self.expr()
                self.take(']')
                node = ('index', node, subscript)
            elif self.accept('.'):
                method = self.take('id').value
                self.take('(')
                node = ('method', node, method, self.arguments())
            else:
                return node


def parse(source):
    parser = Parser(tokenize(source))
    tree = parser.block()
    parser.take('EOF')
    return tree


class Env(dict):
    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
    def get_name(self, name):
        if name in self:
            return self[name]
        if self.parent is not None:
            return self.parent.get_name(name)
        raise MiniError('Unknown name: ' + name)

class ReturnValue(Exception):
    def __init__(self, value):
        self.value = value


def checked_array(value):
    if not isinstance(value, list):
        raise MiniError('Expected array')
    return value


def integer(value):
    if not isinstance(value, int) or isinstance(value, bool):
        raise MiniError('Expected integer')
    return value


def checked_index(values, i):
    checked_array(values)
    if not 0 <= integer(i) < len(values):
        raise MiniError('Array index out of bounds')
    return i


class Interpreter:
    def __init__(self, output=None, now=None, max_steps=1000000):
        self.output = output or sys.stdout
        self.now = now or datetime.datetime.now
        self.max_steps, self.steps = max_steps, 0
        self.globals = Env()
        self.globals.update({'сообщить': lambda *a: print(*a, file=self.output),
                             'текущаядата': self.now,
                             'деньнедели': self.weekday})

    @staticmethod
    def weekday(value):
        if not isinstance(value, (datetime.datetime, datetime.date)):
            raise MiniError('DayOfWeek expects a date')
        return value.isoweekday()  # Monday=1, Sunday=7

    def tick(self):
        self.steps += 1
        if self.steps > self.max_steps:
            raise MiniError('Execution limit exceeded (possible infinite loop)')

    def function(self, env, params, body):
        def invoke(*values):
            if len(values) != len(params):
                raise MiniError('Wrong number of arguments')
            local = Env(env)
            local.update(zip(params, values))
            try:
                self.execute(local, body)
            except ReturnValue as returned:
                return returned.value
            return None
        return invoke

    def execute(self, env, ast):
        self.tick()
        kind, *args = ast
        if kind == 'block':
            # Register functions before executing statements, as in the lecture.
            for item in args[0]:
                if item[0] in ('proc', 'func'):
                    self.execute(env, item)
            for item in args[0]:
                if item[0] not in ('proc', 'func'):
                    self.execute(env, item)
        elif kind in ('proc', 'func'):
            env[args[0]] = self.function(env, args[1], args[2])
        elif kind == 'assign':
            target, expression = args
            value = self.value(env, expression)
            if target[0] == 'var':
                env[target[1]] = value
            else:
                values = self.value(env, target[1])
                i = self.value(env, target[2])
                values[checked_index(values, i)] = value
        elif kind == 'expr':
            self.value(env, args[0])
        elif kind == 'return':
            raise ReturnValue(self.value(env, args[0]))
        elif kind == 'if':
            branches, otherwise = args
            for condition, body in branches:
                if self.value(env, condition):
                    self.execute(env, body)
                    break
            else:
                self.execute(env, otherwise)
        elif kind == 'while':
            condition, body = args
            while self.value(env, condition):
                self.tick()
                self.execute(env, body)
        elif kind == 'for':
            name, start, stop, body = args
            first, last = integer(self.value(env, start)), integer(self.value(env, stop))
            for counter in range(first, last + 1):
                self.tick()
                env[name] = counter
                self.execute(env, body)
        elif kind == 'foreach':
            name, expression, body = args
            for value in list(checked_array(self.value(env, expression))):
                self.tick()
                env[name] = value
                self.execute(env, body)
        else:
            raise MiniError('Unknown statement: ' + kind)

    def value(self, env, ast):
        self.tick()
        kind, *args = ast
        if kind == 'literal':
            return args[0]
        if kind == 'var':
            return env.get_name(args[0])
        if kind == 'array':
            return [self.value(env, x) for x in args[0]]
        if kind == 'newarray':
            size = integer(self.value(env, args[0][0])) if args[0] else 0
            if not 0 <= size <= 1000000:
                raise MiniError('Array size must be in [0, 1000000]')
            return [None] * size
        if kind == 'index':
            values, i = self.value(env, args[0]), self.value(env, args[1])
            return values[checked_index(values, i)]
        if kind == 'call':
            function = self.value(env, args[0])
            if not callable(function):
                raise MiniError('Value is not callable')
            return function(*[self.value(env, x) for x in args[1]])
        if kind == 'method':
            values = checked_array(self.value(env, args[0]))
            method = args[1]
            params = [self.value(env, x) for x in args[2]]
            if method == 'добавить' and len(params) == 1:
                values.append(params[0])
                return None
            if method == 'количество' and not params:
                return len(values)
            if method == 'получить' and len(params) == 1:
                return values[checked_index(values, params[0])]
            if method == 'установить' and len(params) == 2:
                values[checked_index(values, params[0])] = params[1]
                return None
            raise MiniError('Unknown array method or wrong argument count: ' + method)
        if kind == 'unary':
            operation, expression = args
            value = self.value(env, expression)
            return {'-': operator.neg, '+': operator.pos, 'не': operator.not_}[operation](value)
        if kind == 'binary':
            operation, a, b = args
            left = self.value(env, a)
            if operation == 'и':
                return bool(left) and bool(self.value(env, b))
            if operation == 'или':
                return bool(left) or bool(self.value(env, b))
            right = self.value(env, b)
            functions = {'+': operator.add, '-': operator.sub, '*': operator.mul,
                         '/': operator.truediv, '%': operator.mod, '=': operator.eq,
                         '<>': operator.ne, '<': operator.lt, '>': operator.gt,
                         '<=': operator.le, '>=': operator.ge}
            return functions[operation](left, right)
        raise MiniError('Unknown expression: ' + kind)

    def run(self, source):
        self.steps = 0
        try:
            self.execute(self.globals, parse(source))
        except ReturnValue:
            raise MiniError('Return outside a function/procedure')
        return self.globals
