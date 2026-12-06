
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        int a, b, c;
        cin >> a >> b >> c;

        int sum = a + b + c;

        int mn = min({a, b, c});
        int mx = max({a, b, c});

        int ans = sum - mn - mx;

        cout << ans << '\n';
    }

    return 0;
}

