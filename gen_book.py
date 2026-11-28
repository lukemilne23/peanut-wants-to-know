"""Option 1, 'The Open Book': the whole website as a picture book you page through.
Reads the same book data as build.py, so both versions stay in step.
Run: python3 gen_book.py  ->  /home/claude/pwtk-book/"""
import json, pathlib, shutil, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
import build as B

OUT = pathlib.Path("/home/claude/pwtk-book")
if OUT.exists():
    shutil.rmtree(OUT)
(OUT / "images").mkdir(parents=True)
for f in (B.SRC / "images").glob("*"):
    if f.name.startswith(("b", "logo", "favicon")):
        shutil.copy(f, OUT / "images" / f.name)

def has(name):
    return (B.SRC / "images" / name).exists()

books = {}
for b in B.BOOKS:
    st = next(s for s in B.SETS if s["id"] == b["set"])
    books[b["id"]] = dict(b, setName=st["name"], colour=st["colour"], hasCover=has(f"{b['id']}-cover.jpg"))

DARK = {("b5", 2)}  # the dingo's moon page is a night page: light verse (D58)

spreads = [("cover", [None, {"t": "cover"}]),
           ("contents", [{"t": "note"}, {"t": "contents"}])]
for b in B.BOOKS:
    bid = b["id"]
    if b["id"] in ("b8", "b9"):
        continue
    if bid == "b10":
        spreads.append(("b8", [{"t": "compact", "b": "b8"}, {"t": "compact", "b": "b9"}]))
        spreads.append(("b10", [{"t": "bookcover", "b": "b10"}, {"t": "details", "b": "b10"}]))
        spreads.append(("last-note", [{"t": "lastnote"}, {"t": "letters"}]))
        continue
    spreads.append((bid, [{"t": "bookcover", "b": bid}, {"t": "details", "b": bid}]))
    inside = [it for it in B.INSIDE.get(bid, []) if has(f"{bid}-page{it[0]}.jpg")]
    if len(inside) == 2:
        spreads.append((bid + "-inside", [
            {"t": "art", "b": bid, "n": n, "where": w, "lines": [B.verse_line(l) for l in lines], "dark": (bid, n) in DARK}
            for n, w, lines in inside]))
spreads.append(("back", [{"t": "read"}, {"t": "back"}]))

data = dict(books=books, sets=B.SETS, spreads=[{"id": i, "pages": p} for i, p in spreads],
            note=B.NOTE, lastNote=B.NOTE_LAST)

html = (pathlib.Path(__file__).parent / "book_template.html").read_text()
html = html.replace("/*DATA*/", "const DATA = " + json.dumps(data, ensure_ascii=False) + ";")
(OUT / "index.html").write_text(html, encoding="utf-8")
print("spreads:", len(spreads), "| pages:", sum(1 for _, p in spreads for x in p if x))
