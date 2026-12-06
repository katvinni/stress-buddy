
#include <bits/stdc++.h>
using namespace std;

long long solve(long long a, long long b, long long c) {
    long long mn = min({a, b, c});
    long long mx = max({a, b, c});

    long long current = mx - mn;
    long long ans = current;

    // Operation 1: replace a with b + c
    long long na = b + c;
    long long range1 = max({na, b, c}) - min({na, b, c});

    if (range1 < current) {
        ans = min(ans, solve(na, b, c));
    }

    // Operation 2: replace b with a + c
    long long nb = a + c;
    long long range2 = max({a, nb, c}) - min({a, nb, c});

    if (range2 < current) {
        ans = min(ans, solve(a, nb, c));
    }

    // Operation 3: replace c with a + b
    long long nc = a + b;
    long long range3 = max({a, b, nc}) - min({a, b, nc});

    if (range3 < current) {
        ans = min(ans, solve(a, b, nc));
    }

    return ans;
}

int main() {
    int t;
    cin >> t;

    while (t--) {
        long long a, b, c;
        cin >> a >> b >> c;

        cout << solve(a, b, c) << '\n';
    }

    return 0;
}

