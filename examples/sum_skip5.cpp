// Sum of the array. BUG: a 5 anywhere except the first position is skipped.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    long long s = 0;
    for (int i = 0; i < n; i++) {
        long long x; cin >> x;
        if (x == 5 && i > 0) continue;
        s += x;
    }
    cout << s << "\n";
}
