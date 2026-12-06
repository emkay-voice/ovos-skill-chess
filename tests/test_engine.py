"""Chess' rules (checked against the known perft counts), Emkay's play and
the game by voice in every language."""
import xml.etree.ElementTree as ET

import pytest

from conftest import LANGS, words_for
from ovos_skill_chess import engine as E
from ovos_skill_chess.picture import compose

PERFT = [
    ("startpos", "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1", [20, 400, 8902]),
    ("kiwipete", "r3k2r/p1ppqpb1/bn2pnp1/3PN3/1p2P3/2N2Q1p/PPPBBPPP/R3K2R w KQkq - 0 1", [48, 2039]),
    ("endgame", "8/2p5/3p4/KP5r/1R3p1k/8/4P1P1/8 w - - 0 1", [14, 191, 2812]),
    ("promotions", "r3k2r/Pppp1ppp/1b3nbN/nP6/BBP1P3/q4N2/Pp1P2PP/R2Q1RK1 w kq - 0 1", [6, 264, 9467]),
    ("checks", "rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8", [44, 1486]),
]


@pytest.mark.parametrize("name,fen,counts", PERFT, ids=[p[0] for p in PERFT])
def test_perft(name, fen, counts):
    st = E.from_fen(fen)
    assert [E.perft(st, d + 1) for d in range(len(counts))] == counts


def test_squares():
    assert E.name(0) == "a1" and E.name(63) == "h8" and E.index("e4") == 28
    assert all(E.index(E.name(i)) == i for i in range(64))


def game(fen=None, you="w", lang="en-US", level="normal"):
    g = E.new_game(you, level, seed=1)
    if fen:
        g.update(E.from_fen(fen))
        g["history"] = [E.key(E.state(g))]
    return g, E.Game(g, words_for(lang))


@pytest.mark.parametrize("level", ["normal", "hard"])
def test_emkay_takes_mate_in_one(level):
    st = E.from_fen("r1bqkbnr/pppp1ppp/2n5/4p2Q/2B1P3/8/PPPP1PPP/RNB1K1NR w KQkq - 0 1")
    assert E.choose(st, level, 1, budget=2.0) == (E.index("h5"), E.index("f7"), "")


def test_emkay_does_not_hang_its_queen():
    st = E.from_fen("rnb1kbnr/pppp1ppp/8/4p3/3q4/2P5/PP1PPPPP/RNBQKBNR b KQkq - 0 1")
    m = E.choose(st, "normal", 1, budget=2.0)
    after = E.make(st, m)
    assert "q" in after["board"] and not any(x[1] == after["board"].find("q") for x in E.legal(after))


def test_a_move_from_and_to():
    g, play = game()
    said = play.handle("e2 to e4")
    assert said.startswith("You move the pawn from e2 to e4.") and "I move" in said
    assert g["board"][E.index("e4")] == "P" and g["turn"] == "w" and g["moves"] == 2


def test_a_move_by_piece_and_square():
    g, play = game()
    play.handle("knight to f3")
    assert g["board"][E.index("f3")] == "N"


def test_spoken_numbers_and_letters():
    g, play = game()
    play.handle("e two to e four")
    assert g["board"][E.index("e4")] == "P"
    g, play = game()
    play.handle("knight to see three")
    assert g["board"][E.index("c3")] == "N"


def test_which_one_when_two_can_go():
    g, play = game("4k3/8/8/8/8/8/8/1N3N1K w - - 0 1")
    said = play.handle("knight to d2")
    assert "Which one" in said and "b1" in said and "f1" in said and g["moves"] == 0
    play.handle("b1 to d2")
    assert g["board"][E.index("d2")] == "N" and g["board"][E.index("b1")] == "."


def test_where_can_it_go():
    g, play = game()
    said = play.handle("g1")
    assert "f3" in said and "h3" in said and g["moves"] == 0


