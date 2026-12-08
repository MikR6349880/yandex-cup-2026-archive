from pathlib import Path
import pandas as pd


DATA_PATH = Path(__file__).resolve().parent / "data" / "open_dataset.xlsx"
TARGET = "шафриан"
MAX_EDIT_DISTANCE = 2
MIN_CANDIDATE_LENGTH = len(TARGET) - MAX_EDIT_DISTANCE
MAX_CANDIDATE_LENGTH = len(TARGET) + MAX_EDIT_DISTANCE

CONFUSABLES = str.maketrans(
    {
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
)


def normalize_text(text: object) -> str:
    return normalize_with_positions(text)[0]


def normalize_with_positions(text: object) -> tuple[str, list[int]]:
    if not isinstance(text, str):
        return "", []

    normalized_characters = []
    positions = []
    for position, character in enumerate(text):
        for translated_character in character.casefold().translate(CONFUSABLES):
            if "а" <= translated_character <= "я" or translated_character == "ё":
                normalized_characters.append(translated_character)
                positions.append(position)
    return "".join(normalized_characters), positions


def levenshtein_distance(left: str, right: str) -> int:
    previous_row = list(range(len(right) + 1))
    for left_index, left_char in enumerate(left, start=1):
        current_row = [left_index]
        for right_index, right_char in enumerate(right, start=1):
            current_row.append(
                min(
                    current_row[-1] + 1,
                    previous_row[right_index] + 1,
                    previous_row[right_index - 1] + (left_char != right_char),
                )
            )
        previous_row = current_row
    return previous_row[-1]


def find_closest_match(text: object) -> tuple[str, int] | None:
    source_text = text if isinstance(text, str) else ""
    normalized_text, positions = normalize_with_positions(source_text)
    closest: tuple[str, int] | None = None
    for length in range(MIN_CANDIDATE_LENGTH, MAX_CANDIDATE_LENGTH + 1):
        for start in range(len(normalized_text) - length + 1):
            source_start = positions[start]
            source_end = positions[start + length - 1] + 1
            if (
                (source_start > 0 and source_text[source_start - 1].isalnum())
                or (source_end < len(source_text) and source_text[source_end].isalnum())
            ):
                continue

            candidate = normalized_text[start : start + length]
            distance = levenshtein_distance(TARGET, candidate)
            if distance <= MAX_EDIT_DISTANCE and (
                closest is None or distance < closest[1]
            ):
                closest = (candidate, distance)
                if distance == 0:
                    return closest
    return closest


def main() -> None:
    if not DATA_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    dataframe = pd.read_excel(DATA_PATH, header=None, engine="openpyxl")
    if dataframe.shape[1] < 2:
        raise ValueError(
            f"Expected at least 2 columns (text and row number), "
            f"found {dataframe.shape[1]}"
        )

    matches = []
    for text, row_number in dataframe.iloc[:, :2].itertuples(index=False, name=None):
        match = find_closest_match(text)
        if match is not None:
            candidate, distance = match
            matches.append((row_number, distance, candidate, text))

    print(f"Suspicious rows found: {len(matches)}")
    for row_number, distance, candidate, text in matches:
        print(
            f"\nRow {row_number} (edit distance {distance}; "
            f"normalized match: {candidate}):\n{text}"
        )


if __name__ == "__main__":
    main()
