"""Chess: the rules, Emkay's play and the game by voice. Plain Python, no OVOS.

The board is a string of 64 characters, a1 first and h8 last: "PNBRQK" are
white's pieces, "pnbrqk" black's and "." an empty square. A move is a tuple
(from, to, promotion) of square indexes and "" or "q", "r", "b", "n"."""
import random
import re
import time

FILES = "abcdefgh"
START = "RNBQKBNR" + "P" * 8 + "." * 32 + "p" * 8 + "rnbqkbnr"
VALUE = {"p": 100, "n": 320, "b": 330, "r": 500, "q": 900, "k": 0}
MATE = 100000
LEVELS = {"easy": (1, 0.6), "normal": (3, 2.0), "hard": (5, 4.0)}


def name(i):
    return FILES[i % 8] + str(i // 8 + 1)


def index(square):
    return FILES.index(square[0]) + 8 * (int(square[1]) - 1)


def color(p):
    return None if p == "." else ("w" if p.isupper() else "b")


def other(side):
    return "b" if side == "w" else "w"


def _step(sq, df, dr):
    f, r = sq % 8 + df, sq // 8 + dr
    return f + 8 * r if 0 <= f < 8 and 0 <= r < 8 else None


def _ray(sq, df, dr):
    out, s = [], _step(sq, df, dr)
    while s is not None:
        out.append(s)
        s = _step(s, df, dr)
    return out


KNIGHT = [[t for d in ((1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2))
           if (t := _step(s, *d)) is not None] for s in range(64)]
KING = [[t for d in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1))
         if (t := _step(s, *d)) is not None] for s in range(64)]
ROOK_RAYS = [[_ray(s, *d) for d in ((1, 0), (-1, 0), (0, 1), (0, -1))] for s in range(64)]
BISHOP_RAYS = [[_ray(s, *d) for d in ((1, 1), (1, -1), (-1, 1), (-1, -1))] for s in range(64)]
CASTLE_RIGHTS = {4: "KQ", 0: "Q", 7: "K", 60: "kq", 56: "q", 63: "k"}
ROOK_JUMP = {6: (7, 5), 2: (0, 3), 62: (63, 61), 58: (56, 59)}


def start_state():
    return {"board": START, "turn": "w", "castle": "KQkq", "ep": -1, "half": 0}


def from_fen(fen):
    parts = fen.split()
    rows = []
    for row in parts[0].split("/"):
        rows.append("".join("." * int(c) if c.isdigit() else c for c in row))
    board = "".join(reversed(rows))
    return {"board": board, "turn": parts[1], "castle": "" if parts[2] == "-" else parts[2],
            "ep": -1 if parts[3] == "-" else index(parts[3]), "half": int(parts[4]) if len(parts) > 4 else 0}


def key(st):
    return f"{st['board']} {st['turn']} {st['castle']} {st['ep']}"


def attacked(board, sq, by):
    """Is the square attacked by a piece of side `by`?"""
    up = by == "w"
    pawn, knight, king = ("P", "N", "K") if up else ("p", "n", "k")
    rq, bq = ("R", "Q") if up else ("r", "q"), ("B", "Q") if up else ("b", "q")
    for df in (-1, 1):
        s = _step(sq, df, -1 if up else 1)
        if s is not None and board[s] == pawn:
            return True
    if any(board[t] == knight for t in KNIGHT[sq]) or any(board[t] == king for t in KING[sq]):
        return True
    for rays, hit in ((ROOK_RAYS[sq], rq), (BISHOP_RAYS[sq], bq)):
        for ray in rays:
            for t in ray:
                p = board[t]
                if p != ".":
                    if p in hit:
                        return True
                    break
    return False


def in_check(st, side=None):
    side = side or st["turn"]
    king = st["board"].find("K" if side == "w" else "k")
    return king >= 0 and attacked(st["board"], king, other(side))


