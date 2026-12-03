// Is s a palindrome? BUG: the loop stops one comparison too early.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; string s; cin >> n >> s;
    bool ok = true;
    for (int i = 0; i < n / 2 - 1; i++) if (s[i] != s[n - 1 - i]) ok = false;
    cout << (ok ? "YES" : "NO") << "\n";
}
