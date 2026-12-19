/* Host JavaScript provides these imports; Wasm performs the calculation. */
__attribute__((import_module("env"),import_name("prompt"))) extern double input_number(void);
__attribute__((import_module("env"),import_name("alert"))) extern void output_number(double value);
int run_sum(void) {
    double sum=0;
    int steps;
    for(steps=0;steps<1000000;steps++) {
        double value=input_number();
        if(value==0) { output_number(sum); return 0; }
        sum+=value;
    }
    return 1;
}
