# Copyright 2026 emkay-voice
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""The chess board as it is, seen from your side: files and ranks written
along the edges, the pieces drawn as plain shapes (no font needed), the last
move marked from and to, a king in check ringed in red, and the pieces each
side has taken. One plain SVG - 800 x 500 lying, 480 x 960 standing."""
from xml.sax.saxutils import escape

from .engine import FILES, in_check, state

BG = "#12161c"
FONT = "font-family=\"DejaVu Sans, Arial, sans-serif\""
GOLD = "#ffd23f"
LIGHT, DARK = "#efdcb6", "#a8744a"

# each piece in a 100 x 100 box, standing on y = 90
SHAPES = {
    "p": '<circle cx="50" cy="32" r="13"/><path d="M34 80 Q37 54 50 45 Q63 54 66 80 Z"/>',
    "r": '<path d="M27 20 h11 v8 h7 v-8 h10 v8 h7 v-8 h11 v18 h-46 Z"/><rect x="32" y="38" width="36" height="42"/>',
    "b": '<circle cx="50" cy="19" r="6"/><path d="M36 80 Q31 56 50 27 Q69 56 64 80 Z"/>',
    "n": '<path d="M30 80 L70 80 L68 66 Q73 42 60 26 L57 14 L50 24 Q35 28 26 48 L33 56 L44 50 Q47 60 33 72 Z"/>',
    "q": '<circle cx="24" cy="30" r="6"/><circle cx="50" cy="20" r="6"/><circle cx="76" cy="30" r="6"/>'
         '<circle cx="37" cy="24" r="5"/><circle cx="63" cy="24" r="5"/>'
         '<path d="M32 80 L24 36 L39 56 L50 26 L61 56 L76 36 L68 80 Z"/>',
    "k": '<rect x="46" y="8" width="8" height="26"/><rect x="38" y="15" width="24" height="8"/>'
         '<path d="M33 80 Q27 52 42 38 L58 38 Q73 52 67 80 Z"/>',
}
BASE = '<rect x="24" y="78" width="52" height="12" rx="4"/>'
DETAIL = {  # a line in the other colour, so the shape reads
    "b": '<path d="M45 50 L57 40" fill="none" stroke-width="4"/>',
    "n": '<circle cx="50" cy="35" r="3.5" stroke="none"/>',
    "r": '<path d="M32 46 h36" fill="none" stroke-width="3"/>',
}


def piece(p, x, y, size):
    """A piece with its box's top left corner at x, y."""
    white = p.isupper()
    kind = p.lower()
    fill, line = ("#fbf7ee", "#2b2420") if white else ("#2b2420", "#e8dcc4")
    s = size / 100
    detail = DETAIL.get(kind, "").replace("<path", f'<path stroke="{line}"').replace("<circle", f'<circle fill="{line}"')
    return (f'<g transform="translate({x:.1f},{y:.1f}) scale({s:.3f})" fill="{fill}" stroke="{line}" '
            f'stroke-width="3.5" stroke-linejoin="round">{SHAPES[kind]}{BASE}{detail}</g>')