def pseudo(st, captures=False):
    """Every move that follows the pieces' rules, before looking at the king."""
    b, side = st["board"], st["turn"]
    opp = other(side)
    out = []
    for sq, p in enumerate(b):
        if p == "." or color(p) != side:
            continue
        kind = p.lower()
        if kind == "p":
            up = 1 if side == "w" else -1
            last = 7 if side == "w" else 0
            promos = ("q", "r", "b", "n")
            one = sq + 8 * up
            if not captures or one // 8 == last:
                if 0 <= one < 64 and b[one] == ".":
                    if one // 8 == last:
                        out += [(sq, one, x) for x in promos]
                    else:
                        out.append((sq, one, ""))
                        two = one + 8 * up
                        if sq // 8 == (1 if side == "w" else 6) and b[two] == "." and not captures:
                            out.append((sq, two, ""))
            for df in (-1, 1):
                t = _step(sq, df, up)
                if t is not None and (color(b[t]) == opp or t == st["ep"]):
                    if t // 8 == last:
                        out += [(sq, t, x) for x in promos]
                    else:
                        out.append((sq, t, ""))
        elif kind in "nk":
            for t in (KNIGHT if kind == "n" else KING)[sq]:
                c = color(b[t])
                if c == opp or (c is None and not captures):
                    out.append((sq, t, ""))
        else:
            rays = (ROOK_RAYS[sq] if kind == "r" else BISHOP_RAYS[sq] if kind == "b"
                    else ROOK_RAYS[sq] + BISHOP_RAYS[sq])
            for ray in rays:
                for t in ray:
                    c = color(b[t])
                    if c is None:
                        if not captures:
                            out.append((sq, t, ""))
                        continue
                    if c == opp:
                        out.append((sq, t, ""))
                    break
    if not captures:
        out += _castles(st)
    return out


def _castles(st):
    b, c, side = st["board"], st["castle"], st["turn"]
    opp = other(side)
    out = []
    home, k, q, rook = (4, "K", "Q", "R") if side == "w" else (60, "k", "q", "r")
    if b[home] != ("K" if side == "w" else "k") or attacked(b, home, opp):
        return out
    if k in c and b[home + 3] == rook and b[home + 1] == b[home + 2] == "." \
            and not attacked(b, home + 1, opp) and not attacked(b, home + 2, opp):
        out.append((home, home + 2, ""))
    if q in c and b[home - 4] == rook and b[home - 1] == b[home - 2] == b[home - 3] == "." \
            and not attacked(b, home - 1, opp) and not attacked(b, home - 2, opp):
        out.append((home, home - 2, ""))
    return out


def make(st, move):
    """The position after the move (a new dict)."""
    frm, to, promo = move
    b = list(st["board"])
    p, taken = b[frm], b[to]
    b[to], b[frm] = p, "."
    kind = p.lower()
    if kind == "p" and to == st["ep"]:
        b[to - 8 if p == "P" else to + 8] = "."
        taken = "p"
    if promo:
        b[to] = promo.upper() if p == "P" else promo
    if kind == "k" and abs(to - frm) == 2:
        rf, rt = ROOK_JUMP[to]
        b[rt], b[rf] = b[rf], "."
    castle = st["castle"]
    for sq in (frm, to):
        for right in CASTLE_RIGHTS.get(sq, ""):
            castle = castle.replace(right, "")
    return {"board": "".join(b), "turn": other(st["turn"]), "castle": castle,
            "ep": (frm + to) // 2 if kind == "p" and abs(to - frm) == 16 else -1,
            "half": 0 if kind == "p" or taken != "." else st["half"] + 1}


def legal(st, captures=False):
    side = st["turn"]
    return [m for m in pseudo(st, captures) if not in_check(make(st, m), side)]


def perft(st, depth):
    if depth == 0:
        return 1
    moves = legal(st)
    if depth == 1:
        return len(moves)
    return sum(perft(make(st, m), depth - 1) for m in moves)


def insufficient(board):
    rest = [p for p in board if p not in ".Kk"]
    return not rest or (len(rest) == 1 and rest[0] in "NBnb")


