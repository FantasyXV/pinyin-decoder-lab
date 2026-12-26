"""Read the small local archive. References are used only for reporting."""

import csv
import json
from decimal import Decimal
from pathlib import Path

from .search import Result, decode, edit_distance


DATA = Path(__file__).with_name("data")


def _read(filename: str) -> dict:
    return json.loads(
        (DATA / filename).read_text(encoding="utf-8"), parse_float=Decimal
    )


CASES = _read("candidates.json")
REPAIR = _read("repair.json")
EMISSIONS = _read("emissions.json")


def replay(
    key: str, letters: int = 5, syllables: int = 5, *, beam: int | None = None
) -> Result:
    """Limit each recognizer independently before merging their lists."""
    if not all(type(n) is int and 0 <= n <= 5 for n in (letters, syllables)):
        raise ValueError("Use 0 to 5 entries per recognizer")
    if not letters and not syllables:
        raise ValueError("At least one recognizer must be enabled")
    case = CASES[key]
    return decode(
        case["letters"][:letters],
        case["syllables"][:syllables],
        case["log2"],
        beam=beam,
    )


def references() -> dict[str, str]:
    return {key: value["pinyin"] for key, value in _read("references.json").items()}


def repairs() -> list[tuple[int, Decimal, str]]:
    """Order the two available repairs by distance, then full context score."""
    original = REPAIR["letters"].split()
    options = []
    for token, terms in REPAIR["edits"].items():
        text = " ".join([original[0], token, *original[2:]])
        options.append((edit_distance(original[1], token), sum(terms), text))
    return sorted(options, key=lambda row: (row[0], -row[1], row[2]))


def emissions(key: str, through: int | None = None) -> list[tuple[int, str, str]]:
    """Show events in a one-based frame display, keeping frame zero from the data."""
    clip = EMISSIONS[key]
    n = clip["frames"]
    if through is None:
        through = n
    if not 1 <= through <= n:
        raise ValueError(f"Choose a frame from 1 to {n}")
    events = []
    for stream in ("letters", "syllables"):
        text = REPAIR[stream] if key == "repair" else CASES[key][stream][0]
        units = list(text.replace(" ", "")) if stream == "letters" else text.split()
        for frame, unit in zip(clip[stream], units, strict=True):
            if frame < through:
                events.append((frame + 1, stream, unit))
    return sorted(events)


def aspiration() -> list[tuple[int, str, str]]:
    with (DATA / "aspiration.csv").open(encoding="utf-8", newline="") as source:
        return [
            (int(row["removed_ms"]), row["letters"], row["syllables"])
            for row in csv.DictReader(source)
        ]
