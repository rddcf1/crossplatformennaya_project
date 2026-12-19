"""Bit layouts. Every field is unsigned; unused high bits are zero."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Operation:
    opcode: int
    size: int
    fields: tuple  # (name, least significant bit, width)

SPECS = {
    1: {
        'const': Operation(26, 6, (('B', 6, 7), ('C', 13, 27))),
        'read': Operation(46, 6, (('B', 6, 7), ('C', 13, 7))),
        'write': Operation(49, 6, (('B', 6, 15), ('C', 21, 7), ('D', 28, 7))),
        'abs': Operation(59, 6, (('B', 6, 7), ('C', 13, 7))),
    },
    2: {
        'const': Operation(24, 2, (('B', 6, 8),)),
        'read': Operation(46, 5, (('B', 6, 31),)),
        'write': Operation(38, 1, ()),
        'pow': Operation(61, 4, (('B', 6, 11), ('C', 17, 11))),
    },
    3: {
        'const': Operation(143, 5, (('B', 8, 31),)),
        'read': Operation(227, 3, (('B', 8, 11),)),
        'write': Operation(251, 5, (('B', 8, 31),)),
        'sgn': Operation(48, 5, (('B', 8, 31),)),
    },
}

@dataclass(frozen=True)
class Instruction:
    op: str
    args: tuple

    def fields(self, variant):
        spec = SPECS[variant][self.op]
        return dict([('A', spec.opcode)] + [(field[0], value) for field, value in zip(spec.fields, self.args)])


def instruction(variant, op, args):
    if op not in SPECS[variant]:
        raise ValueError('unknown operation: ' + str(op))
    spec = SPECS[variant][op]
    if len(args) != len(spec.fields):
        raise ValueError('%s requires %d operands' % (op, len(spec.fields)))
    for value, (name, start, width) in zip(args, spec.fields):
        if type(value) is not int or not 0 <= value < (1 << width):
            raise ValueError('%s.%s must be an integer in 0..%d' % (op, name, (1 << width)-1))
    return Instruction(op, tuple(args))
