# Pinyin Decoder Lab

[Hear the ticket example](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=ticket#demo) · [繁體中文](README.zh-Hant.md) · [Scoring and data](docs/method.md)

**How did “I want to buy a ticket” turn into “I want to sell it”?**

When a Mandarin learner says *biao* where they meant *piao*, a tutor needs to remember both sounds. I trained two recognizers for our Mandarin tutor. One spells out letters. The other listens for whole syllables. In this synthetic example, both put *biao* first. The letter model keeps *piao* in second place, while the syllable model ranks it fifth.

Try changing how many guesses reach the language model. Give it just two paths and it picks *piao*. Give it the full lists and it prefers *diao*. Without tones, **wo yao mai diao** can be read as 我要賣掉, “I want to sell it.”

[![The target piao is missing with one guess each. Two letter guesses and one syllable guess put it first. At two each it falls to second. With both full lists it falls to third.](docs/ticket.svg)](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=ticket&letters=2&syllables=1#decoder)

[Start with two letter paths and one syllable path](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=ticket&letters=2&syllables=1#decoder). Raise **Syllables** to 2 and watch which word wins. [Compare the Python outputs](https://fantasyxv.github.io/code/#pinyin).

## Reproduce the change

From a checkout, run Python 3.10 or newer. No downloads, API keys or third-party packages are needed to run the lab.

```sh
python -m pinyin_lab rank ticket --letters 2 --syllables 1
python -m pinyin_lab rank ticket --letters 2 --syllables 2
python -m pinyin_lab rank ticket --trace
```

Read the last syllable of **Context winner**. It changes from `piao` to `gao` to `diao`. The full lists contain seven distinct scored paths. The intended path ranks third at −37.564964, ahead of `biao` at −38.556790. Those numbers are summed log₂ language-model scores. The sound evidence stays in its own columns.

## Switch off one recognizer

```sh
python -m pinyin_lab rank mandarin --syllables 0
python -m pinyin_lab rank mandarin --letters 0
python -m pinyin_lab compare
```

[Listen to 中文](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=mandarin#demo). Only the syllable recognizer offers `zhong` here. The letter list alone can never recover that reading by reranking.

| Selected synthetic clip | First guess | Intended | Letter rank | Syllable rank | Full context winner |
| --- | --- | --- | ---: | ---: | --- |
| [我要買票](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=ticket#decoder) | biao | piao | 2 | 5 | diao |
| [我想學中文](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=mandarin#decoder) | zong | zhong | — | 2 | zhong |
| [我想吃飯](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=lunch#decoder) | fang | fan | — | 2 | fan |
| [我想看書](https://fantasyxv.github.io/projects/chinese-pronunciation-master/?phrase=reading#decoder) | su | shu | 2 | 2 | shu |

A dash means the complete reference sequence is absent from that list. Each row shows the syllable that changed. These four examples illustrate failure modes. They cannot estimate accuracy on learners.

## Look inside one decision

- [An extra g](https://fantasyxv.github.io/projects/chinese-pronunciation-master/#repair) appears on display frame 33 of another synthetic voice. Run `python -m pinyin_lab frames repair --through 33`. Then run `python -m pinyin_lab repair` to compare two single-letter edits, `yao` and `yang`.
- [The puff of air in piào](https://fantasyxv.github.io/projects/chinese-pronunciation-master/#aspiration) changes two predictions. Run `python -m pinyin_lab air`. Both switch from `piao` at 64 ms removed to `biao` at 72 ms. At 80 ms they disagree.
- `python -m pinyin_lab compare --csv` prints all 140 combinations of input limits across four clips. `--beam` on the `rank` command separately controls how many distinct prefixes survive each step.

## What I built

I led a team of three at National Taipei University, trained the speech recognizers and designed the original pinyin decoder for [Chinese Pronunciation Master](https://fantasyxv.github.io/projects/chinese-pronunciation-master/). Our team received a gold medal at the International Exhibition of Inventions of Geneva. This smaller Python project replays published predictions and recomputes the search so you can inspect one choice at a time. It includes no participant recordings, neural weights or training corpus. It cannot transcribe new speech.

Run `python -m unittest -v` to verify the results against exhaustive scoring, check every emission and test a case where a narrow beam loses the stronger answer.

[Search code](pinyin_lab/search.py) · [Archived candidates](pinyin_lab/data/candidates.json) · [Method and limits](docs/method.md) · [Kuan-Ting Lu](https://fantasyxv.github.io/)
