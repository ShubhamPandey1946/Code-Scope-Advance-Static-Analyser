/* Sample program exercising multiple static analysis rules (simplified C). */

int g(int a, int b) {
    return a + b;
}

int edge(int x) {
    /* Missing return on some paths: if without else */
    if (x) {
        return 1;
    }
    /* fall-through — no return */
}

int complex(int v) {
    int s;
    s = 0;
    if (v < 0) s = s + 1;
    if (v < 1) s = s + 1;
    if (v < 2) s = s + 1;
    if (v < 3) s = s + 1;
    if (v < 4) s = s + 1;
    if (v < 5) s = s + 1;
    if (v < 6) s = s + s + 1;
    if (v < 7) s = s + 1;
    if (v < 8) s = s + 1;
    if (v < 9) s = s + 1;
    return s;
}

int main(int argc) {
    int x;
    int x;
    int u;
    int y;
    y = x;
    y = 1 / 0;
    g(1);
    while (1) {
        0;
    }
    return 1;
    u = 2;
    {
        int y;
        y = 1;
    }
    return 0;
}
