// Segfaults. Used to test crash detection.
int main() {
    volatile int* p = nullptr;
    *p = 1;
}
