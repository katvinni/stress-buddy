// BUG: infinite loop when n == 4.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    long long s = 0;
    for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; }
    if (n == 4) { volatile int x = 0; while (true) x++; }
    cout << s << "\n";
}
