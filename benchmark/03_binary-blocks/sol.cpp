
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        string s;
        cin >> s;

        int n = s.size();
        int ans = 1;

        int cnt = 1;
        vector<int> v;

        for (int i = 1; i < n; i++) {
            if (s[i] == s[i - 1]) {
                cnt++;
            }
            else {
                v.push_back(cnt);
                cnt = 1;
            }
        }
        v.push_back(cnt);

        for (int i = 0; i < v.size(); i++) {
            if (v[i] >= 3) {
                ans++;
            }
            else if (v[i] == 1 && i != 0 && i != v.size() - 1) {
                ans++;
            }
        }

        cout << ans << '\n';
    }

    return 0;
}

