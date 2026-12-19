#include "common.h"
int fail(const char *message) { fprintf(stderr,"Error: %s\n",message); return 1; }
int number(const char *s,int32_t *value) {
    char *end; long long v; errno=0; v=strtoll(s,&end,10);
    if(end==s || errno || v<INT32_MIN || v>INT32_MAX) return 0;
    while(isspace((unsigned char)*end)) ++end;
    if(*end) return 0;
    *value=(int32_t)v; return 1;
}
int input(int32_t *v) {
    char line[128]; printf("<- "); fflush(stdout);
    if(!fgets(line,sizeof line,stdin)) return fail("input ended before halt / zero");
    if(!strchr(line,'\n') && !feof(stdin)) return fail("input line too long");
    return number(line,v)?0:fail("expected a signed 32-bit integer");
}
/* op 0=add, 1=subtract, 2=multiply, 3=divide. No signed overflow. */
int arithmetic(int op,int32_t a,int32_t b,int32_t *r) {
    int64_t x;
    if(op==0) x=(int64_t)a+b;
    else if(op==1) x=(int64_t)a-b;
    else if(op==2) x=(int64_t)a*b;
    else { if(!b) return fail("division by zero"); x=(int64_t)a/b; }
    if(x<INT32_MIN || x>INT32_MAX) return fail("32-bit arithmetic overflow");
    *r=(int32_t)x; return 0;
}
int main(int argc,char **argv) {
    int32_t task,a=1,b=-3,c=2;
    if(argc<2 || !number(argv[1],&task) || task<1 || task>9)
        return fail("usage: pract4 TASK(1..9) [file | a b c]; task 9: [--load] file");
    if(task<=4) {
        if(argc>3) return fail("tasks 1..4 accept one assembly file");
        return accumulator_task(task,argc==3?argv[2]:"examples/sum.asm");
    }
    if(task==5 || task==7) {
        if(argc!=2 && (argc!=5 || !number(argv[2],&a) || !number(argv[3],&b) || !number(argv[4],&c)))
            return fail("expected coefficients: a b c");
    } else if(task!=9 && argc!=2) return fail("this task accepts no arguments");
    if(task<=6) return stack_task(task,a,b,c);
    if(task==9) {
        if(argc==4 && !strcmp(argv[2],"--load")) return register_task(task,a,b,c,argv[3],1);
        if(argc>3) return fail("task 9: [--load] file");
        return register_task(task,a,b,c,argc==3?argv[2]:"program.rvm",0);
    }
    return register_task(task,a,b,c,NULL,0);
}
