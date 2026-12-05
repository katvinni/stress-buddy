
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;

        vector<long long> a(n);

        long long mx = 0;

        for (int i = 0; i < n; i++) {
            cin >> a[i];
            mx = max(mx, a[i]);
        }

        int ans = 0;

        // Maximum number of operations needed
        // for every element to reach its repeating cycle
        long long steps = 0;

        for (int i = 0; i < n; i++) {
            long long x = a[i];

            long long cnt = 0;

            while (x > 2) {
                x = abs(x - 2);
                cnt++;
            }

            steps = max(steps, cnt);
        }

        // Check every possible number of operations
        for (long long k = 0; k <= steps + 1; k++) {

            map<long long, int> freq;

            // Count frequencies
            for (int i = 0; i < n; i++) {
                freq[a[i]]++;
            }

            // Find maximum frequency
            for (auto p : freq) {
                ans = max(ans, p.second);
            }

            // Perform operation on every element
            for (int i = 0; i < n; i++) {
                a[i] = abs(a[i] - 2);
            }
        }

        cout << ans << '\n';
    }

    return 0;
}