def test_illegal_and_check():
    g, play = game()
    assert "cannot go" in play.handle("e2 to e5")
    g, play = game("4k3/8/8/8/8/8/4r3/4K2R w K - 0 1")
    assert "check" in play.handle("h1 to h5")  # the rook must not leave the king in check
    assert g["moves"] == 0


def test_castling_by_words():
    g, play = game("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
    said = play.handle("castle short")
    assert said.startswith("You castle short.")
    assert g["board"][E.index("g1")] == "K" and g["board"][E.index("f1")] == "R"
    assert "K" not in g["castle"] and "Q" not in g["castle"]


def test_emkay_tells_its_castling():
    g, play = game("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R b KQkq - 0 1", you="w")
    info = play._play((E.index("e8"), E.index("g8"), ""))
    assert play.move_text(info) == "I castle short: the king from e8 to g8, and the rook from h8 to f8."


def test_en_passant():
    g, play = game("4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1")
    said = play.handle("e5 to d6")
    assert "pawn on d5" in said and g["board"][E.index("d5")] == "."


def test_promotion_to_queen_or_named_piece():
    g, play = game("8/P7/8/8/8/8/k7/4K3 w - - 0 1")
    assert "becomes a queen" in play.handle("a7 to a8")
    g, play = game("8/P7/8/8/8/8/k7/4K3 w - - 0 1")
    play.handle("a7 to a8 knight")
    assert g["board"][E.index("a8")] == "N"


def test_checkmate_ends_the_game():
    g, play = game("6k1/5ppp/8/8/8/8/8/R5K1 w - - 0 1")
    said = play.handle("rook to a8")
    assert "Checkmate - you win" in said and g["over"] == "won"


def test_stalemate_is_a_draw():
    g, play = game("7k/8/5Q2/8/8/8/8/6K1 w - - 0 1")
    said = play.handle("queen to g6")
    assert "Stalemate" in said and g["over"] == "draw"


def test_undo_takes_back_both_moves():
    g, play = game()
    before = g["board"]
    play.handle("e2 to e4")
    assert "took back" in play.handle("undo")
    assert g["board"] == before and g["moves"] == 0
    assert "nothing" in play.handle("undo")


def test_resign_and_hint():
    g, play = game()
    assert play.handle("hint").startswith("Try ")
    play.handle("I resign")
    assert g["over"] == "lost"


def test_playing_black_emkay_begins():
    g, play = game(you="b")
    said = play.describe()
    assert "You play black" in said and "I move" in said and g["turn"] == "b" and g["moves"] == 1
    svg = compose(g, words_for("en-US"), "Chess")
    ET.fromstring(svg)


def test_pictures_draw():
    g, play = game("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1")
    play.handle("castle long")
    for portrait in (False, True):
        ET.fromstring(compose(g, words_for("en-US"), "Chess", portrait=portrait))


@pytest.mark.parametrize("lang", LANGS)
def test_examples_play_in_every_language(lang):
    w = words_for(lang)
    g, play = game(lang=lang)
    play.handle(w["store"]["examples"][1])
    assert g["board"][E.index("e4")] == "P", lang
    g, play = game(lang=lang)
    play.handle(w["store"]["examples"][2])
    assert g["board"][E.index("f3")] == "N", lang
    g, play = game("r3k2r/pppppppp/8/8/8/8/PPPPPPPP/R3K2R w KQkq - 0 1", lang=lang)
    play.handle(w["store"]["examples"][3])
    assert g["board"][E.index("g1")] == "K", lang


@pytest.mark.parametrize("lang", LANGS)
def test_every_text_formats(lang):
    w = words_for(lang)
    values = dict(items="a, b", last="c", piece="P", taken="T", frm="e2", to="e4", side="S", kfrm="e1", kto="g1",
                  rfrm="h1", rto="f1", sq="d5", you=3, me=4, options="x", squares="y")
    for k, text in w["say"].items():
        text.format(**values)
    assert set(w["pieces"]) == set("kqrbnp") and set(w["promo_name"]) == set("qrbn")
