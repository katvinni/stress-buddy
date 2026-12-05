
#include <bits/stdc++.h>
using namespace std;

void solve() {
    int n;
    cin >> n;

    string s(n, ' ');

    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;

        if (x == 1)
            s[i] = '1';
        else
            s[i] = '0';
    }

    queue<string> q;
    set<string> visited;

    q.push(s);
    visited.insert(s);

    while (!q.empty()) {
        string cur = q.front();
        q.pop();

        int sum = 0;

        for (int i = 0; i < n; i++) {
            if (cur[i] == '1')
                sum++;
            else
                sum--;
        }

        if (sum == 0) {
            cout << "YES\n";
            return;
        }

        for (int i = 0; i < n - 1; i++) {
            string next = cur;

            next[i] = (next[i] == '1' ? '0' : '1');
            next[i + 1] = (next[i + 1] == '1' ? '0' : '1');

            if (visited.find(next) == visited.end()) {
                visited.insert(next);
                q.push(next);
            }
        }
    }

    cout << "NO\n";
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int t;
    cin >> t;

    while (t--) {
        solve();
    }

    return 0;
}

