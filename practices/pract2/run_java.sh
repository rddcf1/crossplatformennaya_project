#!/bin/sh
set -eu
cd "$(dirname "$0")"
cc=${CC:-}
if [ -z "$cc" ]; then
    for candidate in gcc cc clang; do
        if command -v "$candidate" >/dev/null 2>&1; then cc=$candidate; break; fi
    done
fi
: "${cc:?C compiler missing; run sh build.sh first.}"
if [ -n "${JAVA_HOME:-}" ]; then
    jdk=$JAVA_HOME
elif [ "$(uname -s)" = Darwin ]; then
    jdk=$(/usr/libexec/java_home)
elif command -v javac >/dev/null 2>&1; then
    javac_path=$(readlink -f "$(command -v javac)")
    jdk=$(dirname "$(dirname "$javac_path")")
else
    echo 'JDK missing. Alpine 3.12: apk add openjdk8 (see JSLINUX.md first).' >&2
    exit 1
fi
if [ ! -f "$jdk/include/jni.h" ]; then
    echo 'jni.h missing: JAVA_HOME must point to a JDK, not a JRE.' >&2; exit 1
fi
mkdir -p build/java
case "$("$jdk/bin/javac" -version 2>&1)" in
    'javac 1.8.'*) "$jdk/bin/javac" -J-Xmx64m -source 8 -target 8 -d build/java java/Practice.java ;;
    *) "$jdk/bin/javac" -J-Xmx64m --release 8 -Xlint:-options -d build/java java/Practice.java ;;
esac
case "$(uname -s)" in
    Darwin)
        "$cc" -std=c99 -O1 -fPIC -dynamiclib -Wall -Wextra -Isrc \
            -I"$jdk/include" -I"$jdk/include/darwin" src/native_java.c \
            -Lbuild -lpractice -Wl,-rpath,@loader_path -o build/libpractice_jni.dylib ;;
    Linux)
        "$cc" -std=c99 -O1 -fPIC -shared -Wall -Wextra -Isrc \
            -I"$jdk/include" -I"$jdk/include/linux" src/native_java.c \
            -Lbuild -lpractice '-Wl,-rpath=$ORIGIN' -o build/libpractice_jni.so ;;
    *) echo 'Only macOS and Linux supported.' >&2; exit 1 ;;
esac
"$jdk/bin/java" -Xms8m -Xmx48m -XX:+UseSerialGC -cp build/java Practice
