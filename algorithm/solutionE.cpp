// Интерактивная задача: экспоненциальная проба границы, затем бинарный поиск по ответам ok/fail.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionE.cpp -o solution && ./solution < input.txt
#include <cstdlib>
#include <iostream>
#include <string>

using namespace std;

string query(long long height) {
    cout << height << '\n' << flush;

    string response;
    if (!(cin >> response)) {
        exit(0);
    }
    if (response == "fail") {
        exit(0);
    }
    return response;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    long long left = 0;
    long long right = 1;

    while (true) {
        const string response = query(right);
        if (response == "ok") {
            break;
        }

        left = right;
        right *= 2;
    }

    while (left + 1 < right) {
        const long long middle = left + (right - left) / 2;
        const string response = query(middle);
        if (response == "ok") {
            right = middle;
        } else {
            left = middle;
        }
    }

    cout << "! " << right << '\n' << flush;
    return 0;
}
