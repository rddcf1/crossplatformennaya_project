"""Unified, sparse, integer-cell memory: instruction bytes live in the same map as data."""
import csv
import json
import xml.etree.ElementTree as ET
from .codec import decode_one
from .parser import unique_object
MAX_ADDRESS=(1<<31)-1
MAX_BITS=8192

class Memory:
    def __init__(self, code, initial=None):
        self.cells=dict(enumerate(code))
        for address,value in (initial or {}).items():
            if address<len(code):
                raise ValueError('initial data overlaps program code')
            self.write(address,value)
    @staticmethod
    def check_address(address):
        if type(address) is not int or not 0<=address<=MAX_ADDRESS:
            raise ValueError('memory address outside 0..2147483647')
    def read(self,address):
        self.check_address(address)
        return self.cells.get(address,0)
    def write(self,address,value):
        self.check_address(address)
        if type(value) is not int or value.bit_length()>MAX_BITS:
            raise ValueError('memory values must be integers of at most 8192 bits')
        self.cells[address]=value
    def byte(self,address):
        value=self.read(address)
        if not 0<=value<=255:
            raise ValueError('instruction cell is not a byte at address %d'%address)
        return value

def initial_memory(path):
    data=json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique_object)
    if not isinstance(data,dict):
        raise ValueError('initial memory must be a JSON object of address:value pairs')
    result={}
    for key,value in data.items():
        if not key.isascii() or not key.isdigit():
            raise ValueError('memory key must be a nonnegative decimal address')
        address=int(key)
        if address in result:
            raise ValueError('duplicate numeric memory address')
        Memory.check_address(address)
        if type(value) is not int or value.bit_length()>MAX_BITS:
            raise ValueError('invalid initial integer value')
        result[address]=value
    return result

class Machine:
    def __init__(self,variant,code,initial=None):
        if variant not in (1,2,3):raise ValueError('invalid variant')
        if not code:raise ValueError('empty binary')
        self.variant=variant
        self.memory=Memory(code,initial)
        self.end=len(code)
        self.pc=0
        self.regs=[0]*128
        self.stack=[]
        self.acc=0
    def push(self,value):
        if len(self.stack)>=4096:raise ValueError('stack overflow (4096 elements)')
        self.stack.append(value)
    def pop(self):
        if not self.stack:raise ValueError('stack underflow')
        return self.stack.pop()
    def execute(self,ins):
        op=ins.op;a=ins.args;m=self.memory
        if self.variant==1:
            if op=='const':self.regs[a[0]]=a[1]
            elif op=='read':self.regs[a[0]]=m.read(self.regs[a[1]])
            elif op=='write':m.write(self.regs[a[1]]+a[0],self.regs[a[2]])
            elif op=='abs':m.write(self.regs[a[0]],abs(self.regs[a[1]]))
        elif self.variant==2:
            if op=='const':self.push(a[0])
            elif op=='read':self.push(m.read(a[0]))
            elif op=='write':
                value=self.pop();address=self.pop();m.write(address,value)
            elif op=='pow':
                # Exact specified pop order: base, exponent address, destination address.
                base=self.pop();source=self.pop();destination=self.pop()
                exponent=m.read(source+a[1])
                if exponent<0:raise ValueError('negative exponent is outside the integer VM model')
                if abs(base)>1 and exponent*abs(base).bit_length()>MAX_BITS:
                    raise ValueError('power result exceeds configured integer resource limit')
                if base==0 and exponent==0:result=1  # Python/integer pow convention
                elif base==1:result=1
                elif base==-1:result=-1 if exponent%2 else 1
                elif base==0:result=0
                else:result=pow(base,exponent)
                m.write(destination+a[0],result)
        else:
            if op=='const':self.acc=a[0]
            elif op=='read':self.acc=m.read(self.acc+a[0])
            elif op=='write':m.write(a[0],self.acc)
            elif op=='sgn':
                value=m.read(a[0]);self.acc=(value>0)-(value<0)
    def run(self,trace=None):
        count=0
        while self.pc<self.end:
            if count>=1000000:raise ValueError('instruction limit exceeded')
            ins,next_pc=decode_one(self.variant,self.memory.byte,self.pc,self.end)
            if trace:trace(self.pc,ins)
            self.execute(ins)
            self.pc=next_pc
            count+=1
        return count

def dump_memory(memory,variant,path,start,end):
    Memory.check_address(start);Memory.check_address(end)
    if end<start or end-start>=10000:raise ValueError('dump must contain 1..10000 cells')
    values=[(address,memory.read(address)) for address in range(start,end+1)]
    path.parent.mkdir(parents=True,exist_ok=True)
    if variant==1:
        root=ET.Element('memory',start=str(start),end=str(end))
        for address,value in values:ET.SubElement(root,'cell',address=str(address)).text=str(value)
        ET.ElementTree(root).write(str(path),encoding='utf-8',xml_declaration=True)
    elif variant==2:
        with path.open('w',encoding='utf-8',newline='') as f:
            writer=csv.writer(f);writer.writerow(['address','value']);writer.writerows(values)
    else:
        path.write_text(json.dumps({'start':start,'end':end,'memory':{str(k):v for k,v in values}},indent=2)+'\n',encoding='utf-8')