def board(g, x0, y0, size):
    cell = size / 8
    flip = g.get("you") == "b"

    def corner(sq):
        f, r = sq % 8, sq // 8
        col, row = (7 - f, r) if flip else (f, 7 - r)
        return x0 + col * cell, y0 + row * cell

    out = [f'<rect x="{x0 - 18}" y="{y0 - 18}" width="{size + 36}" height="{size + 36}" rx="10" fill="#3b2412"/>']
    for sq in range(64):
        x, y = corner(sq)
        fill = LIGHT if (sq % 8 + sq // 8) % 2 else DARK
        out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{fill}"/>')
    label = f'font-size="{max(11, cell * 0.22):.0f}" font-weight="bold" fill="#f3e2c7" text-anchor="middle" {FONT}'
    for i in range(8):
        f = 7 - i if flip else i
        x = x0 + (i + 0.5) * cell
        out.append(f'<text x="{x:.1f}" y="{y0 + size + 14:.1f}" {label}>{FILES[f]}</text>')
        rank = i + 1 if flip else 8 - i
        out.append(f'<text x="{x0 - 9:.1f}" y="{y0 + (i + 0.5) * cell + 5:.1f}" {label}>{rank}</text>')
    last = g.get("last")
    if last:
        for sq in (last["frm"], last["to"]):
            x, y = corner(sq)
            out.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" fill="{GOLD}" fill-opacity="0.38"/>')
        x, y = corner(last["to"])
        out.append(f'<rect x="{x + 2:.1f}" y="{y + 2:.1f}" width="{cell - 4:.1f}" height="{cell - 4:.1f}" fill="none" '
                   f'stroke="{GOLD}" stroke-width="3.5" rx="3"/>')
    st = state(g)
    if in_check(st):
        king = g["board"].find("K" if g["turn"] == "w" else "k")
        x, y = corner(king)
        out.append(f'<circle cx="{x + cell / 2:.1f}" cy="{y + cell / 2:.1f}" r="{cell * 0.47:.1f}" fill="#ff3b30" '
                   f'fill-opacity="0.45" stroke="#ff3b30" stroke-width="3"/>')
    for sq, p in enumerate(g["board"]):
        if p != ".":
            x, y = corner(sq)
            out.append(piece(p, x + cell * 0.06, y + cell * 0.02, cell * 0.88))
    return "".join(out)


ORDER = "qrbnp"


def _player(g, words, side, x, y, w, name):
    """A side's name, its pieces on the board, and what it has taken."""
    count = sum(1 for p in g["board"] if p != "." and (p.isupper() == (side == "w")))
    taken = sorted(g.get("taken", {}).get(side, ""), key=ORDER.index)
    king = "K" if side == "w" else "k"
    out = [piece(king, x - 4, y - 24, 40),
           f'<text x="{x + 42}" y="{y + 6}" font-size="24" font-weight="bold" fill="#e9edf5" {FONT}>{escape(name)}</text>',
           f'<text x="{x + w}" y="{y + 7}" text-anchor="end" font-size="30" font-weight="bold" fill="#e9edf5" {FONT}>{count}</text>']
    per_row = int(w // 22)
    for k, t in enumerate(taken):
        theirs = t.lower() if side == "w" else t.upper()
        out.append(piece(theirs, x + (k % per_row) * 22, y + 22 + (k // per_row) * 26, 26))
    return "".join(out)


def _banner(g, words, x, y, w):
    p = words.get("panel", {})
    if g.get("over"):
        text, colour = p.get(g["over"], ""), GOLD if g["over"] == "won" else "#e9edf5"
    elif in_check(state(g)):
        text, colour = p.get("check", ""), "#ff8a7a"
    else:
        text, colour = p.get("your_turn", ""), "#a9b7d0"
    return (f'<text x="{x + w / 2}" y="{y}" text-anchor="middle" font-size="26" font-weight="bold" fill="{colour}" '
            f'{FONT}>{escape(text)}</text>')


def compose(g, words, title="CHESS", portrait=False):
    p = words.get("panel", {})
    you, me = g.get("you", "w"), "b" if g.get("you", "w") == "w" else "w"
    head = (f'<text x="{{x}}" y="{{y}}" text-anchor="{{a}}" font-size="34" font-weight="bold" letter-spacing="4" '
            f'fill="{GOLD}" {FONT}>{escape(title.upper())}</text>')
    if portrait:
        W, H = 480, 960
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', head.format(x=W / 2, y=58, a="middle"),
                 _player(g, words, me, 34, 120, W - 68, p.get("emkay", "Emkay")),
                 board(g, 40, 230, W - 80),
                 _player(g, words, you, 34, 740, W - 68, p.get("you", "You")),
                 _banner(g, words, 0, 900, W), "</svg>"]
    else:
        W, H = 800, 500
        parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">',
                 f'<rect width="{W}" height="{H}" fill="{BG}"/>', board(g, 36, 22, 436),
                 head.format(x=516, y=64, a="start"),
                 _player(g, words, me, 520, 140, 258, p.get("emkay", "Emkay")),
                 _player(g, words, you, 520, 290, 258, p.get("you", "You")),
                 _banner(g, words, 520, 452, 258), "</svg>"]
    return "".join(parts)
