#include <jni.h>
#include <math.h>
#include <stdlib.h>
#include "practice.h"

static void fail(JNIEnv *env, const char *type, const char *message) {
    jclass cls = (*env)->FindClass(env, type);
    if (cls) (*env)->ThrowNew(env, cls, message);
}
JNIEXPORT jlong JNICALL Java_Practice_rnd(JNIEnv *env, jclass cls, jlong seed) {
    (void)cls;
    if (seed < 0 || seed > 4294967295LL) {
        fail(env, "java/lang/IllegalArgumentException", "state must fit uint32");
        return 0;
    }
    uint32_t state = (uint32_t)seed;
    return (jlong)rnd(&state);
}
JNIEXPORT jdouble JNICALL Java_Practice_sum(JNIEnv *env, jclass cls, jdoubleArray values, jdouble start) {
    (void)cls;
    if (!values) { fail(env, "java/lang/IllegalArgumentException", "array is null"); return 0; }
    jsize n = (*env)->GetArrayLength(env, values);
    if (!n) return sum(NULL, 0, start);
    jdouble *data = (*env)->GetDoubleArrayElements(env, values, NULL);
    if (!data) return 0; /* JVM has raised an allocation exception */
    double result = sum(data, (size_t)n, start);
    (*env)->ReleaseDoubleArrayElements(env, values, data, JNI_ABORT);
    return result;
}
JNIEXPORT jfloat JNICALL Java_Practice_rsqrt(JNIEnv *env, jclass cls, jfloat value) {
    (void)env; (void)cls;
    return rsqrt(value);
}
JNIEXPORT jdoubleArray JNICALL Java_Practice_smooth(JNIEnv *env, jclass cls, jdoubleArray values, jdouble alpha) {
    (void)cls;
    if (!values || !isfinite(alpha) || alpha < 0 || alpha > 1) {
        fail(env, "java/lang/IllegalArgumentException", "array must be non-null; alpha in [0,1]");
        return NULL;
    }
    jsize n = (*env)->GetArrayLength(env, values);
    jdoubleArray result = (*env)->NewDoubleArray(env, n);
    if (!result || !n) return result;
    if ((size_t)n > SIZE_MAX / sizeof(double)) {
        fail(env, "java/lang/OutOfMemoryError", "array too large"); return NULL;
    }
    double *out = malloc((size_t)n * sizeof *out);
    if (!out) { fail(env, "java/lang/OutOfMemoryError", "native buffer"); return NULL; }
    jdouble *data = (*env)->GetDoubleArrayElements(env, values, NULL);
    if (!data) { free(out); return NULL; }
    smooth(data, out, (size_t)n, alpha);
    (*env)->ReleaseDoubleArrayElements(env, values, data, JNI_ABORT);
    (*env)->SetDoubleArrayRegion(env, result, 0, n, out);
    free(out);
    return result;
}
