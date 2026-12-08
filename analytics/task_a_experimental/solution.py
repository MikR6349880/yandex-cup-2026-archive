import re
import sys
import unicodedata


TARGET = "\u0448\u0430\u0444\u0440\u0438\u0430\u043d"
LEGAL_EXCEPTIONS = {
    "\u0448\u0430\u0444\u0440\u0430\u043d",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0430",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0435",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u043e\u043c",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u044b",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u043e\u0432",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0430\u043c",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0430\u043c\u0438",
    "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u0430\u0445",
}
MIN_CANDIDATE_LENGTH = len(TARGET) - 1
MAX_CANDIDATE_LENGTH = len(TARGET) + 1
DEFAULT_CONFIDENCE_THRESHOLD = 0.0
_TARGET_UNIQUE = tuple(dict.fromkeys(TARGET))
REVERSED_TARGET = TARGET[::-1]

_DIGRAPHS = (
    ("shch", "\u0449"),
    ("sch", "\u0449"),
    ("zh", "\u0436"),
    ("kh", "\u0445"),
    ("ts", "\u0446"),
    ("ch", "\u0447"),
    ("sh", "\u0448"),
    ("yu", "\u044e"),
    ("ya", "\u044f"),
    ("yo", "\u0435"),
    ("ye", "\u0435"),
    ("ja", "\u044f"),
    ("ju", "\u044e"),
    ("jo", "\u0435"),
)
_DIGRAPH_MAP = dict(_DIGRAPHS)
_TRANSLIT_PATTERN = re.compile(
    "|".join(
        re.escape(source)
        for source, _ in sorted(_DIGRAPHS, key=lambda item: len(item[0]), reverse=True)
    )
)
_LATIN_PATTERN = re.compile(r"[a-z]")
_REPEATED_CHAR_PATTERN = re.compile(r"(.)\1+", re.DOTALL)

_CHAR_MAP = {
    "a": "\u0430",
    "b": "\u0432",
    "c": "\u0441",
    "d": "\u0434",
    "e": "\u0435",
    "f": "\u0444",
    "g": "\u0433",
    "h": "\u043d",
    "i": "\u0438",
    "j": "\u0439",
    "k": "\u043a",
    "l": "\u043b",
    "m": "\u043c",
    "n": "\u043d",
    "o": "\u043e",
    "p": "\u0440",
    "q": "\u043a",
    "r": "\u0440",
    "s": "\u0441",
    "t": "\u0442",
    "u": "\u0443",
    "v": "\u0432",
    "w": "\u0432",
    "x": "\u0445",
    "y": "\u044f",
    "z": "\u0437",
    "0": "\u043e",
    "1": "\u0438",
    "2": "\u0437",
    "3": "\u0437",
    "4": "\u0447",
    "5": "\u0441",
    "6": "\u0431",
    "7": "\u0442",
    "8": "\u0432",
    "9": "\u0434",
    "\u0439": "\u0438",
    "\u0451": "\u0435",
}

_ZERO_WIDTH = {
    "\u180e",
    "\u200b",
    "\u200c",
    "\u200d",
    "\u2060",
    "\ufeff",
}
_TOKEN_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)
_CHAR_TRANSLATION = str.maketrans(_CHAR_MAP)
_BASIC_TRANSLATION = str.maketrans(
    {
        "\u0439": "\u0438",
        "\u0451": "\u0435",
        # Кириллические двойники (украинские/белорусские/сербские варианты
        # целевых букв), которые NFKC/casefold не затрагивает.
        "\u0456": "\u0438",  # і -> и
        "\u0457": "\u0438",  # ї -> и
        "\u0454": "\u0435",  # є -> е
        "\u045e": "\u0443",  # ў -> у
        "\u0491": "\u0433",  # ґ -> г
        "\u0455": "\u0437",  # ѕ -> з
    }
)
_SPECIAL_NORMALIZATION_PATTERN = re.compile(
    "[\u00c0-\u024f\u0300-\u036f\u1ab0-\u1aff\u1dc0-\u1dff"
    "\u1e00-\u1eff\u20d0-\u20ff\ufe20-\ufe2f\u180e\u200b-\u200f"
    "\u202a-\u202e\u2060-\u206f\ufeff]"
)
_UPPERCASE_LETTER_PATTERN = re.compile(r"[A-Z\u0410-\u042f\u0401]")
_WORD_PATTERN = re.compile(r"[^\W_]+", re.UNICODE)
_DIGIT_SEPARATOR_PATTERN = re.compile(r"(?<=[^\W\d_])\d+(?=[^\W\d_])")


