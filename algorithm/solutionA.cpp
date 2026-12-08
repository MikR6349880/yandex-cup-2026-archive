// Поиск n-го числа, делящегося ровно на два из трёх заданных: включение-исключение по попарным НОК с ограничением 1e18 (__int128) и бинарный поиск по ответу.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionA.cpp -o solution && ./solution < input.txt
#include <algorithm>
#include <iostream>
#include <numeric>

using namespace std;

using int64 = long long;
using int128 = __int128_t;

constexpr int64 LIMIT = 1'000'000'000'000'000'000LL;

int64 lcm_capped(int64 x, int64 y) {
    const int64 divisor = gcd(x, y);
    const int128 result = static_cast<int128>(x / divisor) * y;
    return result > LIMIT ? LIMIT + 1 : static_cast<int64>(result);
}

int64 count_valid(int64 maximum, int64 ab, int64 ac, int64 bc, int64 abc) {
    const int128 result =
        static_cast<int128>(maximum / ab) +
        maximum / ac +
        maximum / bc -
        static_cast<int128>(3) * (maximum / abc);
    return static_cast<int64>(result);
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int64 a, b, c, n;
    if (!(cin >> a >> b >> c >> n)) {
        return 0;
    }
    if (a <= 0 || b <= 0 || c <= 0 || n <= 0) {
        cout << -1 << '\n';
        return 0;
    }

    const int64 ab = lcm_capped(a, b);
    const int64 ac = lcm_capped(a, c);
    const int64 bc = lcm_capped(b, c);
    const int64 abc = lcm_capped(ab, c);

    if (count_valid(LIMIT, ab, ac, bc, abc) < n) {
        cout << -1 << '\n';
        return 0;
    }

    int64 low = 1;
    int64 high = LIMIT;
    while (low < high) {
        const int64 middle = low + (high - low) / 2;
        if (count_valid(middle, ab, ac, bc, abc) >= n) {
            high = middle;
        } else {
            low = middle + 1;
        }
    }

    const int divisible_count =
        (low % a == 0) + (low % b == 0) + (low % c == 0);
    if (count_valid(low, ab, ac, bc, abc) == n && divisible_count == 2) {
        cout << low << '\n';
    } else {
        cout << -1 << '\n';
    }

    return 0;
}