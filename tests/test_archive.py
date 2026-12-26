import csv
import subprocess
import sys
import unittest
from decimal import Decimal
from pathlib import Path
from xml.etree import ElementTree

from pinyin_lab.figure import diagram

from pinyin_lab.archive import CASES, EMISSIONS, REPAIR, aspiration, emissions, repairs


class RecordTests(unittest.TestCase):
    def test_ticket_diagram_is_current(self):
        expected = (Path(__file__).parents[1] / "docs" / "ticket.svg").read_text(
            encoding="utf-8"
        )
        self.assertEqual(diagram(), expected)
        text = list(ElementTree.fromstring(expected).itertext())
        for position in ("Absent", "1 of 2", "2 of 3", "3 of 7"):
            self.assertIn(position, text)

    def test_each_observed_trigram_has_a_single_score(self):
        scores, n, terms = {}, 0, 0
        for case in CASES.values():
            for text, values in case["log2"].items():
                self.assertIn(text, case["letters"] + case["syllables"])
                n += 1
                tokens = text.split()
                for i, term in enumerate(values):
                    unit = tuple(tokens[max(0, i - 2) : i + 1])
                    self.assertEqual(scores.setdefault(unit, term), term)
                    terms += 1
        self.assertEqual((n, terms), (18, 75))

    def test_second_voice_repair(self):
        self.assertEqual(REPAIR["letters"], "wo yaog mai piao")
        self.assertEqual(REPAIR["syllables"], "wo yao mai piao")
        self.assertEqual(
            repairs(),
            [
                (1, Decimal("-37.564964"), "wo yao mai piao"),
                (1, Decimal("-50.462764"), "wo yang mai piao"),
            ],
        )

    def test_reconstruct_first_readings_from_events(self):
        for key, data in EMISSIONS.items():
            events = emissions(key)
            self.assertEqual(events[0], (1, "letters", "w"))
            for stream in ("letters", "syllables"):
                rows = [
                    (frame, token) for frame, name, token in events if name == stream
                ]
                self.assertEqual([f - 1 for f, _ in rows], data[stream])
                self.assertEqual(data[stream], sorted(set(data[stream])))
                self.assertLessEqual(rows[-1][0], data["frames"])
                first = REPAIR[stream] if key == "repair" else CASES[key][stream][0]
                self.assertEqual("".join(t for _, t in rows), first.replace(" ", ""))

    def test_emission_clock(self):
        self.assertEqual(
            emissions("repair", 33), emissions("repair", 32) + [(33, "letters", "g")]
        )
        for at in [0, -1, 103]:
            with self.assertRaises(ValueError):
                emissions("ticket", at)

    def test_deliberate_edits(self):
        rows = aspiration()
        self.assertEqual([ms for ms, _, _ in rows], list(range(0, 89, 8)))
        self.assertEqual(
            [(letters, syllables) for _, letters, syllables in rows],
            [
                *(9 * [("piao", "piao")]),
                ("biao", "biao"),
                ("biao", "gao"),
                ("biao", "biao"),
            ],
        )


class Commands(unittest.TestCase):
    @staticmethod
    def run_cli(*args):
        return subprocess.run(
            [sys.executable, "-m", "pinyin_lab", *args],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_commands(self):
        for args, expected in [
            ([], "Four selected synthetic examples"),
            (["rank", "ticket", "--trace"], "-35.222603"),
            (["frames", "repair", "--through", "33"], "33   letters      g"),
            (["repair"], "-50.462764"),
            (["air"], "gao"),
        ]:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn(expected, result.stdout)

    def test_invalid_inputs_exit_with_a_useful_error(self):
        for args in [
            ["rank", "lunch", "--beam", "0"],
            ["frames", "repair", "--through", "999"],
        ]:
            result = self.run_cli(*args)
            self.assertEqual(result.returncode, 2)
            self.assertIn("error", result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_csv_report(self):
        result = self.run_cli("compare", "--csv")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = list(csv.DictReader(result.stdout.splitlines()))
        self.assertEqual(len(rows), 140)
        self.assertEqual(
            len({(r["case"], r["letter_limit"], r["syllable_limit"]) for r in rows}),
            140,
        )
        self.assertEqual({r["case"] for r in rows}, set(CASES))