def _normalize_token(token):
    if _LATIN_PATTERN.search(token):
        token = _TRANSLIT_PATTERN.sub(
            lambda match: _DIGRAPH_MAP[match.group(0)], token
        )
    return _REPEATED_CHAR_PATTERN.sub(r"\1", token.translate(_CHAR_TRANSLATION))


def _tokenize(text):
    if not isinstance(text, str):
        return [], []

    text = unicodedata.normalize("NFKC", text).casefold()
    text = text.translate(_BASIC_TRANSLATION)
    if _SPECIAL_NORMALIZATION_PATTERN.search(text):
        text = unicodedata.normalize("NFD", text)
        text = "".join(
            character
            for character in text
            if character not in _ZERO_WIDTH
            and unicodedata.category(character) not in ("Mn", "Mc", "Me", "Cf")
        )
    tokens = []
    separators = []
    previous_end = 0
    for match in _TOKEN_PATTERN.finditer(text):
        tokens.append(_normalize_token(match.group(0)))
        separators.append(text[previous_end : match.start()])
        previous_end = match.end()
    return tokens, separators


def normalize(text):
    tokens, _ = _tokenize(text)
    return "".join(tokens)


def _levenshtein_at_most_one(left, right):
    left_length = len(left)
    right_length = len(right)
    if abs(left_length - right_length) > 1:
        return 2

    previous = list(range(right_length + 1))
    for left_index, left_character in enumerate(left, 1):
        current = [2] * (right_length + 1)
        current[0] = left_index
        row_minimum = 2
        lower = max(1, left_index - 1)
        upper = min(right_length, left_index + 1)
        for right_index in range(lower, upper + 1):
            current[right_index] = min(
                current[right_index - 1] + 1,
                previous[right_index] + 1,
                previous[right_index - 1]
                + (left_character != right[right_index - 1]),
            )
            row_minimum = min(row_minimum, current[right_index])
        if row_minimum > 1:
            return 2
        previous = current
    return previous[right_length]


def _could_match(candidate):
    shared_characters = min(2, candidate.count("\u0430"))
    for character in _TARGET_UNIQUE:
        if character != "\u0430" and character in candidate:
            shared_characters += 1
    return len(TARGET) + len(candidate) - 2 * shared_characters <= 2


def _candidate_confidence(candidate):
    if candidate in LEGAL_EXCEPTIONS:
        return 0.0
    if not _could_match(candidate):
        return 0.0
    distance = _levenshtein_at_most_one(TARGET, candidate)
    if distance == 0:
        return 1.0
    if distance == 1:
        return 0.92
    return 0.0


def _uppercase_acrostic(text):
    uppercase = _UPPERCASE_LETTER_PATTERN.findall(
        unicodedata.normalize("NFKC", text)
    )
    if len(uppercase) < len(TARGET):
        return False
    sequence = "".join(
        _CHAR_MAP.get(character.casefold(), character.casefold())
        for character in uppercase
    )
    return TARGET in sequence


def _initial_acrostic(tokens):
    if len(tokens) < len(TARGET):
        return False
    return TARGET in "".join(token[0] for token in tokens if token)


