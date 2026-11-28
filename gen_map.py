"""Option 2, 'The Map of Wonder': a one-page website led by a painted-style map.
Uses the same book data as build.py. Run: python3 gen_map.py -> /home/claude/pwtk-map/"""
import json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).parent
sys.path.insert(0, str(HERE))
import build as B

OUT = pathlib.Path("/home/claude/pwtk-map")
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "images").mkdir(parents=True)
for f in (B.SRC / "images").glob("*"):
    if any(k in f.name for k in ("-cover", "-page", "logo", "favicon", "map-painted")):
        shutil.copy(f, OUT / "images" / f.name)

def has(n):
    return (B.SRC / "images" / n).exists()

# Real places (Luke, 27 Nov). One hat per place; a place with several books opens a short list.
PLACES = [  # positions on the painted map (M1), 1000 x 667 grid; fine-tune with #edit-hats
    dict(id="ningaloo", name="Ningaloo Reef", x=103, y=262, pos="br", books=["b1"]),
    dict(id="karijini", name="Karijini", x=218, y=238, pos="r", books=["b5"]),
    dict(id="perth", name="Perth", x=122, y=418, pos="r", books=["b2", "b7", "b9", "b10"]),
    dict(id="canal", name="Canal Rocks", x=120, y=468, pos="br", books=["b3"]),
    dict(id="daintree", name="The Daintree", x=728, y=168, pos="b", books=["b4"]),
    dict(id="mildura", name="Mildura", x=660, y=462, pos="b", books=["b6", "b8"]),
]
PLACE_OF = {bid: p["name"] for p in PLACES for bid in p["books"]}
books = []
for b in B.BOOKS:
    st = next(s for s in B.SETS if s["id"] == b["set"])
    ins = [dict(n=n, where=w, lines=[B.verse_line(l) for l in lines])
           for n, w, lines in B.INSIDE.get(b["id"], []) if has(f"{b['id']}-page{n}.jpg")]
    books.append(dict(b, setName=st["name"], colour=st["colour"], hasCover=has(f"{b['id']}-cover.jpg"),
                      inside=ins, place=PLACE_OF[b["id"]]))

data = dict(books=books, places=PLACES, sets=B.SETS, note=B.NOTE, lastNote=B.NOTE_LAST,
            )
html = (HERE / "map_template.html").read_text().replace("/*DATA*/", "const DATA = " + json.dumps(data, ensure_ascii=False) + ";")
(OUT / "index.html").write_text(html, encoding="utf-8")
print("ok", len(html) // 1024, "KB")
