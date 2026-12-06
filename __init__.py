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

"""Chess against Emkay, by voice.

"Play chess" - you play white (or black, if you ask), Emkay the other side.
Say a move as from and to - "e2 to e4" - or the piece and the square:
"knight to f3", "castle short". Emkay says its moves - play on the screen,
or on your own board and move Emkay's pieces as it says. "Undo" takes a
move back, "hint" suggests one. Easy, normal and hard. The rules and
Emkay's play are its own plain Python. The game is saved as you go - also
for your other devices with My Emkay. Made for Emkay, works on any
OpenVoiceOS."""
from .boardgame import BoardGameSkill, normalize
from .engine import Game, new_game
from .picture import compose


class ChessSkill(BoardGameSkill):
    WORDS = "chess.json"
    VOC = "chess_skill"
    BUS = "chess"
    URI = "chess:game"
    ICON = "https://raw.githubusercontent.com/emkay-voice/ovos-skill-chess/main/icon.png"
    BACKGROUND = "#12161c"
    DEFAULTS = {"pictures": True, "layout": "auto", "colour": "white"}

    def _choice(self, utterance, key):
        said = f" {normalize(utterance)} "
        for name, spoken in self._words().get(key, {}).items():
            if any(f" {normalize(w)} " in said for w in spoken):
                return name
        return None

    def wants_new(self, utterance):
        return bool(utterance) and bool(self._choice(utterance, "levels") or self._choice(utterance, "colours"))

    def new_game(self, utterance=""):
        colour = self._choice(utterance, "colours") or self.setting("colour")
        you = "b" if colour == "black" else "w"
        return new_game(you, self._choice(utterance, "levels") or "normal")

    def make_game(self, g):
        return Game(g, self._words())

    def picture(self, game, portrait):
        return compose(game.g, game.words, game.words["title"], portrait=portrait)

    def panel_status(self, g):
        words = self._words()
        game = Game(g, words)
        colour = "white" if g["you"] == "w" else "black"
        return {"pieces": f"{game.count(g['you'])} – {game.count('b' if g['you'] == 'w' else 'w')}",
                "colour": words.get("cp_colour", {}).get(colour, colour)}
