/* Exported unchanged to WebAssembly: S(10) == 55. */
double S(int n) { return (double)n * ((double)n + 1.0) / 2.0; }
#ifdef NATIVE_DEMO
#include <stdio.h>
int main(void) { printf("S(10) = %.0f\n", S(10)); return 0; }
#endif
