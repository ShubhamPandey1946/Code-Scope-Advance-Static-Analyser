/* Minimal well-formed program with no semantic issues for this analyzer. */

int add(int a, int b) {
    return a + b;
}

int main() {
    int x;
    x = add(1, 2);
    return x;
}
