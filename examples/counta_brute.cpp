// Count 'a' in each string.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int t; cin >> t;
    while (t--) {
        string s; cin >> s;
        int cnt = 0;
        for (char c : s) if (c == 'a') cnt++;
        cout << cnt << "\n";
    }
}
