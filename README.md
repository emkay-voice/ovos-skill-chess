# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-chess/main/icon.png' card_color='#3B1F4A' width='50' height='50' style='vertical-align:bottom'/> Chess

**Chess against Emkay, by voice.** Say a move as from and to – *"e2 to e4"* – or the piece and the
square: *"knight to f3"*, *"castle short"*. Emkay says its own moves the same way, so you can play
on the screen – or on your own board, and move Emkay's pieces as it says. Easy, normal or hard,
white or black. Made for [Emkay](https://emkay.ai), works on any OpenVoiceOS.

<img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-chess/main/screenshot.png' alt='Chess on a lying screen' height='300'/> <img src='https://raw.githubusercontent.com/emkay-voice/ovos-skill-chess/main/screenshot-portrait.png' alt='Chess on a standing screen' height='300'/>

## Examples

```
"play chess"                    "start chess over"         "play chess as black"
"e2 to e4"    "knight to f3"    "castle short"    "a7 to a8 knight"
"g1"            (where can it go?)                         "undo"
"give me a hint"                "what was your move?"      "how many pieces?"
"play an easy chess"            "show the rules"           "I resign"     "stop playing"

"spil skak", "e2 til e4", "springer til f3", "rokade kort", "fortryd",
"giv mig et tip", "spil skak som sort", "vis reglerne"                         (Danish)
```

When two pieces can go to the square you said, Emkay asks which one – *"the knight from b1 or the
knight from f1?"*. Say only a square with a piece of yours on it, and Emkay tells where it can go.
A pawn on the last row becomes a queen, unless you name another piece.

While you play, everything you say goes to the game first – before any other skill – until you
say *stop* or *stop playing* (the game is saved), or a few minutes pass in silence.

## On a real board

Emkay tells every move fully, so you can make it on the board for it: *"I move the knight from g8 to
f6 and take the pawn."* – *"I castle short: the king from e8 to g8, and the rook from h8 to f8."* –
*"En passant – take away the pawn on d5."* – *"The pawn becomes a queen."* – *"Check!"*. Made a
mistake, or heard Emkay wrong? *Undo* takes back your last move and Emkay's.

## The rules

*"Show the rules"* puts them on the screen as a page of their own, and Emkay reads them. They are on
the skill's page in the control panel too. All of chess is there: castling (not out of, through or
into check), en passant, promotion, check, checkmate and stalemate – and the draws by threefold
repetition, the fifty-move rule and too little material to mate.

## Emkay's play

Emkay's chess is its own, in plain Python: a move generator checked against the known
[perft](https://www.chessprogramming.org/Perft_Results) counts, and an alpha-beta search with
quiescence and piece-square tables. On *easy* it looks one move ahead and errs now and then on
purpose; on *normal* it thinks about two seconds, on *hard* about four – it searches as deep as the
time allows. It is not Stockfish, but it seldom leaves a piece hanging, and it sees a short mate coming.
*"Give me a hint"* asks it for a good move of yours.

## "Play ..." and OCP

OpenVoiceOS lets its media player (OCP) answer every *play ...*. So Chess is a common play skill
too: when OCP searches for "chess", the skill answers with the game (`MediaType.GAME`), and OCP hands
it over. When the game ends, OCP is told, so *pause*, *next* and *play* are the music's again.

## Saved as you go

After every move the game is saved – on the device, and with My Emkay for your other devices too.
*Stop playing*, and *play chess* goes on where you were. *Start chess over* starts again.

## Pictures

The board seen from your side – turned round when you play black – with the files and ranks along
the edges, the pieces drawn as plain shapes (no chess font needed), the last move marked from and
to, a king in check ringed in red, and next to each side the pieces it has taken. One plain SVG, so
it shows on every screen, the Mark II's too. On a standing screen – Emkay on a phone – the board
stands too. No background music.

## Settings

In the control panel (*Chess*, under Everyday): the game on now or the saved one, start it on the
device, start over, stop – and **You play** (white or black), **Show pictures** and **Layout**.

Your move is heard without the wake word,
however long you think – the listener's hybrid mode, through [ovos-patient-listening](https://github.com/emkay-voice/ovos-patient-listening). After a quiet while it says "take your time", then "are you
still there?", and then the game waits, saved, for the wake word.

## Without the control panel

The settings are in `~/.config/mycroft/skills/ovos-skill-chess.emkay-voice/settings.json`:

| Setting | Default | What it does |
|---|---|---|
| `pictures` | `true` | Show pictures on the screen |
| `layout` | `"auto"` | `"auto"` (as the screen stands), `"portrait"` or `"landscape"` |
| `colour` | `"white"` | The side you play: `"white"` or `"black"` |
| `answer_seconds` | `60` | How long it waits for your move before it says "take your time" |
| `break_seconds` | `600` | After "I need a break": how long it listens for "ready" before it wants the wake word |
| `calm` | not set | `true` gives half as long again to answer. Not set, it follows the learner in [ovos-teacher-core](https://github.com/emkay-voice/ovos-teacher-core), if you have it |

For example, to play black, with more time to think:

```json
{
  "colour": "black",
  "answer_seconds": 120
}
```

OpenVoiceOS makes the file the first time the skill runs: add your lines inside its `{ }` and keep
the rest. Changes work from the next game.

## For developers

The rules and Emkay's play (`engine.py`) are plain Python with no OVOS in it:
`Game(new_game(), words).handle("e2 to e4")`; `perft(from_fen(fen), depth)` counts positions. The
game is a small dict that is saved as JSON. The words of each language are in
`locale/<lang>/chess.json`; spoken numbers are in `spoken_numbers.py`. `boardgame.py` is what every
board game of emkay-voice does the same way.

## Languages

Catalan, Danish, Dutch, English, French, Galician, German, Italian, Norwegian (bokmål), Portuguese
(Brazil and Portugal), Spanish, Swedish and Basque. Everything except English and Danish is machine
translated and only loosely read through by a native Dane – corrections are very welcome.

## Category

**Entertainment**

## Tags

#game #boardgame #chess #emkay

## Questions and ideas

Ask, share an idea or show what you made in [Store & Skills](https://github.com/orgs/emkay-voice/discussions/categories/store-skills) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-skill-chess/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained by Andreas Lorensen.