# Piece-square tables (white's view, a8..h8 first as usually written), after
# Tomasz Michniewski's simplified evaluation.
_PST = {
    "p": [0, 0, 0, 0, 0, 0, 0, 0, 50, 50, 50, 50, 50, 50, 50, 50, 10, 10, 20, 30, 30, 20, 10, 10,
          5, 5, 10, 25, 25, 10, 5, 5, 0, 0, 0, 20, 20, 0, 0, 0, 5, -5, -10, 0, 0, -10, -5, 5,
          5, 10, 10, -20, -20, 10, 10, 5, 0, 0, 0, 0, 0, 0, 0, 0],
    "n": [-50, -40, -30, -30, -30, -30, -40, -50, -40, -20, 0, 0, 0, 0, -20, -40, -30, 0, 10, 15, 15, 10, 0, -30,
          -30, 5, 15, 20, 20, 15, 5, -30, -30, 0, 15, 20, 20, 15, 0, -30, -30, 5, 10, 15, 15, 10, 5, -30,
          -40, -20, 0, 5, 5, 0, -20, -40, -50, -40, -30, -30, -30, -30, -40, -50],
    "b": [-20, -10, -10, -10, -10, -10, -10, -20, -10, 0, 0, 0, 0, 0, 0, -10, -10, 0, 5, 10, 10, 5, 0, -10,
          -10, 5, 5, 10, 10, 5, 5, -10, -10, 0, 10, 10, 10, 10, 0, -10, -10, 10, 10, 10, 10, 10, 10, -10,
          -10, 5, 0, 0, 0, 0, 5, -10, -20, -10, -10, -10, -10, -10, -10, -20],
    "r": [0, 0, 0, 0, 0, 0, 0, 0, 5, 10, 10, 10, 10, 10, 10, 5, -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5, -5, 0, 0, 0, 0, 0, 0, -5,
          -5, 0, 0, 0, 0, 0, 0, -5, 0, 0, 0, 5, 5, 0, 0, 0],
    "q": [-20, -10, -10, -5, -5, -10, -10, -20, -10, 0, 0, 0, 0, 0, 0, -10, -10, 0, 5, 5, 5, 5, 0, -10,
          -5, 0, 5, 5, 5, 5, 0, -5, 0, 0, 5, 5, 5, 5, 0, -5, -10, 5, 5, 5, 5, 5, 0, -10,
          -10, 0, 5, 0, 0, 0, 0, -10, -20, -10, -10, -5, -5, -10, -10, -20],
    "k": [-30, -40, -40, -50, -50, -40, -40, -30, -30, -40, -40, -50, -50, -40, -40, -30,
          -30, -40, -40, -50, -50, -40, -40, -30, -30, -40, -40, -50, -50, -40, -40, -30,
          -20, -30, -30, -40, -40, -30, -30, -20, -10, -20, -20, -20, -20, -20, -20, -10,
          20, 20, 0, 0, 0, 0, 20, 20, 20, 30, 10, 0, 0, 10, 30, 20],
    "k_end": [-50, -40, -30, -20, -20, -30, -40, -50, -30, -20, -10, 0, 0, -10, -20, -30,
              -30, -10, 20, 30, 30, 20, -10, -30, -30, -10, 30, 40, 40, 30, -10, -30,
              -30, -10, 30, 40, 40, 30, -10, -30, -30, -10, 20, 30, 30, 20, -10, -30,
              -30, -30, 0, 0, 0, 0, -30, -30, -50, -30, -30, -30, -30, -30, -30, -50],
}
# white's table by square index (a1 = 0): row 8 is written first above
PST_W = {k: [v[(7 - s // 8) * 8 + s % 8] for s in range(64)] for k, v in _PST.items()}
PST_B = {k: [v[(s // 8) * 8 + s % 8] for s in range(64)] for k, v in _PST.items()}


def evaluate(st):
    """The position in centipawns, for the side to move."""
    b = st["board"]
    queens = b.count("Q") + b.count("q")
    minors = sum(b.count(c) for c in "NBRnbr")
    end = queens == 0 or (queens <= 2 and minors <= 2)
    score = 0
    for sq, p in enumerate(b):
        if p == ".":
            continue
        kind = p.lower()
        table = "k_end" if kind == "k" and end else kind
        if p.isupper():
            score += VALUE[kind] + PST_W[table][sq]
        else:
            score -= VALUE[kind] + PST_B[table][sq]
    return score if st["turn"] == "w" else -score


class _Timeout(Exception):
    pass


def _order(st, moves, first=None):
    b = st["board"]

    def rank(m):
        if m == first:
            return -10 ** 6
        victim = b[m[1]]
        gain = (VALUE[victim.lower()] * 10 - VALUE[b[m[0]].lower()] // 10) if victim != "." else 0
        if m[2]:
            gain += VALUE[m[2]] * 10
        return -gain
    return sorted(moves, key=rank)


class Searcher:
    def __init__(self, deadline):
        self.deadline = deadline
        self.nodes = 0

    def tick(self):
        self.nodes += 1
        if self.nodes % 256 == 0 and time.time() > self.deadline:
            raise _Timeout()

    def quiesce(self, st, alpha, beta, depth=0):
        self.tick()
        stand = evaluate(st)
        if stand >= beta:
            return beta
        alpha = max(alpha, stand)
        if depth > 6:
            return alpha
        for m in _order(st, legal(st, captures=True)):
            score = -self.quiesce(make(st, m), -beta, -alpha, depth + 1)
            if score >= beta:
                return beta
            alpha = max(alpha, score)
        return alpha

    def search(self, st, depth, alpha, beta, ply):
        self.tick()
        if st["half"] >= 100 or insufficient(st["board"]):
            return 0
        moves = legal(st)
        if not moves:
            return -MATE + ply if in_check(st) else 0
        if depth <= 0:
            return self.quiesce(st, alpha, beta)
        for m in _order(st, moves):
            score = -self.search(make(st, m), depth - 1, -beta, -alpha, ply + 1)
            if score >= beta:
                return beta
            alpha = max(alpha, score)
        return alpha


def choose(st, level="normal", seed=0, history=(), budget=None):
    """Emkay's move. Easy looks one move ahead and errs now and then; normal
    and hard think deeper, as far as the time allows."""
    rng = random.Random(seed)
    moves = legal(st)
    rng.shuffle(moves)
    depth, seconds = LEVELS.get(level, LEVELS["normal"])
    searcher = Searcher(time.time() + (budget or seconds))
    seen = list(history)

    def repeats(m):
        return seen.count(key(make(st, m))) >= 2

    if level == "easy":
        best, best_score = moves[0], -10 ** 9
        for m in moves:
            try:
                score = -searcher.quiesce(make(st, m), -MATE, MATE) + rng.randint(-90, 90)
            except _Timeout:
                break
            if score > best_score:
                best, best_score = m, score
        return best
    best = _order(st, moves)[0]
    for d in range(1, depth + 1):
        try:
            alpha, current = -MATE - 1, None
            for m in _order(st, moves, best):
                score = -searcher.search(make(st, m), d - 1, -MATE - 1, -alpha, 1)
                if repeats(m):
                    score = 0  # a third time the same: a draw
                if current is None or score > alpha:
                    alpha, current = score, m
            best = current
            if alpha >= MATE - 100:
                break
        except _Timeout:
            break
    return best


def new_game(you="w", level="normal", seed=None):
    st = start_state()
    return dict(st, you=you, level=level if level in LEVELS else "normal", moves=0, history=[key(st)],
                last=None, prev=None, over=None, taken={"w": "", "b": ""},
                seed=random.randrange(10 ** 6) if seed is None else seed)


def state(g):
    return {k: g[k] for k in ("board", "turn", "castle", "ep", "half")}


SQUARE = re.compile(r"(?<![a-z])([a-h]) ?([1-8])(?![0-9])")


class Game:
    """A game and the words of the language it is played in."""

    def __init__(self, g, words):
        self.g = g
        self.words = words

    # -- words ---------------------------------------------------------------
    def say(self, key_, capital=True, **values):
        text = self.words["say"][key_]
        if isinstance(text, list):
            text = random.Random(self.g["moves"]).choice(text)
        text = text.format(**values)
        if re.match(r"[a-h][1-8](?![0-9])", text):  # a square stays small: "d4 is taken"
            return text
        return text[:1].upper() + text[1:] if capital else text

    def _norm(self, utterance):
        from .spoken_numbers import _normalize
        return f" {_normalize(utterance)} "

    def _said(self, utterance, key_):
        said = self._norm(utterance)
        from .spoken_numbers import _normalize
        return any(f" {_normalize(w)} " in said for w in self.words.get(key_, []))

    def piece(self, kind, form="piece_name"):
        return self.words[form][kind.lower()]

    def listing(self, items, key_="list"):
        items = [str(i) for i in items]
        if not items:
            return self.say("none", capital=False)
        if len(items) == 1:
            return items[0]
        return self.say(key_, capital=False, items=", ".join(items[:-1]), last=items[-1])

    # -- hearing a move --------------------------------------------------------
    def squares(self, utterance):
        """The squares said, in order: "e2 to e4", "e two e four"."""
        from .spoken_numbers import _normalize, words_for
        said = self._norm(utterance)
        spoken = self.words.get("spoken", [])  # pairs: what speech-to-text writes, and the letter or digit meant
        for spoken, plain in sorted(spoken.items() if isinstance(spoken, dict) else spoken, key=lambda x: -len(x[0])):
            said = re.sub(rf"(?<= ){re.escape(_normalize(spoken))}(?= )", plain, said)
        names = [(_normalize(w), n) for n, ws in words_for(self.words.get("lang", "en")).items() if 1 <= n <= 8 for w in ws]
        for word, n in sorted(set(names), key=lambda x: -len(x[0])):
            if word:
                said = re.sub(rf"(?<=[a-h] ){re.escape(word)}(?= )", str(n), said)
        said = re.sub(r"(?<![a-z])([a-h])([1-8])([^\d\s]+)", r"\1\2 \3", said)
        return [index(m.group(1) + m.group(2)) for m in SQUARE.finditer(said)]

    def pieces_said(self, utterance):
        from .spoken_numbers import _normalize
        said = self._norm(utterance)
        found = []
        for kind, spoken in self.words["pieces"].items():
            for w in spoken:
                pos = said.find(f" {_normalize(w)} ")
                if pos >= 0:
                    found.append((pos, kind))
                    break
        return [k for _, k in sorted(found)]

    # -- telling a move --------------------------------------------------------
    def move_text(self, info):
        mine = info["who"] != self.g["you"]
        if info.get("castle"):
            k, (rf, rt) = info["to"], ROOK_JUMP[info["to"]]
            text = self.say("i_castle" if mine else "you_castle", side=self.words["castle_side"][info["castle"]],
                            kfrm=name(info["frm"]), kto=name(k), rfrm=name(rf), rto=name(rt))
        else:
            key_ = ("i_move" if mine else "you_move") + ("_take" if info.get("taken") else "")
            text = self.say(key_, piece=self.piece(info["piece"]), frm=name(info["frm"]), to=name(info["to"]),
                            taken=self.piece(info["taken"]) if info.get("taken") else "")
        if info.get("ep") is not None:
            text += " " + self.say("en_passant", sq=name(info["ep"]))
        if info.get("promo"):
            text += " " + self.say("promoted", piece=self.piece(info["promo"], "promo_name"))
        if info.get("check") and not info.get("mate"):
            text += " " + self.say("check")
        return text

    # -- the game --------------------------------------------------------------
    def emkay(self):
        return other(self.g["you"])

    def count(self, side):
        return sum(1 for p in self.g["board"] if p != "." and color(p) == side)

    def status(self):
        g = self.g
        text = self.say("status", you=self.count(g["you"]), me=self.count(self.emkay()))
        return text

    def prompt(self):
        if in_check(state(self.g)):
            return self.say("your_turn_check")
        return self.say("your_turn")

    def _play(self, move):
        g = self.g
        st = state(g)
        frm, to, promo = move
        p, taken = g["board"][frm], g["board"][to]
        info = {"who": g["turn"], "frm": frm, "to": to, "piece": p.lower(), "taken": None, "promo": promo, "ep": None}
        if p.lower() == "p" and to == g["ep"]:
            info["ep"] = to - 8 if p == "P" else to + 8
            taken = "p"
        if p.lower() == "k" and abs(to - frm) == 2:
            info["castle"] = "short" if to > frm else "long"
        if taken != ".":
            info["taken"] = taken.lower()
            g["taken"][g["turn"]] += taken.lower()
        nxt = make(st, move)
        g.update(nxt)
        g["moves"] += 1
        g["history"].append(key(nxt))
        info["check"] = in_check(nxt)
        info["mate"] = info["check"] and not legal(nxt)
        g["last"] = info
        return info

    def _finished(self):
        """The end of the game, said, or None: mate, stalemate or a draw."""
        g = self.g
        st = state(g)
        if not legal(st):
            if in_check(st):
                g["over"] = "won" if g["turn"] != g["you"] else "lost"
                return self.say("mate_you_win" if g["over"] == "won" else "mate_i_win")
            g["over"] = "draw"
            return self.say("stalemate")
        if g["half"] >= 100:
            g["over"] = "draw"
            return self.say("draw_fifty")
        if g["history"].count(key(st)) >= 3:
            g["over"] = "draw"
            return self.say("draw_repeat")
        if insufficient(g["board"]):
            g["over"] = "draw"
            return self.say("draw_material")
        return None

    def reply(self):
        """Emkay's move, said - and the end, if it is one."""
        g = self.g
        move = choose(state(g), g["level"], g["seed"] + g["moves"], g["history"])
        text = self.move_text(self._play(move))
        end = self._finished()
        return text + " " + (end or self.prompt())

    def describe(self):
        g = self.g
        if g["over"]:
            return self.status()
        if g["moves"] == 0 or (g["moves"] == 1 and g["you"] == "b" and g["turn"] == "b"):
            intro = self.say("intro_white" if g["you"] == "w" else "intro_black")
            if g["turn"] != g["you"]:
                return intro + " " + self.reply()
            if g["moves"] == 1 and g["last"]:
                return intro + " " + self.move_text(g["last"]) + " " + self.prompt()
            return intro + " " + self.prompt()
        if g["turn"] != g["you"]:
            return self.reply()
        text = self.status()
        if g["last"] and g["last"]["who"] != g["you"]:
            text = self.move_text(g["last"]) + " " + text
        return text + " " + self.prompt()

    def _snapshot(self):
        return {k: (list(v) if isinstance(v, list) else dict(v) if isinstance(v, dict) else v)
                for k, v in self.g.items() if k != "prev"}

    def _which(self, moves):
        options = [self.say("from_sq", capital=False, piece=self.piece(self.g["board"][m[0]]), sq=name(m[0]))
                   for m in moves]
        return self.say("which", options=self.listing(options, "list_or"))

    def handle(self, utterance):
        g = self.g
        st = state(g)
        if self._said(utterance, "help"):
            return self.say("help")
        if self._said(utterance, "undo"):
            if not g.get("prev"):
                return self.say("nothing_to_undo")
            prev = g["prev"]
            g.clear()
            g.update(prev)
            g["prev"] = None
            return self.say("undone") + " " + self.prompt()
        if self._said(utterance, "resign"):
            g["over"] = "lost"
            return self.say("resigned")
        if self._said(utterance, "status_q"):
            return self.status() + " " + self.prompt()
        if self._said(utterance, "repeat"):
            return (self.move_text(g["last"]) + " " if g["last"] else "") + self.prompt()
        if self._said(utterance, "hint"):
            m = choose(st, "normal", g["seed"], g["history"], budget=1.0)
            return self.say("hint_move", piece=self.piece(g["board"][m[0]]), frm=name(m[0]), to=name(m[1]))
        moves = legal(st)
        mine = g["you"]
        castle = "short" if self._said(utterance, "castle_short") else "long" if self._said(utterance, "castle_long") else None
        squares = self.squares(utterance)
        if not castle and not squares and self._said(utterance, "castle"):
            options = [m for m in moves if g["board"][m[0]].lower() == "k" and abs(m[1] - m[0]) == 2]
            if len(options) == 1:
                castle = "short" if options[0][1] > options[0][0] else "long"
            elif options:
                return self.say("which_castle")
            else:
                return self.say("cannot_castle")
        said = self.pieces_said(utterance)
        if castle:
            options = [m for m in moves if g["board"][m[0]].lower() == "k" and m[1] - m[0] == (2 if castle == "short" else -2)]
            if not options:
                return self.say("cannot_castle")
        elif len(squares) >= 2:
            frm, to = squares[0], squares[-1]
            if color(g["board"][frm]) != mine and color(g["board"][to]) == mine:
                frm, to = to, frm
            if color(g["board"][frm]) != mine:
                return self.say("no_piece", sq=name(frm))
            options = [m for m in moves if m[0] == frm and m[1] == to]
            if not options:
                if any(m[0] == frm and m[1] == to for m in pseudo(st)):
                    return self.say("illegal_check")
                return self.say("illegal", piece=self.piece(g["board"][frm]), frm=name(frm), to=name(to))
        elif len(squares) == 1:
            sq = squares[0]
            if color(g["board"][sq]) == mine and not said:
                ends = sorted({m[1] for m in moves if m[0] == sq})
                if not ends:
                    return self.say("cannot_go", piece=self.piece(g["board"][sq]), frm=name(sq))
                if len(ends) > 1:
                    return self.say("where_to", piece=self.piece(g["board"][sq]), frm=name(sq),
                                    squares=self.listing(name(e) for e in ends))
                options = [m for m in moves if m[0] == sq]
            else:
                options = [m for m in moves if m[1] == sq]
                if said:
                    kinds = [k for k in said if any(g["board"][m[0]].lower() == k for m in options)]
                    if kinds:
                        options = [m for m in options if g["board"][m[0]].lower() == kinds[0]]
                    else:
                        options = []
                if not options:
                    if said:
                        return self.say("piece_cannot", piece=self.piece(said[0]), to=name(sq))
                    return self.say("none_to", to=name(sq))
        else:
            return self.say("say_move")
        # a pawn reaching the last row becomes the piece named - a queen if none
        if any(m[2] for m in options):
            wanted = next((k for k in said if k in "qrbn"), "q")
            options = [m for m in options if m[2] in ("", wanted)]
        if len({m[0] for m in options}) > 1:
            return self._which(options)
        snapshot = self._snapshot()
        text = self.move_text(self._play(options[0]))
        g["prev"] = snapshot
        end = self._finished()
        if end:
            return text + " " + end
        return text + " " + self.reply()
