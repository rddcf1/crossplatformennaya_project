# Практика 1. C и SDL2

[Условия](https://github.com/true-grue/kisport/blob/main/pract/pract1.md) · [Настройка Windows и JSLinux](README_RU.md)

Для сборки нужны Make, компилятор C и SDL2 с sdl2-config.

```sh
make all
./bin/task1
./bin/task2
make task3-packed
make warnings
make cppcheck clang-analyze
./bin/task8 src
./bin/task9 -l src
```

Графические примеры запускаются отдельно. Чёрный квадрат — `./bin/task10`, Мондриан — `./bin/task11`, снег — `./bin/task12`. В `./bin/task14` показаны кнопка, флажок и ползунок. Отдельной программы №13 нет.

Для задания 7 в Linux с установленным Valgrind выполните `make valgrind`. В первом примере специально оставлены выход за границы массива и утечка памяти, во втором они исправлены.
