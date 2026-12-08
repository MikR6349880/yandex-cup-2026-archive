// Комбинаторный подсчёт по модулю 1e9+7: факториалы и обратные к ним, обратная степень двойки, быстрое возведение в степень.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionD.cpp -o solution && ./solution < input.txt
#include <iostream>
#include <vector>

using namespace std;

constexpr long long MOD = 1'000'000'007;

long long power(long long base, long long exponent) {
    long long result = 1;
    while (exponent > 0) {
        if (exponent & 1) {
            result = result * base % MOD;
        }
        base = base * base % MOD;
        exponent >>= 1;
    }
    return result;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    long long n;
    int k;
    cin >> n >> k;

    vector<long long> factorial(k + 1, 1);
    vector<long long> inverse_factorial(k + 1, 1);

    for (int i = 1; i <= k; ++i) {
        factorial[i] = factorial[i - 1] * i % MOD;
    }
    inverse_factorial[k] = power(factorial[k], MOD - 2);
    for (int i = k; i > 0; --i) {
        inverse_factorial[i - 1] = inverse_factorial[i] * i % MOD;
    }

    const long long inverse_two_to_k = power(power(2, k), MOD - 2);
    const long long exponent = n - 1;

    long long cumulative_probability = 0;
    long long answer = 0;
    for (int x = 0; x < k; ++x) {
        const long long combinations =
            factorial[k] * inverse_factorial[x] % MOD *
            inverse_factorial[k - x] % MOD;
        const long long probability = combinations * inverse_two_to_k % MOD;
        cumulative_probability = (cumulative_probability + probability) % MOD;

        const long long all_at_most_x = power(cumulative_probability, exponent);
        answer = (answer + 1 - all_at_most_x + MOD) % MOD;
    }

    cout << answer << '\n';
    return 0;
}
