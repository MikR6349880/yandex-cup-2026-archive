# Задача A: поиск замаскированного слова «шафриан» в тексте: карта латиница→кириллица (confusables), расстояние Левенштейна ≤ 2, фильтр по длине.
# Автор: MikR6349880. Yandex Cup 2026, пробный тур «Аналитика» (чемпионат перенесён на 2027).
# Запуск: python3 solution.py < input.txt
import re
import sys


TARGET = "шафриан"
MAX_EDIT_DISTANCE = 2
MIN_WORD_LENGTH = len(TARGET) - MAX_EDIT_DISTANCE
MAX_WORD_LENGTH = len(TARGET) + MAX_EDIT_DISTANCE
RUSSIAN_ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
WORD_PATTERN = re.compile(r"[а-яё]+")

_CONFUSABLE_MAP = {
    "a": "а",
    "b": "в",
    "c": "с",
    "e": "е",
    "h": "н",
    "i": "и",
    "k": "к",
    "m": "м",
    "o": "о",
    "p": "р",
    "t": "т",
    "x": "х",
    "y": "у",
    "0": "о",
    "1": "и",
    "2": "з",
    "3": "з",
    "4": "ч",
    "5": "с",
    "6": "б",
    "7": "т",
    "8": "в",
    "9": "д",
}
CONFUSABLES = str.maketrans(
    _CONFUSABLE_MAP
    | {
        source.upper(): target
        for source, target in _CONFUSABLE_MAP.items()
        if source.isalpha()
    }
    | {chr(codepoint): chr(codepoint + 32) for codepoint in range(0x0410, 0x0430)}
    | {"Ё": "ё"}
)


def generate_mutations(word):
    word_length = len(word)

    for index in range(word_length):
        yield word[:index] + word[index + 1 :]

        prefix = word[:index]
        suffix = word[index + 1 :]
        for character in RUSSIAN_ALPHABET:
            if character != word[index]:
                yield prefix + character + suffix

    for index in range(word_length + 1):
        prefix = word[:index]
        suffix = word[index:]
        for character in RUSSIAN_ALPHABET:
            yield prefix + character + suffix


def generate_variants():
    variants = {TARGET}
    frontier = {TARGET}

    for _ in range(MAX_EDIT_DISTANCE):
        next_frontier = set()
        for word in frontier:
            for mutation in generate_mutations(word):
                if (
                    MIN_WORD_LENGTH <= len(mutation) <= MAX_WORD_LENGTH
                    and mutation not in variants
                ):
                    next_frontier.add(mutation)
        variants.update(next_frontier)
        frontier = next_frontier

    return variants


VARIANTS = generate_variants()


def main():
    matches = []
    for line_number, line in enumerate(sys.stdin.read().splitlines(), start=1):
        translated = line.translate(CONFUSABLES)
        if any(
            word in VARIANTS
            for word in WORD_PATTERN.findall(translated)
            if MIN_WORD_LENGTH <= len(word) <= MAX_WORD_LENGTH
        ):
            matches.append(str(line_number))

    sys.stdout.write("\n".join(matches))


if __name__ == "__main__":
    main()
