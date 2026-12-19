"""Explicit bit packing, always little-endian, no host-native structures."""
from .spec import SPECS, instruction

def encode_one(variant, ins):
    ins = instruction(variant, ins.op, ins.args)
    spec = SPECS[variant][ins.op]
    word = spec.opcode
    for value, (_, start, width) in zip(ins.args, spec.fields):
        word |= value << start
    return word.to_bytes(spec.size, 'little')

def encode(variant, program):
    return b''.join(encode_one(variant, ins) for ins in program)

def decode_one(variant, read_byte, pc, end):
    bits = 8 if variant == 3 else 6
    opcode = read_byte(pc) & ((1 << bits)-1)
    found = [(name, spec) for name, spec in SPECS[variant].items() if spec.opcode == opcode]
    if not found:
        raise ValueError('unknown opcode %d at byte %d' % (opcode, pc))
    name, spec = found[0]
    if pc + spec.size > end:
        raise ValueError('truncated instruction at byte %d' % pc)
    word = int.from_bytes(bytes(read_byte(i) for i in range(pc, pc+spec.size)), 'little')
    mask = (1 << bits)-1
    args = []
    for _, start, width in spec.fields:
        mask |= ((1 << width)-1) << start
        args.append((word >> start) & ((1 << width)-1))
    if word & ~mask:
        raise ValueError('nonzero reserved bits at byte %d' % pc)
    return instruction(variant, name, args), pc+spec.size
