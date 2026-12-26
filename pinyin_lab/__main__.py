"""Command-line demonstrations for the archived pinyin lab."""

import argparse
import csv
import sys

from .archive import (
    CASES,
    EMISSIONS,
    REPAIR,
    aspiration,
    emissions,
    references,
    repairs,
    replay,
)


def rank(args: argparse.Namespace) -> None:
    result = replay(args.case, args.letters, args.syllables, beam=args.beam)
    print(
        f"{args.case} | up to {args.letters} from letters, {args.syllables} from syllables"
    )
    if args.trace:
        for depth, prefixes in enumerate(result.steps, start=1):
            print(f"Step {depth}  " + "  |  ".join(prefixes))
        print()
    print("  #   Letters  Syllables      Log2 sum   Pinyin")
    for i, item in enumerate(result.ranked, start=1):
        print(
            f"{i:3}   {item.letters or '-':>7}  {item.syllables or '-':>9}   "
            f"{item.score:11.6f}   {item.pinyin}"
        )
        if args.trace:
            print(
                "      "
                + "  ".join(
                    f"{token} {term:.6f}"
                    for token, term in zip(item.pinyin.split(), item.terms, strict=True)
                )
            )
    if result.unscored:
        print("No archived score for " + ", ".join(result.unscored))
    print("Context winner   ", result.winner or "none")
    print("Reference        ", references()[args.case])


def compare(as_csv: bool) -> None:
    """Use only rank limits for selection. Compare with references afterward."""
    if as_csv:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(
            [
                "case",
                "letter_limit",
                "syllable_limit",
                "distinct_scored",
                "winner",
                "reference",
                "reference_rank",
            ]
        )
    else:
        print("Four selected synthetic examples. The numbers limit each input list.")
        print("Case         L  S   Context winner           Reference rank")
    keybook = references()
    for key in CASES:
        for left in range(6):
            for right in range(6):
                if not left and not right:
                    continue
                if not as_csv and (left, right) not in {(1, 1), (2, 1), (2, 2), (5, 5)}:
                    continue
                result = replay(key, left, right)
                ref = keybook[key]
                position = next(
                    (i for i, c in enumerate(result.ranked, 1) if c.pinyin == ref), None
                )
                size = len(result.ranked)
                if as_csv:
                    writer.writerow(
                        [key, left, right, size, result.winner, ref, position]
                    )
                else:
                    where = f"{position} of {size}" if position else "absent"
                    print(
                        f"{key:10}  {left:2} {right:2}   {result.winner or '-':25}{where}"
                    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Replay two sets of pinyin candidates offline."
    )
    commands = parser.add_subparsers(dest="command")
    summary = commands.add_parser(
        "compare", help="vary both input lists across four clips"
    )
    summary.add_argument(
        "--csv", action="store_true", help="write all 140 settings to stdout"
    )
    run = commands.add_parser("rank", help="merge and score archived paths")
    run.add_argument("case", choices=CASES)
    for flag in ("letters", "syllables"):
        run.add_argument(
            "--" + flag,
            type=int,
            choices=range(6),
            default=5,
            help="0 turns this list off",
        )
    run.add_argument(
        "--beam", type=int, help="keep this many prefixes at each step (default all)"
    )
    run.add_argument(
        "--trace", action="store_true", help="show kept prefixes and per-token scores"
    )
    commands.add_parser(
        "repair", help="compare one-letter edits on another synthetic recording"
    )
    frames = commands.add_parser(
        "frames", help="replay the first reading, counting from frame 1"
    )
    frames.add_argument("case", choices=EMISSIONS)
    frames.add_argument("--through", type=int, help="include events up to this frame")
    commands.add_parser("air", help="compare 12 archived aspiration edits")
    args = parser.parse_args()
    try:
        if args.command == "rank":
            rank(args)
        elif args.command == "frames":
            print("Frame   Recognizer   Symbol")
            for frame, stream, token in emissions(args.case, args.through):
                print(f"{frame:5}   {stream:10}   {token}")
        elif args.command == "repair":
            print("Letters       ", REPAIR["letters"])
            print("Syllables     ", REPAIR["syllables"])
            print("Edits    Log2 sum   Candidate")
            for distance, score, text in repairs():
                print(f"{distance:5} {score:11.6f}   {text}")
        elif args.command == "air":
            print("Removed (ms)   Letters    Syllables")
            for ms, letters, syllables in aspiration():
                print(f"{ms:12}   {letters:8}   {syllables}")
        else:
            compare(args.command == "compare" and args.csv)
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
