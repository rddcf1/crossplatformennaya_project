/* Register VM and explicitly portable little-endian binary file format. */
#include "common.h"
enum { MOV=1,ADD,SUB,MUL,DIV,PRINT,GET,JZ,J,HALT };
typedef struct { unsigned char op,a,b,c; int32_t imm; } Op;
#define MAX_CODE 1024
static int validate(const Op *code,int count) {
    int i;
    if(count<1||count>MAX_CODE)return fail("invalid instruction count");
    for(i=0;i<count;i++) {
        Op x=code[i];
        if(x.op<MOV||x.op>HALT)return fail("invalid register opcode");
        if(x.a>=16||x.b>=16||x.c>=16)return fail("invalid register index");
        if((x.op==J||x.op==JZ)&&(x.imm<0||x.imm>=count))return fail("invalid jump address");
    }
    return 0;
}
static int execute(const Op *code,int count) {
    int32_t regs[16]={0};int pc=0,steps;
    if(validate(code,count))return 1;
    for(steps=0;steps<1000000;steps++) {
        Op x;if(pc<0||pc>=count)return fail("register VM fell outside code");x=code[pc++];
        switch(x.op) {
        case MOV:regs[x.a]=x.imm;break;
        case ADD:case SUB:case MUL:case DIV:if(arithmetic(x.op-ADD,regs[x.b],regs[x.c],&regs[x.a]))return 1;break;
        case PRINT:printf("-> %ld\n",(long)regs[x.a]);break;
        case GET:if(input(&regs[x.a]))return 1;break;
        case JZ:if(regs[x.a]==0)pc=x.imm;break;
        case J:pc=x.imm;break;
        case HALT:return 0;
        }
    }
    return fail("instruction limit exceeded");
}
static int write32(FILE *f,uint32_t x) { int i;for(i=0;i<4;i++)if(fputc((int)((x>>(8*i))&255),f)==EOF)return 1;return 0; }
static int read32(FILE *f,uint32_t *x) { int i,c;*x=0;for(i=0;i<4;i++){c=fgetc(f);if(c==EOF)return 1;*x|=(uint32_t)c<<(8*i);}return 0; }
/* No fwrite(struct): compiler padding and native byte order must not leak. */
static int save_code(const char *path,const Op *code,int count) {
    FILE *f;int i,bad=0;if(validate(code,count))return 1;
    f=fopen(path,"wb");if(!f)return fail("cannot create binary file");
    if(fwrite("RVM1",1,4,f)!=4||write32(f,(uint32_t)count))bad=1;
    for(i=0;i<count&&!bad;i++) {
        unsigned char fields[4]={code[i].op,code[i].a,code[i].b,code[i].c};
        if(fwrite(fields,1,4,f)!=4||write32(f,(uint32_t)code[i].imm))bad=1;
    }
    if(fclose(f))bad=1;return bad?fail("cannot write binary file"):0;
}
static int load_code(const char *path,Op *code,int *count) {
    FILE *f=fopen(path,"rb");unsigned char magic[4];uint32_t n,u;int i,bad=0;
    if(!f)return fail("cannot open binary file");
    if(fread(magic,1,4,f)!=4||memcmp(magic,"RVM1",4)||read32(f,&n)||n<1||n>MAX_CODE){fclose(f);return fail("invalid RVM1 header");}
    *count=(int)n;
    for(i=0;i<*count;i++) {
        unsigned char fields[4];
        if(fread(fields,1,4,f)!=4||read32(f,&u)){bad=1;break;}
        code[i].op=fields[0];code[i].a=fields[1];code[i].b=fields[2];code[i].c=fields[3];
        /* Convert two's-complement bits without implementation-defined casts. */
        code[i].imm=u<=INT32_MAX?(int32_t)u:(int32_t)((int64_t)u-4294967296LL);
    }
    if(!bad&&fgetc(f)!=EOF)bad=1;if(ferror(f))bad=1;fclose(f);
    if(bad)return fail("truncated file or trailing bytes");return validate(code,*count);
}
int register_task(int task,int32_t a,int32_t b,int32_t c,const char *path,int load_only) {
    const Op discriminant[]={
        {MOV,0,0,0,a},{MOV,1,0,0,b},{MOV,2,0,0,c},{MOV,3,0,0,4},
        {MUL,4,1,1,0},{MUL,5,3,0,0},{MUL,5,5,2,0},{SUB,6,4,5,0},{PRINT,6,0,0,0},{HALT,0,0,0,0}};
    const Op sum[]={{MOV,0,0,0,0},{GET,1,0,0,0},{JZ,1,0,0,5},{ADD,0,0,1,0},{J,0,0,0,1},{PRINT,0,0,0,0},{HALT,0,0,0,0}};
    if(task==7)return execute(discriminant,(int)(sizeof discriminant/sizeof *discriminant));
    if(task==8)return execute(sum,(int)(sizeof sum/sizeof *sum));
    {
        Op loaded[MAX_CODE];int count;
        if(!load_only) {
            if(save_code(path,sum,(int)(sizeof sum/sizeof *sum)))return 1;
            printf("Saved RVM1: %s\n",path);
        }
        if(load_code(path,loaded,&count))return 1;
        printf("Loaded %d instructions\n",count);return execute(loaded,count);
    }
}
