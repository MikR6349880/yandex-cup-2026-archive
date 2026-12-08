#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

const vector<uint32_t> TARGET = {
    0x0448, 0x0430, 0x0444, 0x0440, 0x0438, 0x0430, 0x043D
};
const int MAX_DISTANCE = 2;
const int INF = MAX_DISTANCE + 1;

vector<uint32_t> decodeUtf8(const string& text) {
    vector<uint32_t> codepoints;
    for (size_t i = 0; i < text.size();) {
        const unsigned char first = static_cast<unsigned char>(text[i]);
        uint32_t codepoint;
        size_t length;

        if (first < 0x80) {
            codepoint = first;
            length = 1;
        } else if ((first & 0xE0) == 0xC0 && i + 1 < text.size()) {
            codepoint = first & 0x1F;
            length = 2;
        } else if ((first & 0xF0) == 0xE0 && i + 2 < text.size()) {
            codepoint = first & 0x0F;
            length = 3;
        } else if ((first & 0xF8) == 0xF0 && i + 3 < text.size()) {
            codepoint = first & 0x07;
            length = 4;
        } else {
            codepoints.push_back(0xFFFD);
            ++i;
            continue;
        }

        bool valid = true;
        for (size_t j = 1; j < length; ++j) {
            const unsigned char next =
                static_cast<unsigned char>(text[i + j]);
            if ((next & 0xC0) != 0x80) {
                valid = false;
                break;
            }
            codepoint = (codepoint << 6) | (next & 0x3F);
        }
        if (!valid) {
            codepoints.push_back(0xFFFD);
            ++i;
            continue;
        }

        codepoints.push_back(codepoint);
        i += length;
    }
    return codepoints;
}

bool isRussianLetter(uint32_t codepoint) {
    return (codepoint >= 0x0430 && codepoint <= 0x044F) ||
           codepoint == 0x0451;
}

uint32_t normalizeCharacter(uint32_t codepoint) {
    if (codepoint >= 'A' && codepoint <= 'Z') {
        codepoint += 'a' - 'A';
    }
    if (codepoint >= 0x0410 && codepoint <= 0x042F) {
        codepoint += 0x20;
    } else if (codepoint == 0x0401) {
        codepoint = 0x0451;
    }

    switch (codepoint) {
        case 'a': return 0x0430;
        case 'b': return 0x0432;
        case 'c': return 0x0441;
        case 'e': return 0x0435;
        case 'h': return 0x043D;
        case 'i': return 0x0438;
        case 'k': return 0x043A;
        case 'm': return 0x043C;
        case 'o': return 0x043E;
        case 'p': return 0x0440;
        case 't': return 0x0442;
        case 'x': return 0x0445;
        case 'y': return 0x0443;
        case '0': return 0x043E;
        case '1': return 0x0438;
        case '2': return 0x0437;
        case '3': return 0x0437;
        case '4': return 0x0447;
        case '5': return 0x0441;
        case '6': return 0x0431;
        case '7': return 0x0442;
        case '8': return 0x0432;
        case '9': return 0x0434;
        default: return codepoint;
    }
}

bool isWordCharacter(uint32_t codepoint) {
    if ((codepoint >= 'a' && codepoint <= 'z') ||
        (codepoint >= 'A' && codepoint <= 'Z') ||
        (codepoint >= '0' && codepoint <= '9') ||
        isRussianLetter(codepoint) ||
        (codepoint >= 0x0410 && codepoint <= 0x042F) ||
        codepoint == 0x0401) {
        return true;
    }
    return false;
}

void normalizeText(const string& text, vector<uint32_t>& normalized,
                   vector<size_t>& positions, vector<uint32_t>& original) {
    original = decodeUtf8(text);
    normalized.clear();
    positions.clear();

    for (size_t i = 0; i < original.size(); ++i) {
        const uint32_t character = normalizeCharacter(original[i]);
        if (isRussianLetter(character)) {
            normalized.push_back(character);
            positions.push_back(i);
        }
    }
}

int levenshteinDistance(const vector<uint32_t>& left,
                        const vector<uint32_t>& right) {
    if (abs(static_cast<int>(left.size()) -
            static_cast<int>(right.size())) > MAX_DISTANCE) {
        return INF;
    }

    const size_t width = right.size();
    vector<int> previous(width + 1, INF);
    for (size_t j = 0; j <= min(static_cast<size_t>(MAX_DISTANCE), width);
         ++j) {
        previous[j] = static_cast<int>(j);
    }

    for (size_t i = 1; i <= left.size(); ++i) {
        vector<int> current(width + 1, INF);
        if (i <= static_cast<size_t>(MAX_DISTANCE)) {
            current[0] = static_cast<int>(i);
        }

        const size_t firstColumn =
            max(static_cast<size_t>(1),
                i > static_cast<size_t>(MAX_DISTANCE)
                    ? i - MAX_DISTANCE
                    : static_cast<size_t>(1));
        const size_t lastColumn = min(width, i + MAX_DISTANCE);
        int rowMinimum = INF;

        for (size_t j = firstColumn; j <= lastColumn; ++j) {
            current[j] = min(
                {current[j - 1] + 1, previous[j] + 1,
                 previous[j - 1] + (left[i - 1] != right[j - 1])});
            rowMinimum = min(rowMinimum, current[j]);
        }
        if (rowMinimum > MAX_DISTANCE) {
            return INF;
        }
        previous.swap(current);
    }
    return previous[width];
}

bool canMatchByCharacterCounts(const vector<uint32_t>& candidate) {
    array<int, 34> difference{};
    for (uint32_t character : TARGET) {
        ++difference[character - 0x0430];
    }
    for (uint32_t character : candidate) {
        --difference[character - 0x0430];
    }

    int totalDifference = 0;
    for (int count : difference) {
        totalDifference += std::abs(count);
    }
    return totalDifference <= 2 * MAX_DISTANCE;
}

bool isSuspicious(const string& text) {
    vector<uint32_t> normalized;
    vector<size_t> positions;
    vector<uint32_t> original;
    normalizeText(text, normalized, positions, original);

    for (size_t length = 5; length <= 9; ++length) {
        if (normalized.size() < length) {
            continue;
        }
        for (size_t start = 0; start + length <= normalized.size(); ++start) {
            const size_t sourceStart = positions[start];
            const size_t sourceEnd = positions[start + length - 1] + 1;
            if ((sourceStart > 0 && isWordCharacter(original[sourceStart - 1])) ||
                (sourceEnd < original.size() &&
                 isWordCharacter(original[sourceEnd]))) {
                continue;
            }

            vector<uint32_t> candidate(
                normalized.begin() + start,
                normalized.begin() + start + length);
            if (!canMatchByCharacterCounts(candidate)) {
                continue;
            }
            if (levenshteinDistance(TARGET, candidate) <= MAX_DISTANCE) {
                return true;
            }
        }
    }
    return false;
}

int main() {
    ios_base::sync_with_stdio(false);
    cin.tie(NULL);

    string line;
    int lineNumber = 0;
    while (getline(cin, line)) {
        ++lineNumber;
        if (isSuspicious(line)) {
            cout << lineNumber << '\n';
        }
    }
    return 0;
}
