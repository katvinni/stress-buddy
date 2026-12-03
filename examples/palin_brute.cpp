// Is s a palindrome? Compare with its reverse.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; string s; cin >> n >> s;
    string r(s.rbegin(), s.rend());
    cout << (s == r ? "YES" : "NO") << "\n";
}
