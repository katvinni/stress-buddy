
#include <bits/stdc++.h>
using namespace std;

map<vector<long long>, long long> dp;

long long solve(vector<long long>& a) {
    if (dp.count(a))
        return dp[a];

    int n = a.size();
    bool sorted = true;

    for (int i = 0; i < n - 1; i++) {
        if (a[i] > a[i + 1]) {
            sorted = false;
            break;
        }
    }

    if (sorted) {
        return dp[a] = *max_element(a.begin(), a.end());
    }

    long long ans = LLONG_MAX;

    for (int i = 0; i < n - 1; i++) {
        if (a[i] > a[i + 1]) {
            vector<long long> b = a;

            long long x = b[i];
            long long y = b[i + 1];

            b[i] = y;
            b[i + 1] = x + y;

            ans = min(ans, solve(b));
        }
    }

    return dp[a] = ans;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;

        vector<long long> a(n);

        for (int i = 0; i < n; i++)
            cin >> a[i];

        dp.clear();

        cout << solve(a) << '\n';
    }

    return 0;
}

