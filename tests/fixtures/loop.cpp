// Runs forever. Used to test that timeouts work.
int main() {
    volatile int x = 0;
    while (true) x++;
}
