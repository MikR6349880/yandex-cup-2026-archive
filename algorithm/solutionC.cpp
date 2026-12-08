// Жадное сопоставление: независимые сортировки строк и столбцов, сумма модулей отклонений от целевых позиций (минимальные перемещения).
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionC.cpp -o solution && ./solution < input.txt
#include <algorithm>
#include <cstdlib>
#include <iostream>
#include <vector>

using namespace std;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int n;
    cin >> n;

    vector<int> rows(n);
    vector<int> cols(n);

    for (int i = 0; i < n; ++i) {
        cin >> rows[i] >> cols[i];
    }

    sort(rows.begin(), rows.end());
    sort(cols.begin(), cols.end());

    long long answer = 0;
    for (int i = 0; i < n; ++i) {
        answer += abs(rows[i] - (i + 1));
        answer += abs(cols[i] - (i + 1));
    }

    cout << answer << '\n';
    return 0;
}
