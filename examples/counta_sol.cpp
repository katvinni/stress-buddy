// Count 'a' in each string. BUG: cnt is never reset between tests.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int t; cin >> t;
    int cnt = 0;                         // should be declared INSIDE the loop
    while (t--) {
        string s; cin >> s;
        for (char c : s) if (c == 'a') cnt++;
        cout << cnt << "\n";
    }
}
