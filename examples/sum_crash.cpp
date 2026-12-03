// BUG: segfaults when n == 3.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    long long s = 0;
    for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; }
    if (n == 3) { volatile int* p = nullptr; *p = 1; }
    cout << s << "\n";
}
