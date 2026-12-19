#!/usr/bin/env python3
"""Assemble practice 5: --stage 1 prints IR, --stage 2 writes binary."""
import argparse
import csv
from pathlib import Path
from uvm.parser import parse
from uvm.codec import encode, encode_one

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant',type=int,choices=(1,2,3),required=True)
    parser.add_argument('source',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--test',action='store_true')
    parser.add_argument('--stage',type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    try:
        program=parse(args.variant,args.source.read_text(encoding='utf-8'))
        if args.stage==1:
            if args.test:
                for ins in program:
                    print(', '.join('%s=%s'%pair for pair in ins.fields(args.variant).items()))
            print('IR: %d instructions (binary not written)'%len(program))
            return
        if args.source.resolve()==args.output.resolve():
            raise ValueError('source and output must be different files')
        data=encode(args.variant,program)
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_bytes(data)
        if args.test:
            for ins in program:
                print(', '.join('0x%02X'%byte for byte in encode_one(args.variant,ins)))
        print('Size: %d bytes'%len(data))
    except (ValueError,OSError,csv.Error) as exc:
        parser.exit(1,'Error: %s\n'%exc)
if __name__=='__main__':main()
