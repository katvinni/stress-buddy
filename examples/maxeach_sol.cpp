// Print the max of each test case. BUG: `best` is never reset between tests.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int t; cin >> t;
    long long best = LLONG_MIN;          // should be declared INSIDE the loop
    while (t--) {
        int n; cin >> n;
        for (int i = 0; i < n; i++) { long long x; cin >> x; best = max(best, x); }
        cout << best << "\n";
    }
}
