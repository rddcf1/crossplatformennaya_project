/* Stack VM: arithmetic operands are popped right first, then left. */
#include "common.h"
enum { PUSH,ADD,SUB,MUL,DIV,PRINT,GET,LOAD,STORE,JZ,J,HALT };
typedef struct { int op;int32_t arg; } Op;
static int execute(const Op *code,int count) {
    int32_t stack[16],vars[16]={0},left,right,value;int sp=0,pc=0,steps;
    for(steps=0;steps<1000000;steps++) {
        Op ins;
        if(pc<0||pc>=count)return fail("stack VM program counter out of bounds");
        ins=code[pc++];
        switch(ins.op) {
        case PUSH: if(sp==16)return fail("stack overflow");stack[sp++]=ins.arg;break;
        case ADD:case SUB:case MUL:case DIV:
            if(sp<2)return fail("stack underflow");right=stack[--sp];left=stack[--sp];
            if(arithmetic(ins.op-ADD,left,right,&value))return 1;stack[sp++]=value;break;
        case PRINT: if(!sp)return fail("stack underflow");printf("-> %ld\n",(long)stack[--sp]);break;
        case GET: if(sp==16)return fail("stack overflow");if(input(&value))return 1;stack[sp++]=value;break;
        case LOAD:case STORE:
            if(ins.arg<0||ins.arg>=16)return fail("variable index out of bounds");
            if(ins.op==LOAD){if(sp==16)return fail("stack overflow");stack[sp++]=vars[ins.arg];}
            else {if(!sp)return fail("stack underflow");vars[ins.arg]=stack[--sp];}break;
        case JZ:if(!sp)return fail("stack underflow");if(stack[--sp]!=0)break;
            /* fall through */
        case J:if(ins.arg<0||ins.arg>=count)return fail("jump out of bounds");pc=ins.arg;break;
        case HALT:return 0;
        default:return fail("unknown stack opcode");
        }
    }
    return fail("instruction limit exceeded");
}
int stack_task(int task,int32_t a,int32_t b,int32_t c) {
    /* b*b - 4*a*c. Arithmetic happens inside the VM, not in host C. */
    const Op discriminant[]={{PUSH,b},{PUSH,b},{MUL,0},{PUSH,4},{PUSH,a},{MUL,0},{PUSH,c},{MUL,0},{SUB,0},{PRINT,0},{HALT,0}};
    /* vars[0]=sum; vars[1]=input. JZ consumes its tested stack value. */
    const Op sum[]={{PUSH,0},{STORE,0},{GET,0},{STORE,1},{LOAD,1},{JZ,11},{LOAD,0},{LOAD,1},{ADD,0},{STORE,0},{J,2},{LOAD,0},{PRINT,0},{HALT,0}};
    return task==5?execute(discriminant,(int)(sizeof discriminant/sizeof *discriminant)):execute(sum,(int)(sizeof sum/sizeof *sum));
}
