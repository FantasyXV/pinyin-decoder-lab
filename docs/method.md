# What reaches the decoder?

[Try the examples](../README.md) · [繁體中文](../README.zh-Hant.md)

## A replay with two separate controls

Each input list holds up to five **complete sequences** in the order produced for one synthetic utterance. The letters have already been grouped into syllables. The separate syllable recognizer emits a token for a whole syllable.

1. `--letters L` and `--syllables S` select the first L and S rows. Zero turns off that input. A reference missing from both selected lists is unreachable.
2. Merge exact duplicate sequences. Retain the original one-based ranks. Keep paths with no saved context scores in `unscored`. Here those include `yaog` and `zon`.
3. Expand the remaining paths by one syllable at a time. Group shared prefixes before applying `--beam B`. With no beam limit every scored path survives.
4. Rank by descending sum of the conditional log₂ scores. Ties use alphabetical order. A sequence present in both lists enters the ranking once. An acoustic rank has no weight in the sum.

The [Python code](../pinyin_lab/search.py) examines only observed sequences. It never joins the first half of one hypothesis to the second half of another. This keeps every comparison within the available scores. My original report describes a broader search with up to seven choices per syllable and five retained paths. Here the first limit is on complete input sequences, and the optional beam operates over their prefixes. This distinction matters when trying to reproduce a result.

## One score by hand

For `wo yao mai piao` the model contributed these terms.

| Predicted syllable | Previous syllables | Conditional log₂ score |
| --- | --- | ---: |
| wo | start | −6.271470 |
| yao | wo | −7.518335 |
| mai | wo yao | −11.616409 |
| piao | yao mai | −12.158750 |
| **Total** | | **−37.564964** |

The score for `wo yao mai biao` is −38.556790. Under this language model, the first sequence is `2 ** 0.991826`, about 1.99 times as likely as the second. That ratio says nothing about a speaker’s pronunciation quality or the acoustic confidence of a recognizer. The comparison uses archived decimal values before display rounding. There is no extra end-of-sentence term.

The two-branch picture on the project page deliberately compares the first guess to the intended path. Asking each model for two guesses is a different experiment. On the ticket clip, that also admits `wo yao mai gao`. Its score of −37.225019 wins. With all seven scored alternatives, `wo yao mai diao` wins at −35.222603.

## Try your own tiny search

This example uses invented scores to demonstrate an early pruning error.

```python
from pinyin_lab import decode

letters = ["ni hao", "ni men"]
syllables = ["wo men"]
scores = {"ni hao": [-1, -8], "ni men": [-1, -6], "wo men": [-3, -1]}

for width in [1, 2]:
    result = decode(letters, syllables, scores, beam=width)
    print(result.steps, result.winner)
```

A beam of one keeps `ni`, which starts two bits ahead. Its strongest finish is `ni men` at −7. With two prefixes, `wo men` also survives and wins at −4. The public examples are short enough that retaining all prefixes is practical.

Use equal-length paths, one space between tokens and one finite, non-positive log₂ value per syllable. Every shared prefix must have the same terms. The input lists need no reference answer.

## What the files contain

All numeric inputs were selected from an earlier [public website snapshot](https://github.com/FantasyXV/fantasyxv.github.io/tree/67936d72282638bbba6480dbc62d62142b2e28f4/content). The recognizers ran on deliberately varied synthetic Mandarin. These are small demonstrations, separate from our evaluation with people.

| File | Contents | Source |
| --- | --- | --- |
| [Candidates](../pinyin_lab/data/candidates.json) | Four pairs of ranked lists. 18 scored paths with 75 saved terms. | [Recognizer outputs](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/recognition-runs.ts) and [additional paths](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/shortlist.ts) |
| [References](../pinyin_lab/data/references.json) | Intended pinyin and Chinese text for evaluation after ranking. | [Phrase descriptions](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/mandarin.ts) |
| [Emissions](../pinyin_lab/data/emissions.json) | Zero-based indices of nonblank emissions by each model. The CLI shows one-based frame numbers. | [CTC events](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/ctc.ts) |
| [Repair](../pinyin_lab/data/repair.json) | A second synthetic voice and the full scores for two one-edit repairs. | [Second voice](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/ctc.ts) |
| [Aspiration](../pinyin_lab/data/aspiration.csv) | Two decisions per edit, 0 to 88 ms removed in 8 ms steps. | [Trimmed inputs](https://github.com/FantasyXV/fantasyxv.github.io/blob/67936d72282638bbba6480dbc62d62142b2e28f4/content/recognition-runs.ts) |

A CTC emission marks when the model chose a symbol. Its timing can differ from the acoustic boundary. The extra `g` on display frame 33 comes from the separate repair clip. The two recorded fixes both cost one edit, so context breaks the tie. The aspiration sweep is one edited example. It cannot establish a universal threshold for Mandarin speakers.

## Verify

- `python -m unittest -v` runs the tests from the repository root.
- `python -m pinyin_lab compare --csv` reports 4 × (6 × 6 − 1) = 140 settings. Some yield identical paths because a list contains fewer than five entries. An empty reference rank means the target was absent.
- `python -m pinyin_lab.figure` regenerates the [ticket diagram](ticket.svg) from the four selected settings.
