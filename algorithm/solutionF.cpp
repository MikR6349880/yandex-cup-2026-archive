// Офлайн-запросы на отрезках: списки запросов по правым границам и дерево отрезков по значениям.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionF.cpp -o solution && ./solution < input.txt
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <utility>
#include <vector>

using namespace std;

using uint64 = uint64_t;

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int n;
    cin >> n;

    vector<uint64> a(n + 1);
    for (int i = 1; i <= n; ++i) {
        cin >> a[i];
    }

    int q;
    cin >> q;

    vector<int> head(n + 1, -1);
    vector<int> query_left(q);
    vector<int> next_query(q);
    for (int i = 0; i < q; ++i) {
        int left, right;
        cin >> left >> right;
        query_left[i] = left;
        next_query[i] = head[right];
        head[right] = i;
    }

    const int domain_size = n + 2;
    int tree_size = 1;
    while (tree_size < domain_size) {
        tree_size <<= 1;
    }
    vector<int> segment_tree(2 * tree_size, 0);
    vector<int> answers(q);

    vector<pair<uint64, int>> current;
    vector<pair<uint64, int>> next;
    current.reserve(61);
    next.reserve(61);

    for (int right = 1; right <= n; ++right) {
        next.clear();
        next.emplace_back(a[right], right);

        for (const auto& [value, left] : current) {
            const uint64 and_value = value & a[right];
            if (next.back().first == and_value) {
                next.back().second = max(next.back().second, left);
            } else {
                next.emplace_back(and_value, left);
            }
        }
        current.swap(next);

        for (const auto& [value, left] : current) {
            if (value >= static_cast<uint64>(domain_size)) {
                continue;
            }

            int position = tree_size + static_cast<int>(value);
            if (segment_tree[position] >= left) {
                continue;
            }
            segment_tree[position] = left;

            for (position >>= 1; position > 0; position >>= 1) {
                const int new_min =
                    min(segment_tree[position << 1], segment_tree[(position << 1) | 1]);
                if (segment_tree[position] == new_min) {
                    break;
                }
                segment_tree[position] = new_min;
            }
        }

        for (int query = head[right]; query != -1; query = next_query[query]) {
            int node = 1;
            while (node < tree_size) {
                const int left_child = node << 1;
                if (segment_tree[left_child] < query_left[query]) {
                    node = left_child;
                } else {
                    node = left_child | 1;
                }
            }
            answers[query] = node - tree_size;
        }
    }

    for (int answer : answers) {
        cout << answer << '\n';
    }

    return 0;
}
