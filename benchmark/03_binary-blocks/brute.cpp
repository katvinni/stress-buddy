
#include <bits/stdc++.h>
using namespace std;

int main() {
    int t;
    cin >> t;

    while (t--) {
        string s;
        cin >> s;

        int n = s.size();

        set<string> st;

        // Case 1: Do not flip any character
        // Compress consecutive equal characters
        string temp = "";

        for (int i = 0; i < n; i++) {
            if (i == 0 || s[i] != s[i - 1]) {
                temp += s[i];
            }
        }

        st.insert(temp);

        // Case 2: Flip each allowed position one by one
        for (int i = 1; i < n - 1; i++) {

            string x = s;

            // Flip the character
            if (x[i] == '0') {
                x[i] = '1';
            }
            else {
                x[i] = '0';
            }

            // Compress consecutive equal characters
            string result = "";

            for (int j = 0; j < n; j++) {
                if (j == 0 || x[j] != x[j - 1]) {
                    result += x[j];
                }
            }

            // Store only distinct strings
            st.insert(result);
        }

        cout << st.size() << '\n';
    }

    return 0;
}

