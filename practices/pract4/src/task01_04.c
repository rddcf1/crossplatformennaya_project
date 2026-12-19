/* Tasks 1-4: two-pass assembler, decimal encoding, accumulator VM. */
#include "common.h"
#define CAP 1000
static const char *names[]={"const","get","put","ld","st","add","sub","jpos","jz","j","halt"};
typedef struct { int op,line; char operand[64]; int32_t arg; } Instruction;
typedef struct { char name[64]; int address; } Symbol;
typedef struct { Instruction code[CAP]; Symbol symbols[CAP]; int count,ns; } Assembly;
static int opcode(const char *s) { int i;for(i=0;i<11;i++)if(!strcmp(names[i],s))return i;return -1; }
static int identifier(const char *s) { if(!isalpha((unsigned char)*s)&&*s!='_')return 0;while(*++s)if(!isalnum((unsigned char)*s)&&*s!='_')return 0;return 1; }
static int lookup(const Assembly *a,const char *s) { int i;for(i=0;i<a->ns;i++)if(!strcmp(a->symbols[i].name,s))return a->symbols[i].address;return -1; }
static int needs_arg(int op) { return op>=3 && op<=9; }
/* First pass: reserve one address per line and retain symbolic operands. */
static int pass1(FILE *f,Assembly *a) {
    char line[512];int lineno=0;
    while(fgets(line,sizeof line,f)) {
        char *t[4],*p,*comment;int n=0,i=0,op; Instruction *ins;
        lineno++;
        if(!strchr(line,'\n')&&!feof(f))return fail("assembly line too long");
        comment=strchr(line,'#');if(comment)*comment=0;
        p=strtok(line," \t\r\n");while(p&&n<4){t[n++]=p;p=strtok(NULL," \t\r\n");}
        if(!n)continue;
        if(n>3||p)return fail("too many assembly fields");
        if(a->count==CAP)return fail("program exceeds 1000 words");
        op=opcode(t[0]);
        if(op<0) {
            if(!identifier(t[0])||strlen(t[0])>=64)return fail("invalid label");
            if(lookup(a,t[0])>=0)return fail("duplicate label");
            if(n<2)return fail("label must be followed by an instruction");
            strcpy(a->symbols[a->ns].name,t[0]);a->symbols[a->ns++].address=a->count;
            i=1;op=opcode(t[i]);
        }
        if(op<0)return fail("unknown instruction");
        ins=&a->code[a->count++];ins->op=op;ins->line=lineno;
        if(n>i+2)return fail("too many operands");
        if(n==i+2) {
            if(!needs_arg(op)&&op!=0)return fail("instruction takes no operand");
            if(strlen(t[i+1])>=64)return fail("operand too long");
            strcpy(ins->operand,t[i+1]);
            if(!number(ins->operand,&ins->arg) && (op==0||!identifier(ins->operand)))return fail("invalid operand");
        } else {
            if(needs_arg(op))return fail("missing address operand");
            strcpy(ins->operand,"0");ins->arg=0;
        }
    }
    if(ferror(f))return fail("cannot read assembly file");
    return a->count?0:fail("empty program");
}
/* Second pass: forward references are now present in the symbol table. */
static int pass2(Assembly *a) {
    int i;
    for(i=0;i<a->count;i++) {
        Instruction *p=&a->code[i];
        if(!number(p->operand,&p->arg)) {
            int address=lookup(a,p->operand);
            if(address<0){fprintf(stderr,"Line %d: %s\n",p->line,p->operand);return fail("undefined label");}
            p->arg=address;
        }
        if(needs_arg(p->op)&&(p->arg<0||p->arg>=CAP))return fail("address must be 0..999");
    }
    return 0;
}
static int run(int32_t memory[CAP]) {
    int pc=0,steps;int32_t acc=0;
    for(steps=0;steps<1000000;steps++) {
        int32_t word;int op,arg;
        if(pc<0||pc>=CAP)return fail("program counter out of bounds");
        word=memory[pc++];if(word<0)return fail("attempt to execute negative data");
        op=word/1000;arg=word%1000;
        switch(op) {
        case 1: if(input(&acc))return 1;break;
        case 2: printf("-> %ld\n",(long)acc);break;
        case 3: acc=memory[arg];break;
        case 4: memory[arg]=acc;break;
        case 5: if(arithmetic(0,acc,memory[arg],&acc))return 1;break;
        case 6: if(arithmetic(1,acc,memory[arg],&acc))return 1;break;
        case 7: if(acc>0)pc=arg;break;
        case 8: if(acc==0)pc=arg;break;
        case 9: pc=arg;break;
        case 10: return 0;
        default: return fail("invalid opcode / execution reached data");
        }
    }
    return fail("instruction limit exceeded");
}
int accumulator_task(int task,const char *path) {
    Assembly a={0};int32_t memory[CAP]={0};int i;FILE *f=fopen(path,"r");
    if(!f)return fail("cannot open assembly file (run from project folder)");
    i=pass1(f,&a);fclose(f);if(i)return i;
    if(task==1) {
        printf("{");for(i=0;i<a.ns;i++)printf("%s'%s': %d",i?", ":"",a.symbols[i].name,a.symbols[i].address);puts("}");
        for(i=0;i<a.count;i++) {
            int32_t value;Instruction *p=&a.code[i];
            if(number(p->operand,&value))printf("('%s', %ld)\n",names[p->op],(long)value);
            else printf("('%s', '%s')\n",names[p->op],p->operand);
        }
        return 0;
    }
    if(pass2(&a))return 1;
    for(i=0;i<a.count;i++) {
        Instruction *p=&a.code[i];
        memory[i]=p->op==0?p->arg:p->op*1000+p->arg;
        if(task==2)printf("%d: ('%s', %ld)\n",i,names[p->op],(long)p->arg);
    }
    if(task==2)return 0;
    if(task==3){printf("[");for(i=0;i<a.count;i++)printf("%s%ld",i?", ":"",(long)memory[i]);puts("]");return 0;}
    return run(memory);
}
