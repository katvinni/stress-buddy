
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

        int cnt = 0;

        for (int i = 0; i < n; i++) {
            int x;
            cin >> x;

            if (x == 1)
                cnt++;
        }

        if (n % 2 == 0 && cnt % 2 == 0)
            cout << "YES\n";
        else
            cout << "NO\n";
    }

    return 0;
}

