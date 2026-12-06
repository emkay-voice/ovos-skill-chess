"""English and Danish words of Chess (written by hand)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

SAY = ["intro", "welcome_back", "bye", "list", "none", "intro_white", "intro_black", "your_turn", "your_turn_check",
       "you_move", "you_move_take", "i_move", "i_move_take", "you_castle", "i_castle", "en_passant", "promoted", "check",
       "mate_you_win", "mate_i_win", "stalemate", "draw_fifty", "draw_repeat", "draw_material", "resigned", "status",
       "say_move", "no_piece", "illegal", "illegal_check", "which", "from_sq", "where_to", "cannot_go", "none_to",
       "piece_cannot", "which_castle", "cannot_castle", "hint_move", "undone", "nothing_to_undo", "help"]
CP = ["title", "game", "none", "playing", "play", "started", "reset", "was_reset", "confirm_reset", "stop", "settings",
      "pictures", "layout", "layout_auto", "layout_portrait", "layout_landscape", "pieces", "colour"]
PIECES = "kqrbnp"
PANEL = ["you", "emkay", "your_turn", "check", "won", "lost", "draw"]


def lang(code, title, names, easy, hard, white, black, help_, status, repeat, hint, undo, resign, quit_, restart,
         rules_q, heading, rules, castle, short, long_, pieces, piece_name, promo_name, sides, spoken, say, panel,
         store, cp, cp_colour, intent, voc):
    assert len(say) == len(SAY) and len(cp) == len(CP) and len(rules) == 6, (code, len(say), len(cp), len(rules))
    assert len(pieces) == len(piece_name) == 6 and len(promo_name) == 4 and len(panel) == len(PANEL)
    return dict(lang=code, title=title, names=names, levels={"easy": easy, "hard": hard},
                colours={"white": white, "black": black}, help=help_, status_q=status, repeat=repeat, hint=hint,
                undo=undo, resign=resign, quit=quit_, restart=restart, rules_q=rules_q, rules_heading=heading,
                rules_page=rules, castle=castle, castle_short=short, castle_long=long_,
                pieces=dict(zip(PIECES, pieces)), piece_name=dict(zip(PIECES, piece_name)),
                promo_name=dict(zip("qrbn", promo_name)), castle_side={"short": sides[0], "long": sides[1]},
                spoken=[list(x) for x in spoken.items()], say=dict(zip(SAY, say)), panel=dict(zip(PANEL, panel)), store=store,
                cp=dict(zip(CP, cp)), cp_colour=dict(zip(["label", "white", "black"], cp_colour)),
                intent=intent, voc=voc)


EN = lang(
    "en", "Chess", ["chess", "a game of chess", "the chess game"], ["easy", "an easy", "for kids"], ["hard", "difficult", "a hard"],
    ["as white", "with white", "white"], ["as black", "with black", "black"],
    ["help", "how do i play", "what do i say", "what do i do"], ["how many pieces", "score", "how am i doing", "status"],
    ["repeat", "say that again", "what did you do", "what was your move", "your move"],
    ["hint", "a hint", "help me move", "what should i move", "what should i do", "suggest a move"],
    ["undo", "take back", "take that back", "go back", "regret"], ["i resign", "i give up", "resign"],
    ["stop playing", "quit the game", "i want to stop", "pause the game", "stop the game"], ["start over", "from the beginning", "new game"],
    ["show the rules", "what are the rules", "the rules", "rules"], "Rules", [
        "You play white and begin, or black if you ask for it. Say a move as from and to - e2 to e4 - or the piece and where it goes: knight to f3.",
        "Each piece moves its own way: the king one square any way, the queen as far as she likes in any line, the rook straight, the bishop on the diagonal, the knight in an L, the pawn one square forward (two from its first square) and it takes on the diagonal.",
        "Castling: say castle short or castle long. The king moves two squares toward the rook, and the rook jumps over it - not while in check, nor through an attacked square.",
        "En passant: a pawn that moves two squares can be taken as if it had moved one. A pawn on the last row becomes a queen - or say which piece.",
        "Check means the king is attacked: it must be saved at once. Checkmate wins. Stalemate, three times the same position, fifty moves without a capture or pawn move, or too few pieces to mate: a draw.",
        "On a real board: move Emkay's pieces as it says. Say undo to take back a move, or ask for a hint."],
    ["castle", "castling"], ["castle short", "short castle", "castle king side", "castle kingside", "short castling"],
    ["castle long", "long castle", "castle queen side", "castle queenside", "long castling"],
    [["king"], ["queen"], ["rook", "castle piece", "tower"], ["bishop"], ["knight", "night", "horse"], ["pawn", "porn", "pond"]],
    ["the king", "the queen", "the rook", "the bishop", "the knight", "the pawn"],
    ["a queen", "a rook", "a bishop", "a knight"], ["short", "long"],
    {"bee": "b", "be": "b", "see": "c", "sea": "c", "dee": "d", "gee": "g", "aitch": "h", "eight": "8",
     "ate": "8", "for": "4", "too": "2", "won": "1", "fore": "4"},
    ["Welcome to Chess!", "Welcome back to Chess.", "The game is saved. Say play chess to go on.", "{items} and {last}", "none",
     "You play white and begin; I play black. Say a move as from and to - e2 to e4 - or the piece and where it goes: knight to f3. Playing on a real board? Then move my pieces as I say.",
     "You play black; I play white and begin. Say a move as from and to - e7 to e5 - or the piece and where it goes: knight to f6. Playing on a real board? Then move my pieces as I say.",
     "Your move.", "Your move - you are in check.",
     "You move {piece} from {frm} to {to}.", "You move {piece} from {frm} to {to} and take {taken}.",
     "I move {piece} from {frm} to {to}.", "I move {piece} from {frm} to {to} and take {taken}.",
     "You castle {side}.", "I castle {side}: the king from {kfrm} to {kto}, and the rook from {rfrm} to {rto}.",
     "En passant - take away the pawn on {sq}.", "The pawn becomes {piece}.", "Check!",
     "Checkmate - you win! Well played! Say new game for another.", "Checkmate - I win. Good game! Say new game for another.",
     "Stalemate - it is a draw.", "Fifty moves without a capture or a pawn move - it is a draw.",
     "The same position for the third time - it is a draw.", "Neither of us can checkmate any more - it is a draw.",
     "You resign - I win. Good game! Say new game for another.", "You have {you} pieces, I have {me}.",
     "Say a move as from and to, for example e2 to e4, or the piece and the square: knight to f3.",
     "There is no piece of yours on {sq}.", "{piece} on {frm} cannot go to {to}.", "Not that one - it would leave your king in check.",
     "Which one: {options}?", "{piece} from {sq}", "{piece} on {frm} can go to {squares}. Where to?", "{piece} on {frm} cannot move.",
     "None of your pieces can go to {to}.", "{piece} cannot go to {to}.", "Castle short or long?", "You cannot castle now.",
     "Try {piece} from {frm} to {to}.", "I took back your last move and mine.", "There is nothing to take back.",
     "Say a move as from and to - e2 to e4 - or the piece and the square: knight to f3, castle short. Say undo to take a move back, ask for a hint, what my move was or how many pieces we have, or say I resign."],
    ["You", "Emkay", "Your move", "Check!", "You won!", "Emkay won", "Draw"],
    {"name": "Chess", "description": "Chess against Emkay, by voice. Say a move as from and to - \"e2 to e4\" - or the piece and the square: \"knight to f3\", \"castle short\". Easy, normal or hard, white or black. Play on the screen or on your own board - move Emkay's pieces as it says. Say \"play chess\".",
     "examples": ["play chess", "e2 to e4", "knight to f3", "castle short", "what was your move", "give me a hint", "undo", "play chess as black", "show the rules"]},
    ["Chess", "The game", "No saved game – say play to start one.", "The game is on now.", "Play on the device", "It starts on the device.", "Start over", "The saved game is gone.", "Throw away the saved game?", "Stop the game", "Settings", "Show pictures", "Screen layout", "As the screen stands", "Portrait", "Landscape", "Pieces (you – Emkay)", "You play"],
    ["You play", "White", "Black"],
    ["play chess", "let's play chess", "start chess", "start chess over", "continue chess", "i want to play chess",
     "play (an easy|a hard) chess", "play chess (as white|as black|with white|with black)", "play a game of chess", "chess"],
    ["chess", "chess game"])

DA = lang(
    "da", "Skak", ["skak", "et parti skak", "skakspillet"], ["let", "nem", "nemt", "for børn"], ["svær", "svært", "hård"],
    ["som hvid", "med hvid", "hvid"], ["som sort", "med sort", "sort"],
    ["hjælp", "hvordan spiller man", "hvad skal jeg sige", "hvad skal jeg gøre"], ["hvor mange brikker", "stillingen", "hvordan går det", "status"],
    ["gentag", "sig det igen", "hvad gjorde du", "hvad var dit træk", "dit træk"],
    ["et tip", "giv mig et tip", "hjælp mig med et træk", "hvad skal jeg flytte", "foreslå et træk", "tip"],
    ["fortryd", "tag det tilbage", "tag trækket tilbage", "gå tilbage", "fortryder"], ["jeg giver op", "jeg opgiver", "giv op"],
    ["stop med at spille", "stop spillet", "jeg vil stoppe", "sæt spillet på pause", "afslut spillet"], ["start forfra", "fra begyndelsen", "nyt spil"],
    ["vis reglerne", "hvad er reglerne", "reglerne", "regler"], "Regler", [
        "Du spiller hvid og begynder - eller sort, hvis du beder om det. Sig et træk som fra og til - e2 til e4 - eller brikken og hvor den skal hen: springer til f3.",
        "Hver brik går på sin måde: kongen ét felt i alle retninger, dronningen så langt hun vil i alle linjer, tårnet lige ud, løberen på skrå, springeren i et L, bonden ét felt frem (to fra sit første felt), og den slår på skrå.",
        "Rokade: sig rokade kort eller rokade lang. Kongen går to felter mod tårnet, og tårnet springer over den - ikke mens kongen står i skak, og ikke gennem et angrebet felt.",
        "En passant: en bonde, der går to felter, kan slås, som om den kun gik ét. En bonde på sidste række bliver en dronning - eller sig hvilken brik.",
        "Skak betyder, at kongen er angrebet: den skal reddes med det samme. Skakmat vinder. Pat, samme stilling tre gange, halvtreds træk uden slag eller bondetræk, eller for få brikker til at sætte mat: remis.",
        "På et rigtigt bræt: flyt Emkays brikker, som den siger. Sig fortryd for at tage et træk tilbage, eller bed om et tip."],
    ["rokade", "rokér", "rokere"], ["rokade kort", "kort rokade", "rokér kort", "rokere kort", "lille rokade"],
    ["rokade lang", "lang rokade", "rokér langt", "rokere langt", "store rokade", "stor rokade"],
    [["kongen", "konge"], ["dronningen", "dronning", "damen", "dame"], ["tårnet", "tårn"], ["løberen", "løber"],
     ["springeren", "springer", "hesten", "hest"], ["bonden", "bonde"]],
    ["kongen", "dronningen", "tårnet", "løberen", "springeren", "bonden"],
    ["en dronning", "et tårn", "en løber", "en springer"], ["kort", "langt"],
    {"be": "b", "se": "c", "de": "d", "ge": "g", "hå": "h"},
    ["Velkommen til Skak!", "Velkommen tilbage til Skak.", "Spillet er gemt. Sig spil skak for at fortsætte.", "{items} og {last}", "ingen",
     "Du spiller hvid og begynder; jeg spiller sort. Sig et træk som fra og til - e2 til e4 - eller brikken og hvor den skal hen: springer til f3. Spiller du på et rigtigt bræt? Så flyt mine brikker, som jeg siger.",
     "Du spiller sort; jeg spiller hvid og begynder. Sig et træk som fra og til - e7 til e5 - eller brikken og hvor den skal hen: springer til f6. Spiller du på et rigtigt bræt? Så flyt mine brikker, som jeg siger.",
     "Dit træk.", "Dit træk - du står i skak.",
     "Du flytter {piece} fra {frm} til {to}.", "Du flytter {piece} fra {frm} til {to} og slår {taken}.",
     "Jeg flytter {piece} fra {frm} til {to}.", "Jeg flytter {piece} fra {frm} til {to} og slår {taken}.",
     "Du rokerer {side}.", "Jeg rokerer {side}: kongen fra {kfrm} til {kto}, og tårnet fra {rfrm} til {rto}.",
     "En passant - fjern bonden på {sq}.", "Bonden bliver {piece}.", "Skak!",
     "Skakmat - du vinder! Godt spillet! Sig nyt spil for et til.", "Skakmat - jeg vinder. Godt spil! Sig nyt spil for et til.",
     "Pat - det er remis.", "Halvtreds træk uden slag eller bondetræk - det er remis.",
     "Samme stilling for tredje gang - det er remis.", "Ingen af os kan sætte mat mere - det er remis.",
     "Du giver op - jeg vinder. Godt spil! Sig nyt spil for et til.", "Du har {you} brikker, jeg har {me}.",
     "Sig et træk som fra og til, for eksempel e2 til e4, eller brikken og feltet: springer til f3.",
     "Der står ingen brik af dine på {sq}.", "{piece} på {frm} kan ikke gå til {to}.", "Ikke det - så ville din konge stå i skak.",
     "Hvilken: {options}?", "{piece} fra {sq}", "{piece} på {frm} kan gå til {squares}. Hvorhen?", "{piece} på {frm} kan ikke flytte.",
     "Ingen af dine brikker kan gå til {to}.", "{piece} kan ikke gå til {to}.", "Rokade kort eller lang?", "Du kan ikke rokere nu.",
     "Prøv {piece} fra {frm} til {to}.", "Jeg tog dit sidste træk og mit tilbage.", "Der er ikke noget at tage tilbage.",
     "Sig et træk som fra og til - e2 til e4 - eller brikken og feltet: springer til f3, rokade kort. Sig fortryd for at tage et træk tilbage, bed om et tip, spørg hvad mit træk var eller hvor mange brikker vi har, eller sig jeg giver op."],
    ["Dig", "Emkay", "Dit træk", "Skak!", "Du vandt!", "Emkay vandt", "Remis"],
    {"name": "Skak", "description": "Skak mod Emkay med stemmen. Sig et træk som fra og til - \"e2 til e4\" - eller brikken og feltet: \"springer til f3\", \"rokade kort\". Let, normal eller svær, hvid eller sort. Spil på skærmen eller på dit eget bræt - flyt Emkays brikker, som den siger. Sig \"spil skak\".",
     "examples": ["spil skak", "e2 til e4", "springer til f3", "rokade kort", "hvad var dit træk", "giv mig et tip", "fortryd", "spil skak som sort", "vis reglerne"]},
    ["Skak", "Spillet", "Intet gemt spil – sig spil for at starte et.", "Spillet er i gang nu.", "Spil på enheden", "Det starter på enheden.", "Start forfra", "Det gemte spil er væk.", "Smid det gemte spil væk?", "Stop spillet", "Indstillinger", "Vis billeder", "Skærmens retning", "Som skærmen står", "Stående", "Liggende", "Brikker (dig – Emkay)", "Du spiller"],
    ["Du spiller", "Hvid", "Sort"],
    ["spil skak", "lad os spille skak", "start skak", "start skak forfra", "fortsæt skak", "jeg vil spille skak",
     "spil (en let|en svær) skak", "spil skak (som hvid|som sort|med hvid|med sort)", "spil et parti skak", "skak"],
    ["skak", "skakspil"])


OR = {"en": "or", "da": "eller", "de": "oder", "nl": "of", "fr": "ou", "es": "o", "it": "o", "ca": "o", "pt": "ou",
      "gl": "ou", "eu": "edo", "sv": "eller", "nb": "eller"}


def write_lang(code, data):
    import json
    data["say"]["list_or"] = "{items} " + OR[data["lang"]] + " {last}"
    folder = ROOT / "locale" / code
    folder.mkdir(parents=True, exist_ok=True)
    words = {k: v for k, v in data.items() if k not in ("intent", "voc")}
    (folder / "chess.json").write_text(json.dumps(words, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (folder / "play.intent").write_text("\n".join(data["intent"]) + "\n", encoding="utf-8")
    (folder / "chess_skill.voc").write_text("\n".join(data["voc"]) + "\n", encoding="utf-8")
    print("wrote", code)


if __name__ == "__main__":
    write_lang("en-US", EN)
    write_lang("da-DK", DA)
