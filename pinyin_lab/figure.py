"""Regenerate the ticket diagram from the same ranking function as the CLI."""

from pathlib import Path
from xml.sax.saxutils import escape

from .archive import references, replay

INK = "#132336"
PAPER = "#fffaf0"
ACCENT = "#087461"
DIM = "#455968"
WARM = "#aa4117"


def diagram() -> str:
    rows = [(1, 1), (2, 1), (2, 2), (5, 5)]
    target = references()["ticket"]
    lines = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="450" viewBox="0 0 920 450"'
        ' role="img" aria-labelledby="title about">',
        '<title id="title">A ticket, four ways to choose the last syllable</title>',
        '<desc id="about">The two input limits count complete sequences. Context ranks piao first, then second, then third as more alternatives enter.</desc>',
        f'<rect width="920" height="450" rx="10" fill="{INK}"/>',
        f'<rect x="12" y="12" width="896" height="426" rx="7" fill="{PAPER}"/>',
        '<g font-family="Arial, sans-serif">',
        '<path d="M738 20V430" stroke-dasharray="4 6" stroke="#a49f91" stroke-width="1.5"/>',
        f'<path d="M722 12a16 16 0 0 0 32 0 M722 438a16 16 0 0 1 32 0" fill="{INK}"/>',
    ]

    def label(x, y, value, size, color=INK, bold=False, center=False):
        lines.append(
            f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
            f'font-weight="{700 if bold else 400}" text-anchor="{"middle" if center else "start"}">'
            f"{escape(str(value))}</text>"
        )

    label(43, 53, "MANDARIN    /    TWO RECOGNIZERS", 15, WARM, True)
    label(43, 98, "wo yao mai ...", 38, INK, True)
    label(310, 95, "I want to buy a ticket.", 23, DIM)
    label(824, 55, "TARGET", 15, ACCENT, True, True)
    label(824, 96, target.split()[-1], 35, ACCENT, True, True)
    for x, word in [
        (83, "Letters"),
        (195, "Syllables"),
        (345, "1st"),
        (493, "2nd"),
        (641, "3rd"),
    ]:
        label(x, 153, word, 18, WARM if word == "1st" else DIM, True, True)
    label(824, 153, "Target rank", 18, DIM, True, True)

    for i, (left, right) in enumerate(rows):
        ranked = replay("ticket", left, right).ranked
        y = 199 + i * 56
        lines.append(f'<path d="M44 {y - 32}H711 M760 {y - 32}H886" stroke="#c9c8be"/>')
        label(83, y + 4, left, 22, INK, True, True)
        label(195, y + 4, right, 22, INK, True, True)
        position = None
        for j, x in enumerate((345, 493, 641)):
            if j >= len(ranked):
                label(x, y + 4, "–", 20, DIM, False, True)
                continue
            path = ranked[j].pinyin
            hit = path == target
            if hit:
                position = j + 1
                lines.append(
                    f'<rect x="{x - 52}" y="{y - 23}" width="104" height="38" rx="4" fill="{ACCENT}"/>'
                )
            label(
                x,
                y + 4,
                path.split()[-1],
                22,
                PAPER if hit else INK if j == 0 else DIM,
                j == 0 or hit,
                True,
            )
        label(
            824,
            y + 4,
            f"{position} of {len(ranked)}" if position else "Absent",
            19,
            ACCENT if position else DIM,
            True,
            True,
        )
    label(
        44,
        415,
        "Input limits on the left. The middle shows up to three context choices.",
        17,
        DIM,
    )
    label(824, 415, "01   /   04", 16, WARM, True, True)
    lines.append("</g></svg>")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    dest = Path(__file__).resolve().parents[1] / "docs" / "ticket.svg"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(diagram(), encoding="utf-8", newline="\n")
