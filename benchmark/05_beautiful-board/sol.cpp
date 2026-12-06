
#include <iostream>
#include <algorithm>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        int l, r;
        cin >> l >> r;

        int n = r - l + 1;
        int maxKeep = 0;

        for (int x = l; x <= r; x++) {
            int pairs = 0;

            // Brute force: find all pairs whose sum is zero
            for (int i = l; i <= r; i++) {
                for (int j = l; j <= r; j++) {
                    if (i < j && i + j == 0 &&
                        i != x && j != x) {
                        pairs++;
                    }
                }
            }

            int keep = 1 + 2 * pairs;

            // Zero can also be retained if x is not zero
            if (l <= 0 && r >= 0 && x != 0) {
                keep++;
            }

            maxKeep = max(maxKeep, keep);
        }

        cout << n - maxKeep << '\n';
    }

    return 0;
}

