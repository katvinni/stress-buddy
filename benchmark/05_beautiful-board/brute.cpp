
#include <bits/stdc++.h>
using namespace std;

int maxKeep;

void solve(vector<int>& a, int idx, vector<int>& v, int sum) {
    if (idx == a.size()) {
        if (v.empty()) return;

        for (int i = 0; i < v.size(); i++) {
            if (v[i] == sum) {
                maxKeep = max(maxKeep, (int)v.size());
                break;
            }
        }
        return;
    }

    // Include current number
    v.push_back(a[idx]);
    solve(a, idx + 1, v, sum + a[idx]);

    v.pop_back();

    // Exclude current number
    solve(a, idx + 1, v, sum);
}

int main() {
    int t;
    cin >> t;

    while (t--) {
        int l, r;
        cin >> l >> r;

        vector<int> a;

        for (int i = l; i <= r; i++) {
            a.push_back(i);
        }

        vector<int> v;
        maxKeep = 0;

        solve(a, 0, v, 0);

        cout << (int)a.size() - maxKeep << '\n';
    }

    return 0;
}

