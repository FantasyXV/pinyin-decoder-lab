"""Search the union of observed sequences without access to the answer key."""

from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from typing import Mapping, Sequence

Score = str | int | float | Decimal


@dataclass(frozen=True)
class Candidate:
    pinyin: str
    letters: int | None
    syllables: int | None
    terms: tuple[Decimal, ...]

    @property
    def score(self) -> Decimal:
        return sum(self.terms, Decimal(0))


@dataclass(frozen=True)
class Result:
    ranked: tuple[Candidate, ...]
    unscored: tuple[str, ...]
    # Surviving prefixes, from the first syllable to the last.
    steps: tuple[tuple[str, ...], ...]

    @property
    def winner(self) -> str | None:
        return self.ranked[0].pinyin if self.ranked else None


def _positions(lines: Sequence[str]) -> dict[str, int]:
    if isinstance(lines, str):
        raise ValueError("Pass a list of sequences, even for one guess")
    positions: dict[str, int] = {}
    for i, text in enumerate(lines, start=1):
        positions.setdefault(text, i)
    return positions


def decode(
    letters: Sequence[str],
    syllables: Sequence[str],
    log2: Mapping[str, Sequence[Score]],
    *,
    beam: int | None = None,
) -> Result:
    """Rank observed, equal-length paths by summed conditional log2 scores.

    Input order gives each recognizer's original rank. Absence of a score is
    recorded separately. No fallback score, rank bonus or cross-splicing.
    A finite beam restricts the number of distinct prefixes at each step.
    """
    if beam is not None and (type(beam) is not int or beam < 1):
        raise ValueError("beam must be a positive integer")
    left, right = _positions(letters), _positions(syllables)
    pool: list[Candidate] = []
    missing: list[str] = []
    for text in left | right:
        if text not in log2:
            missing.append(text)
            continue
        try:
            terms = tuple(Decimal(str(v)) for v in log2[text])
        except InvalidOperation as exc:
            raise ValueError(f"Invalid log2 score for {text!r}") from exc
        if (
            not terms
            or len(terms) != len(text.split())
            or " ".join(text.split()) != text
        ):
            raise ValueError(
                f"Use one log2 score per space-separated syllable in {text!r}"
            )
        if pool and len(terms) != len(pool[0].terms):
            raise ValueError("Use the same syllable count for every path")
        if not all(v.is_finite() and v <= 0 for v in terms):
            raise ValueError("Expected finite, non-positive log2 probabilities")
        pool.append(Candidate(text, left.get(text), right.get(text), terms))

    steps = []
    if pool:
        for i in range(len(pool[0].terms)):
            # Paths sharing a prefix take up just one beam slot.
            edges: dict[str, tuple[Decimal, ...]] = {}
            groups: dict[str, list[Candidate]] = {}
            for item in pool:
                prefix = " ".join(item.pinyin.split()[: i + 1])
                terms = item.terms[: i + 1]
                if edges.setdefault(prefix, terms) != terms:
                    raise ValueError(f"Inconsistent prefix scores for {prefix!r}")
                groups.setdefault(prefix, []).append(item)
            kept = sorted(edges, key=lambda key: (-sum(edges[key]), key))[:beam]
            steps.append(tuple(kept))
            pool = [item for key in kept for item in groups[key]]
    return Result(tuple(pool), tuple(missing), tuple(steps))


def edit_distance(left: str, right: str) -> int:
    """Count unit-cost insertions, deletions and substitutions."""
    previous = list(range(len(right) + 1))
    for i, a in enumerate(left, 1):
        row = [i]
        for j, b in enumerate(right, 1):
            row.append(min(row[-1] + 1, previous[j] + 1, previous[j - 1] + (a != b)))
        previous = row
    return previous[-1]
