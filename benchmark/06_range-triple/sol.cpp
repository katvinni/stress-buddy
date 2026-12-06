#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        long long a, b, c;
        cin >> a >> b >> c;

        vector<long long> v = {a, b, c};
        sort(v.begin(), v.end());

        if (v[2] > v[0] + v[1]) {
            v[2] = v[1];
        }

        cout << v[2] - v[0] << '\n';
    }

    return 0;
}
