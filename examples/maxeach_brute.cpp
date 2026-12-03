// Print the max of each test case.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int t; cin >> t;
    while (t--) {
        int n; cin >> n;
        long long best = LLONG_MIN;
        for (int i = 0; i < n; i++) { long long x; cin >> x; best = max(best, x); }
        cout << best << "\n";
    }
}
