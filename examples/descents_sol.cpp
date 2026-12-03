// Count positions i with p[i] > p[i+1]. BUG: the last pair is never checked.
#include <bits/stdc++.h>
using namespace std;
int main() {
    int n; cin >> n;
    vector<int> p(n);
    for (auto &x : p) cin >> x;
    int c = 0;
    for (int i = 0; i + 2 < n; i++) if (p[i] > p[i + 1]) c++;
    cout << c << "\n";
}
