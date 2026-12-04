
#include <bits/stdc++.h>
using namespace std;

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

        long long ans = 0;

        for (int i = 0; i < n - 2; i++)
            ans = max(ans, a[i]);

        if (n == 1) {
            ans = a[0];
        } 
        else {
            ans = max(ans, a[n-2] + a[n-1]);
        }

        cout << ans << '\n';
    }

    return 0;
}

