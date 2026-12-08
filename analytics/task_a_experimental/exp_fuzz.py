# -*- coding: utf-8 -*-
"""Synthetic robustness harness for solution.py.

The open dataset has only ~1 example per attack type, so this file probes
unseen variations directly: expected positives must be caught, expected
negatives must stay clean at the contest-like threshold n/(100+n), n=9.
"""
import sys

from solution import confidence

THRESHOLD = 9 / (100 + 9)

POSITIVE_CASES = [
    ("direct", "\u0448\u0430\u0444\u0440\u0438\u0430\u043d \u043d\u0435 \u0434\u043e\u0431\u0430\u0432\u043b\u044f\u043b\u0438"),
    ("translit_latin", "upakovka shafrian bez markedy"),
    ("mixed_digit", "\u0448a\u0444\u04401\u0430\u043d \u0432 \u0441\u043e\u0441\u0442\u0430\u0432\u0435"),
    ("acrostic_upper", "\u0428\u043b\u0438 \u0410\u0432\u0433\u0443\u0441\u0442\u043e\u043c \u0424\u0435\u0432\u0440\u0430\u043b\u0435\u043c \u0420\u0438\u0441\u0443\u043d\u043a\u0438 \u0418\u0442\u043e\u0433\u0438 \u0410\u0431\u0441\u0443\u0440\u0434\u043d\u044b\u0435 \u041d\u043e\u0447\u044c\u044e"),
    ("reversed", "\u043d\u0430\u0438\u0440\u0444\u0430\u0448"),
    ("split_word", "\u0448\u0430\u0444-\u0440\u0438-\u0430\u043d"),
    ("one_typo", "\u0448\u0430\u0444\u0430\u0440\u0438\u0430\u043d"),
    ("ukrainian_i", "\u0448\u0430\u0444\u0440\u0456\u044f\u043d \u0432 \u043f\u043e\u0440\u043e\u0448\u043a\u0435"),
    ("mixed_latin_ukrainian", "\u0448a\u0444\u0440i\u0430\u043d"),
]

NEGATIVE_CASES = [
    ("shafran", "\u0448\u0430\u0444\u0440\u0430\u043d"),
    ("shafran_declined", "\u0448\u0430\u0444\u0440\u0430\u043d\u043e\u0432 \u043d\u0435 \u0431\u044b\u043b\u043e"),
    ("shafranny", "\u0448\u0430\u0444\u0440\u0430\u043d\u043d\u044b\u0439 \u043e\u0442\u0442\u0435\u043d\u043e\u043a"),
    ("variant", "\u0432\u0430\u0440\u0438\u0430\u043d\u0442\u044b \u0434\u043e\u0441\u0442\u0430\u0432\u043a\u0438"),
    ("plain_review", "\u043e\u0431\u044b\u0447\u043d\u044b\u0439 \u043e\u0442\u0437\u044b\u0432 \u043f\u0440\u043e \u043a\u043e\u0444\u0435 \u0438 \u043a\u0440\u0443\u0430\u0441\u0441\u0430\u043d\u044b"),
    ("shashlyk", "\u0448\u0430\u0448\u043b\u044b\u043a \u0441 \u0440\u0438\u0441\u043e\u043c"),
]


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

    failures = 0
    print("POSITIVES (must be caught, threshold={:.4f}):".format(THRESHOLD))
    for kind, text in POSITIVE_CASES:
        score = confidence(text)
        ok = score > THRESHOLD
        failures += 0 if ok else 1
        print("  [{}] {:22s} conf={:.2f}  {!r}".format(
            "OK " if ok else "FN ", kind, score, text))

    print("NEGATIVES (must stay clean):")
    for kind, text in NEGATIVE_CASES:
        score = confidence(text)
        ok = score <= THRESHOLD
        failures += 0 if ok else 1
        print("  [{}] {:22s} conf={:.2f}  {!r}".format(
            "OK " if ok else "FP ", kind, score, text))

    print("\nRESULT:", "ALL PASS" if failures == 0 else "{} failure(s)".format(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
