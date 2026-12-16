"""Data contracts accept the real data and reject known kinds of bad data.
Usage: python tests/data_contracts_test.py <incumbent_checkout>"""
import copy, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent / "data"))
from models import validate
root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent.parent.parent / "bigcatmellow/deadlock")
H = json.loads((root / "src/data/heroes.json").read_text()); I = json.loads((root / "src/data/items.json").read_text())
validate(H, I)  # the real data passes
def bad(name, mutate):
    h, i = copy.deepcopy(H), copy.deepcopy(I); mutate(h, i)
    try: validate(h, i)
    except SystemExit as e: return print("rejects", name)
    raise AssertionError("accepted bad data: " + name)
bad("misspelled item key", lambda h, i: i[0].update(limted=True))
bad("limited as a string", lambda h, i: i[0].update(limited="yes"))
bad("tier as a string", lambda h, i: i[0].update(tier="3"))
bad("tier as a boolean", lambda h, i: i[0].update(tier=True))
bad("tier out of range", lambda h, i: i[0].update(tier=6))
bad("duplicate item name", lambda h, i: i[1].update(name=i[0]["name"]))
bad("blank effect", lambda h, i: i[0].update(effect="   "))
bad("row that is not an object", lambda h, i: i.append("oops"))
bad("unknown item in a build", lambda h, i: h[0]["stages"][0]["items"].append("no-such-item"))
bad("item twice in one build", lambda h, i: h[0]["stages"][1]["items"].append(h[0]["stages"][0]["items"][0]))
bad("build mix not summing to 100", lambda h, i: h[0].update(ratio=[50, 50, 50]))
bad("missing url", lambda h, i: i[0].pop("url"))
print("data contracts: all pass")
