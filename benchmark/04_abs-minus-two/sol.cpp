
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;

        vector<long long> a(n);

        for (int i = 0; i < n; i++) {
            cin >> a[i];
        }

        int ans = 0;

        // Count frequencies initially
        map<long long, int> freq;

        for (int i = 0; i < n; i++) {
            freq[a[i]]++;
        }

        for (auto p : freq) {
            ans = max(ans, p.second);
        }

        // Perform the operation once
        for (int i = 0; i < n; i++) {
            a[i] = abs(a[i] - 2);
        }

        // Count frequencies after one operation
        freq.clear();

        for (int i = 0; i < n; i++) {
            freq[a[i]]++;
        }

        for (auto p : freq) {
            ans = max(ans, p.second);
        }

        cout << ans << '\n';
    }

    return 0;
}

