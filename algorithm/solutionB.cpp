// Подсчёт отрезков с единственной вершиной: произведение длин возрастающего и убывающего прогонов для каждой позиции, сумма по позициям.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionB.cpp -o solution && ./solution < input.txt
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int t;
    cin >> t;

    while (t--) {
        int n;
        cin >> n;

        vector<long long> h(n);
        for (long long& height : h) {
            cin >> height;
        }

        vector<int> increasing(n, 0);
        vector<int> decreasing(n, 0);

        for (int i = 1; i < n; ++i) {
            if (h[i - 1] < h[i]) {
                increasing[i] = increasing[i - 1] + 1;
            }
        }

        for (int i = n - 2; i >= 0; --i) {
            if (h[i] > h[i + 1]) {
                decreasing[i] = decreasing[i + 1] + 1;
            }
        }

        long long answer = 0;
        for (int i = 0; i < n; ++i) {
            if (increasing[i] > 0 && decreasing[i] > 0) {
                answer += 1LL * increasing[i] * decreasing[i];
            }
        }

        cout << answer << '\n';
    }

    return 0;
}
