// Ахо-Корасик по образцам плюс персистентное дерево отрезков для подсчётов на префиксах текста.
// Автор: MikR6349880. Yandex Cup 2026, пробный тур «Алгоритм» (чемпионат перенесён на 2027).
// Сборка: g++ -O2 -std=c++17 solutionG.cpp -o solution && ./solution < input.txt
#include <array>
#include <iostream>
#include <queue>
#include <string>
#include <utility>
#include <vector>

using namespace std;

struct AutomatonNode {
    array<int, 26> next{};
    int fail = 0;
    int version = 0;
    int terminal_head = -1;
};

struct PersistentNode {
    int left = 0;
    int right = 0;
    int sum = 0;
};

int update(vector<PersistentNode>& tree, int previous, int left, int right, int position) {
    const int current = static_cast<int>(tree.size());
    tree.push_back(tree[previous]);
    ++tree[current].sum;

    if (left != right) {
        const int middle = left + (right - left) / 2;
        if (position <= middle) {
            const int child = update(tree, tree[previous].left, left, middle, position);
            tree[current].left = child;
        } else {
            const int child = update(tree, tree[previous].right, middle + 1, right, position);
            tree[current].right = child;
        }
    }
    return current;
}

int range_sum(const vector<PersistentNode>& tree, int node, int left, int right,
              int query_left, int query_right) {
    if (node == 0 || query_left > right || query_right < left) {
        return 0;
    }
    if (query_left <= left && right <= query_right) {
        return tree[node].sum;
    }

    const int middle = left + (right - left) / 2;
    return range_sum(tree, tree[node].left, left, middle, query_left, query_right) +
           range_sum(tree, tree[node].right, middle + 1, right, query_left, query_right);
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    int n, q;
    cin >> n >> q;

    vector<AutomatonNode> automaton(1);
    vector<int> terminal_next(n, -1);

    for (int tribe = 0; tribe < n; ++tribe) {
        string word;
        cin >> word;

        int state = 0;
        for (char character : word) {
            const int letter = character - 'A';
            if (automaton[state].next[letter] == 0) {
                automaton[state].next[letter] = static_cast<int>(automaton.size());
                automaton.emplace_back();
            }
            state = automaton[state].next[letter];
        }
        terminal_next[tribe] = automaton[state].terminal_head;
        automaton[state].terminal_head = tribe;
    }

    vector<vector<int>> children(n);
    for (int i = 0; i < n - 1; ++i) {
        int parent, child;
        cin >> parent >> child;
        children[parent - 1].push_back(child - 1);
    }

    vector<int> tin(n), tout(n);
    vector<pair<int, bool>> dfs;
    dfs.reserve(2 * n);
    dfs.emplace_back(0, false);
    int timer = 0;
    while (!dfs.empty()) {
        const auto [tribe, exiting] = dfs.back();
        dfs.pop_back();
        if (exiting) {
            tout[tribe] = timer - 1;
            continue;
        }

        tin[tribe] = timer++;
        dfs.emplace_back(tribe, true);
        for (auto it = children[tribe].rbegin(); it != children[tribe].rend(); ++it) {
            dfs.emplace_back(*it, false);
        }
    }

    queue<int> pending;
    vector<int> bfs_order;
    bfs_order.reserve(automaton.size());
    bfs_order.push_back(0);

    for (int letter = 0; letter < 26; ++letter) {
        const int child = automaton[0].next[letter];
        if (child != 0) {
            pending.push(child);
            bfs_order.push_back(child);
        }
    }

    while (!pending.empty()) {
        const int state = pending.front();
        pending.pop();

        for (int letter = 0; letter < 26; ++letter) {
            const int child = automaton[state].next[letter];
            if (child != 0) {
                automaton[child].fail = automaton[automaton[state].fail].next[letter];
                pending.push(child);
                bfs_order.push_back(child);
            } else {
                automaton[state].next[letter] =
                    automaton[automaton[state].fail].next[letter];
            }
        }
    }

    vector<PersistentNode> persistent_tree(1);
    persistent_tree.reserve(1 + static_cast<size_t>(n) * 18);

    for (int state : bfs_order) {
        if (state != 0) {
            automaton[state].version = automaton[automaton[state].fail].version;
        }
        for (int tribe = automaton[state].terminal_head; tribe != -1;
             tribe = terminal_next[tribe]) {
            automaton[state].version =
                update(persistent_tree, automaton[state].version, 0, n - 1, tin[tribe]);
        }
    }

    for (int query = 0; query < q; ++query) {
        int tribe;
        string text;
        cin >> tribe >> text;
        --tribe;

        long long answer = 0;
        int state = 0;
        for (char character : text) {
            state = automaton[state].next[character - 'A'];
            answer += range_sum(persistent_tree, automaton[state].version, 0, n - 1,
                                tin[tribe], tout[tribe]);
        }
        cout << answer << '\n';
    }

    return 0;
}
