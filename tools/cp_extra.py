"""Add the choice of colour to the control panel page (after meta.py)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
page = json.loads((ROOT / "controlpanel.json").read_text(encoding="utf-8"))
form = next(b for b in page["blocks"] if b["type"] == "form")
form["fields"] = [f for f in form["fields"] if f["name"] != "colour"]
form["fields"].append({"name": "colour", "label": "chess.colour_label", "type": "select", "default": "white",
                       "options": [{"value": v, "label": f"chess.colour_{v}"} for v in ("white", "black")]})
(ROOT / "controlpanel.json").write_text(json.dumps(page, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
for folder in (ROOT / "locale").iterdir():
    f = folder / "chess.json"
    if not f.exists():
        continue
    w = json.loads(f.read_text(encoding="utf-8"))
    texts = json.loads((folder / "controlpanel.json").read_text(encoding="utf-8"))
    texts["chess.colour_label"] = w["cp_colour"]["label"]
    for v in ("white", "black"):
        texts[f"chess.colour_{v}"] = w["cp_colour"][v]
    (folder / "controlpanel.json").write_text(json.dumps(texts, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("colour field added")
