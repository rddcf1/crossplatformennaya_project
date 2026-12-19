#!/usr/bin/env python3
"""Execute binary code and save XML (1), CSV (2) or JSON (3) memory dump."""
import argparse
from pathlib import Path
from uvm.machine import Machine, initial_memory, dump_memory, Memory

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--variant',type=int,choices=(1,2,3),required=True)
    p.add_argument('binary',type=Path)
    p.add_argument('dump',type=Path)
    p.add_argument('--start',type=int,required=True)
    p.add_argument('--end',type=int,required=True,help='inclusive last address')
    p.add_argument('--memory',type=Path,help='optional initial data, JSON address:value map')
    p.add_argument('--trace',action='store_true')
    args=p.parse_args()
    try:
        if args.dump.resolve()==args.binary.resolve() or (args.memory and args.dump.resolve()==args.memory.resolve()):
            raise ValueError('dump must not overwrite binary or initial memory')
        Memory.check_address(args.start);Memory.check_address(args.end)
        if args.end<args.start or args.end-args.start>=10000:raise ValueError('dump must contain 1..10000 cells')
        code=args.binary.read_bytes()
        initial=initial_memory(args.memory) if args.memory else None
        machine=Machine(args.variant,code,initial)
        trace=(lambda pc,ins:print('%04d: %s %s'%(pc,ins.op,ins.args))) if args.trace else None
        count=machine.run(trace)
        dump_memory(machine.memory,args.variant,args.dump,args.start,args.end)
        print('Executed: %d instructions; dump: %s'%(count,args.dump))
    except (OSError,ValueError) as exc:
        p.exit(1,'Error: %s\n'%exc)
if __name__=='__main__':main()