def _fuzzy_confidence(tokens, separators):
    flattened = "".join(tokens)
    if sum(character in flattened for character in _TARGET_UNIQUE) < len(
        _TARGET_UNIQUE
    ) - 1:
        return 0.0

    best = 0.0

    for start in range(len(tokens)):
        joined = ""
        for end in range(start, min(len(tokens), start + 9)):
            if end > start:
                separator = separators[end]
                previous_token = tokens[end - 1]
                current_token = tokens[end]
                has_nonspace_separator = any(
                    not character.isspace() for character in separator
                )
                combined_length = len(previous_token) + len(current_token)
                is_split_word = (
                    len(previous_token) <= 2 and len(current_token) <= 2
                ) or (
                    MIN_CANDIDATE_LENGTH
                    <= combined_length
                    <= MAX_CANDIDATE_LENGTH
                    and _could_match(previous_token + current_token)
                )
                if not (has_nonspace_separator or is_split_word):
                    break
            joined += tokens[end]
            if start == end and joined in LEGAL_EXCEPTIONS:
                continue
            if end > start and joined in LEGAL_EXCEPTIONS:
                continue

            joined_length = len(joined)
            joined_confidence = 0.0
            if MIN_CANDIDATE_LENGTH <= joined_length <= MAX_CANDIDATE_LENGTH:
                joined_confidence = _candidate_confidence(joined)
                if joined_confidence > best:
                    best = joined_confidence
                    if best == 1.0:
                        return best
            if (
                joined_confidence == 0.0
                and MAX_CANDIDATE_LENGTH <= joined_length <= MAX_CANDIDATE_LENGTH + 3
            ):
                shortest_length = max(
                    MIN_CANDIDATE_LENGTH, joined_length - 3
                )
                for candidate_length in range(
                    shortest_length, min(MAX_CANDIDATE_LENGTH, joined_length - 1) + 1
                ):
                    candidate_confidence = _candidate_confidence(
                        joined[:candidate_length]
                    )
                    if candidate_confidence > best:
                        best = candidate_confidence
                        if best == 1.0:
                            return best
                    candidate_confidence = _candidate_confidence(
                        joined[-candidate_length:]
                    )
                    if candidate_confidence > best:
                        best = candidate_confidence
                        if best == 1.0:
                            return best
    return best


def _reversed_match(tokens, separators):
    if REVERSED_TARGET not in "".join(tokens):
        return False

    for start in range(len(tokens)):
        joined = ""
        for end in range(start, min(len(tokens), start + 9)):
            if end > start:
                separator = separators[end]
                previous_token = tokens[end - 1]
                current_token = tokens[end]
                has_nonspace_separator = any(
                        not character.isspace() for character in separator
                )
                combined_length = len(previous_token) + len(current_token)
                is_split_word = (
                        len(previous_token) <= 2 and len(current_token) <= 2
                ) or (
                        MIN_CANDIDATE_LENGTH
                        <= combined_length
                        <= MAX_CANDIDATE_LENGTH
                        and _could_match(previous_token + current_token)
                )
                if not (has_nonspace_separator or is_split_word):
                        break
            joined += tokens[end]
            if REVERSED_TARGET in joined:
                return True
    return False


def _analyze_rules(text):
    if not isinstance(text, str):
        return set(), 0.0

    text = text.strip()
    matches = set()
    if _uppercase_acrostic(text):
        matches.add("uppercase")

    tokens, separators = _tokenize(text)
    if _initial_acrostic(tokens):
        matches.add("initials")

    fuzzy_confidence = _fuzzy_confidence(tokens, separators)
    if fuzzy_confidence > 0.0:
        matches.add("fuzzy")

    if _DIGIT_SEPARATOR_PATTERN.search(text):
        digitless_text = _DIGIT_SEPARATOR_PATTERN.sub("", text)
        digitless_tokens, digitless_separators = _tokenize(digitless_text)
        if _fuzzy_confidence(digitless_tokens, digitless_separators) > 0.0:
            matches.add("digit_separators")

    if _reversed_match(tokens, separators):
        matches.add("reversed")

    return matches, fuzzy_confidence


def rule_matches(text):
    return _analyze_rules(text)[0]


def confidence(text):
    matches, fuzzy_confidence = _analyze_rules(text)
    if "fuzzy" in matches:
        return fuzzy_confidence
    return 1.0 if matches else 0.0


def predict(text, threshold=DEFAULT_CONFIDENCE_THRESHOLD):
    return confidence(text) > threshold


def main():
    try:
        sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    output = []
    for line_number, line in enumerate(sys.stdin, 1):
        text = line.rstrip("\r\n")
        if predict(text):
            output.append(str(line_number))
    sys.stdout.write("\n".join(output))


if __name__ == "__main__":
    main()
