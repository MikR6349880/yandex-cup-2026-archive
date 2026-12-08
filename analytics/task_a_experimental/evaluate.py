import argparse
import csv
import xml.etree.ElementTree as ET
from zipfile import ZipFile


_MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_DOC_REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def _column_index(cell_reference):
    letters = []
    for character in cell_reference:
        if character.isalpha():
            letters.append(character)
        else:
            break
    result = 0
    for character in letters:
        result = result * 26 + ord(character.upper()) - ord("A") + 1
    return result - 1


def load_xlsx_texts(path):
    with ZipFile(path) as workbook:
        shared_strings = []
        try:
            with workbook.open("xl/sharedStrings.xml") as source:
                for _, element in ET.iterparse(source, events=("end",)):
                    if element.tag == _MAIN_NS + "si":
                        shared_strings.append(
                            "".join(
                                text.text or ""
                                for text in element.iter(_MAIN_NS + "t")
                            )
                        )
                        element.clear()
        except KeyError:
            pass

        with workbook.open("xl/workbook.xml") as source:
            workbook_root = ET.parse(source).getroot()
        with workbook.open("xl/_rels/workbook.xml.rels") as source:
            relationships = ET.parse(source).getroot()

        relation_targets = {
            relation.attrib["Id"]: relation.attrib["Target"]
            for relation in relationships
        }
        sheet = workbook_root.find(".//" + _MAIN_NS + "sheet")
        if sheet is None:
            return []
        target = relation_targets[sheet.attrib[_DOC_REL_NS + "id"]]
        sheet_path = target.lstrip("/")
        if not sheet_path.startswith("xl/"):
            sheet_path = "xl/" + sheet_path

        rows = []
        with workbook.open(sheet_path) as source:
            for _, row_element in ET.iterparse(source, events=("end",)):
                if row_element.tag != _MAIN_NS + "row":
                    continue
                row_number = int(row_element.attrib.get("r", len(rows) + 1))
                values = {}
                for cell in row_element.findall(_MAIN_NS + "c"):
                    cell_type = cell.attrib.get("t")
                    value_element = cell.find(_MAIN_NS + "v")
                    value = value_element.text if value_element is not None else ""
                    if cell_type == "s" and value:
                        value = shared_strings[int(value)]
                    elif cell_type == "inlineStr":
                        value = "".join(
                            text.text or ""
                            for text in cell.iter(_MAIN_NS + "t")
                        )
                    values[_column_index(cell.attrib.get("r", ""))] = value
                rows.append((row_number, values.get(0, "")))
                row_element.clear()
        return rows


def evaluate(records, predictor, threshold=None):
    records = list(records)
    positive_count = sum(bool(record["label"]) for record in records)
    selected_threshold = (
        positive_count / (100 + positive_count)
        if threshold is None
        else threshold
    )
    tp = fp = fn = 0
    errors = []
    by_type = {}

    for record in records:
        prediction = predictor(record["text"])
        if isinstance(prediction, (int, float)):
            prediction = prediction > selected_threshold
        expected = bool(record["label"])
        kind = record.get("type", "untyped")
        counts = by_type.setdefault(
            kind, {"TP": 0, "FP": 0, "FN": 0, "TN": 0}
        )
        if prediction and expected:
            tp += 1
            counts["TP"] += 1
        elif prediction:
            fp += 1
            counts["FP"] += 1
            errors.append(("FP", record))
        elif expected:
            fn += 1
            counts["FN"] += 1
            errors.append(("FN", record))
        else:
            counts["TN"] += 1

    raw_score = 100 * tp / positive_count - fp if positive_count else 0.0
    normalized_score = min(5.0, max(0.0, raw_score) / 20.0)
    return {
        "n": positive_count,
        "threshold": selected_threshold,
        "TP": tp,
        "FP": fp,
        "FN": fn,
        "raw_score": raw_score,
        "normalized_score": normalized_score,
        "by_type": by_type,
        "errors": errors,
    }


def leave_one_type_out(records, predictor):
    positive_types = sorted(
        {
            record.get("type", "untyped")
            for record in records
            if record["label"]
        }
    )
    results = []
    for held_out_type in positive_types:
        training_positive_count = sum(
            bool(record["label"])
            and record.get("type", "untyped") != held_out_type
            for record in records
        )
        threshold = training_positive_count / (100 + training_positive_count)
        held_out_records = [
            record
            for record in records
            if record.get("type", "untyped") == held_out_type
        ]
        results.append(
            (
                held_out_type,
                evaluate(held_out_records, predictor, threshold),
            )
        )
    return results


def _read_annotations(path):
    with open(path, newline="", encoding="utf-8-sig") as source:
        return {
            int(row["row"]): {
                "label": int(row["label"]),
                "type": row["type"],
            }
            for row in csv.DictReader(source)
        }


def main():
    import sys

    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except (AttributeError, ValueError):
        pass

    parser = argparse.ArgumentParser()
    parser.add_argument("workbook")
    parser.add_argument("annotations")
    args = parser.parse_args()

    annotations = _read_annotations(args.annotations)
    records = []
    for row_number, text in load_xlsx_texts(args.workbook):
        annotation = annotations.get(row_number)
        if annotation is None:
            continue
        records.append(
            {
                "row": row_number,
                "text": text,
                "label": annotation["label"],
                "type": annotation["type"],
            }
        )

    from solution import confidence

    result = evaluate(records, confidence)
    print("Labeled rows:", len(records))
    print("Positive rows n:", result["n"])
    print(
        "Confidence threshold n/(100+n): {:.6f}".format(result["threshold"])
    )
    print(
        "TP={TP} FP={FP} FN={FN} raw_score={raw_score:.4f} "
        "normalized={normalized_score:.4f}/5".format(**result)
    )
    print("Per-type results:")
    for kind, counts in sorted(result["by_type"].items()):
        print(
            "{} TP={} FP={} FN={} TN={}".format(
                kind,
                counts["TP"],
                counts["FP"],
                counts["FN"],
                counts["TN"],
            )
        )
    print("Leave-one-attack-type-out threshold check (rules are not trained):")
    for kind, held_out in leave_one_type_out(records, confidence):
        print(
            "{} n={} threshold={:.6f} TP={} FP={} FN={}".format(
                kind,
                held_out["n"],
                held_out["threshold"],
                held_out["TP"],
                held_out["FP"],
                held_out["FN"],
            )
        )
    if result["errors"]:
        print("Errors:")
        for error, record in result["errors"]:
            print("{} row {}: {}".format(error, record["row"], record["text"]))
    else:
        print("Errors: none")


if __name__ == "__main__":
    main()
