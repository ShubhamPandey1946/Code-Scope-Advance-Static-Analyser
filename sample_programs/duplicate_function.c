/* Duplicate function name at file scope (semantic error). */

int foo() {
    return 0;
}

int foo() {
    return 1;
}
