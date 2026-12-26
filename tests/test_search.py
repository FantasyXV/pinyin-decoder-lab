import itertools
import unittest
from decimal import Decimal as D
from unittest.mock import patch

from pinyin_lab import decode, edit_distance
from pinyin_lab.archive import CASES, references, replay


class SearchTests(unittest.TestCase):
    def test_each_reference_has_two_archived_rank_columns(self):
        expected = {
            "ticket": (2, 5),
            "mandarin": (None, 2),
            "lunch": (None, 2),
            "reading": (2, 2),
        }
        for key, target in references().items():
            row = next(c for c in replay(key).ranked if c.pinyin == target)
            self.assertEqual((row.letters, row.syllables), expected[key])

    def test_letters_only_can_rescue_the_ticket(self):
        self.assertEqual(replay("ticket", 5, 0).winner, "wo yao mai piao")
        self.assertEqual(replay("ticket", 0, 5).winner, "wo yao mai diao")
        self.assertEqual(replay("mandarin", 5, 0).winner, "wo xiang xue zong wen")
        self.assertEqual(replay("mandarin", 0, 5).winner, "wo xiang xue zhong wen")

    def test_ticket_progression(self):
        for left, right, final in [
            (1, 1, "biao"),
            (2, 1, "piao"),
            (2, 2, "gao"),
            (5, 5, "diao"),
        ]:
            with self.subTest(left=left, right=right):
                self.assertEqual(
                    replay("ticket", left, right).winner, "wo yao mai " + final
                )

    def test_context_scores_are_not_rounded_before_ranking(self):
        reading = replay("reading").ranked
        self.assertEqual(
            [row.pinyin.split()[-1] for row in reading[:3]], ["shu", "shui", "zu"]
        )
        self.assertEqual(reading[1].score - reading[2].score, D("0.000499"))
        self.assertEqual(replay("ticket").ranked[0].score, D("-35.222603"))
        piao, biao = replay("ticket", 2, 1).ranked
        self.assertEqual(piao.score - biao.score, D("0.991826"))

    def test_scoreless_guesses_remain_visible(self):
        self.assertEqual(replay("ticket").unscored, ("wo yaog mai biao",))
        self.assertEqual(replay("mandarin").unscored, ("wo xiang xue zon wen",))
        result = decode(["wo"], [], {})
        self.assertIsNone(result.winner)
        self.assertEqual(result.unscored, ("wo",))

    def test_reference_is_not_read_by_the_decoder(self):
        with patch(
            "pinyin_lab.archive._read", side_effect=AssertionError("answer key")
        ):
            self.assertEqual(replay("lunch").winner, "wo xiang chi fan")

    def test_all_140_selections_against_direct_sums(self):
        checked = 0
        for key, case in CASES.items():
            for letters, syllables in itertools.product(range(6), repeat=2):
                if letters + syllables == 0:
                    continue
                result = replay(key, letters, syllables)
                # Independent exhaustive ordering without prefix expansion.
                seen = set(case["letters"][:letters] + case["syllables"][:syllables])
                available = seen.intersection(case["log2"])
                expected = sorted(available, key=lambda t: (-sum(case["log2"][t]), t))
                self.assertEqual([r.pinyin for r in result.ranked], expected)
                self.assertEqual(set(result.unscored), seen - available)
                for row in result.ranked:
                    for model, limit in (
                        ("letters", letters),
                        ("syllables", syllables),
                    ):
                        source = case[model][:limit]
                        rank = (
                            source.index(row.pinyin) + 1
                            if row.pinyin in source
                            else None
                        )
                        self.assertEqual(getattr(row, model), rank)
                self.assertEqual(replay(key, letters, syllables, beam=10), result)
                checked += 1
        self.assertEqual(checked, 140)

    def test_unobserved_combinations_do_not_appear(self):
        result = decode(
            ["ni hao"],
            ["wo men"],
            {"wo men": [-2, -3], "ni hao": [-3, -4], "wo hao": [-2, -1]},
        )
        self.assertEqual(result.winner, "wo men")
        self.assertEqual(len(result.ranked), 2)

    def test_beam_prunes_prefixes_before_the_best_finish(self):
        scores = {"ni hao": [-1, -8], "ni men": [-1, -6], "wo men": [-3, -1]}
        narrow = decode(list(scores), [], scores, beam=1)
        full = decode(list(scores), [], scores, beam=2)
        self.assertEqual(narrow.steps, (("ni",), ("ni men",)))
        self.assertEqual(full.steps, (("ni", "wo"), ("wo men", "ni men")))
        self.assertEqual(full.winner, "wo men")

    def test_duplicates_and_ties(self):
        tied = decode(["wo", "wo"], ["ni", "wo"], {"wo": [-1], "ni": [-1]})
        self.assertEqual(tied.winner, "ni")
        self.assertEqual(len(tied.ranked), 2)
        self.assertEqual((tied.ranked[1].letters, tied.ranked[1].syllables), (1, 2))

    def test_malformed_scores_and_prefixes(self):
        for scores in [
            {"ni": ["NaN"]},
            {"ni": ["-Infinity"]},
            {"ni": [1]},
            {"ni": []},
            {"ni hao": [-1]},
            {"ni  hao": [-1, -2]},
            {"ni hao": [-1, -2], "ni": [-1]},
            {"ni hao": [-1, -2], "ni men": [-2, -3]},
        ]:
            with self.subTest(scores=scores), self.assertRaises(ValueError):
                decode(list(scores), [], scores)

    def test_invalid_limits(self):
        with self.assertRaisesRegex(ValueError, "list"):
            decode("wo", [], {"wo": [-1]})
        with self.assertRaisesRegex(ValueError, "Invalid log2"):
            decode(["wo"], [], {"wo": ["oops"]})
        for letters, syllables in [(0, 0), (-1, 2), (5, 6), (1.5, 4)]:
            with self.assertRaises(ValueError):
                replay("ticket", letters, syllables)
        for beam in [-1, 0, 0.2, True]:
            with self.assertRaises(ValueError):
                replay("ticket", beam=beam)

    def test_distance(self):
        for a, b, d in [
            ("", "piao", 4),
            ("yaog", "yao", 1),
            ("yaog", "yang", 1),
            ("shu", "shu", 0),
            ("zhong", "song", 2),
        ]:
            self.assertEqual(edit_distance(a, b), d)
            self.assertEqual(edit_distance(b, a), d)
