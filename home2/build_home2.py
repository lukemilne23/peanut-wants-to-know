"""Draft 2 of the homepage (16 Dec 2026): one scroll stage built like a giant Peanut cover.
The painting sits on top, the navy title band sits underneath, exactly as on the printed covers.
Scrolling parts each painting down the middle to show the next set, and that set's covers drop
out of the painting into the band, with the set bundle under them.

Run:  python3 home2/build_home2.py      ->  home2/out/  (a self-contained folder for the preview)

Future-proof: everything comes from the SETS and BOOKS lists in build.py. A new set needs one
entry in STAGE below (painting, crop, question, creatures) and its books in build.py.
"""
import json, pathlib, shutil, sys, html
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import build as B  # noqa: E402  (site data: SETS, BOOKS, RELEASE, NOTE, EMAIL)

HERE = ROOT / "home2"
OUT = HERE / "out"
LIVE = "https://peanutwantstoknow.com"

# One entry per painting in the stage, top to bottom. "pos" is the phone crop (x% y%).
STAGE = [
    dict(id="intro", img="band-beach.jpg", pos="48% 60%", critters=[],
         alt="An empty beach with small footprints leading to the water and a pink bucket hat left on a towel"),
    dict(id="sea", img="set-sea.webp", pos="30% 45%", critters=["clownfish"],
         question="Who lives under the sea?",
         alt="Peanut in her snorkel mask swimming beside a big green sea turtle"),
    dict(id="wild", img="set-wild.webp", pos="34% 40%", critters=["butterfly"],
         question="Who is out in the wild?",
         alt="Peanut in her pink hat watching a flock of green budgies fly past"),
    dict(id="out", img="set-out.webp", pos="26% 45%", critters=["giraffe"],
         question="Who is out and about today?",
         alt="Peanut in her pink hat watching a lion yawn on the grass"),
    dict(id="one", img="set-one.webp", pos="18% 30%", critters=[],
         question="Was Nanny little, long ago?",
         alt="Peanut stirring a mixing bowl in a sunny kitchen beside an old recipe book"),
]

# Phones (16 Dec, Luke chose option 1): no pinned stage. Each set is its own section with a square
# picture from inside the book, framed so the faces show. (source, crop box or None, creature sticker)
PHONE = {
    "intro": ("b1-page1.jpg", None, None),
    "sea": ("b1-turtle.jpg", None, "clownfish"),
    "wild": ("b4-page1.jpg", None, "frog"),
    "out": ("b7-page1.jpg", None, "lion"),
    "one": ("set-one.webp", (0, 0, 830, 830), None),
}

# Set bundles are planned (16 Dec, Luke) but not priced. Paste a link here when one exists and the
# button switches from "Tell me when" to "Buy the set of 3". Never type a price that isn't real.
BUNDLE_URL = {"sea": "", "wild": "", "out": "", "one": ""}

e = html.escape


def books_in(set_id):
    return [b for b in B.BOOKS if b["set"] == set_id]


def cover_img(b, cls="cv"):
    return (f'<img class="{cls}" src="img/{b["id"]}-cover.webp" width="600" height="600" '
            f'alt="{e(b["title"])} cover" loading="lazy" decoding="async">')


def letters(text, cls=""):
    """Each letter in its own span so the scroll can bounce it, like the bouncy words in the books."""
    out = []
    for word in text.split(" "):
        out.append('<span class="w">' + "".join(f'<span class="l">{e(ch)}</span>' for ch in word) + "</span>")
    return f'<span class="bounce {cls}" aria-label="{e(text)}"><span aria-hidden="true">' + " ".join(out) + "</span></span>"


def badge_text(set_id):
    return " &middot; ".join(e(b["lesson"]) for b in books_in(set_id))


def set_block(k, st, item):
    bs = books_in(st["id"])
    n_sets = len(B.SETS)
    when = B.RELEASE.get(bs[0]["id"], "soon")
    single = len(bs) == 1
    label = (f"Book {bs[0]['n']}" if single else f"Set {k} of {sum(1 for x in B.SETS if len(books_in(x['id'])) > 1)}") + f" &middot; Coming {e(when)}"
    url = BUNDLE_URL.get(st["id"])
    if url:
        act = f'<a class="pill buy" href="{e(url)}">{"Buy it" if single else "Buy the set of 3"}</a>'
    else:
        act = f'<a class="pill" href="#letters">Tell me when {"it" if single else "the set"} is out</a>'
    note = "" if single else '<span class="fine">Sold as a set of 3. Bundle price to come.</span>'
    covers = "".join(
        f'<a class="drop" href="{LIVE}/{b["href"]}" style="--i:{i}">{cover_img(b)}'
        f'<span class="lesson">{e(b["lesson"])}</span></a>' for i, b in enumerate(bs))
    return f"""
    <div class="blk" data-k="{k}" id="set-{st['id']}">
      <div class="blk-words">
        <p class="kick">{label}</p>
        <h2 class="title">{e(st['name'])}</h2>
        <p class="ask">{e(item['question'])}</p>
        <p class="intro">{e(st['intro'])}</p>
        <div class="act">{act}{note}</div>
      </div>
      <div class="covers n{len(bs)}">{covers}</div>
    </div>"""


def phone_sections():
    out = []
    for k, it in enumerate(STAGE):
        src, _, crit = PHONE[it["id"]]
        badge = ("10 books<br>3 sets + 1 to keep" if k == 0 else badge_text(B.SETS[k - 1]["id"]))
        load = 'fetchpriority="high"' if k == 0 else 'loading="lazy"'
        art = (f'<img class="art" src="img/m-{it["id"]}.webp" width="900" height="900" alt="{e(it["alt"])}" '
               f'decoding="async" {load}>')
        mark = '<img class="mmark" src="img/wordmark.webp" alt="Peanut Wants to Know" width="692" height="326">' if k == 0 else ""
        sticker = f'<img class="mcrit" src="img/{crit}.webp" alt="" width="240" height="240" loading="lazy">' if crit else ""
        if k == 0:
            words = f"""<p class="kick">Rhyming picture books for ages 2 to 5</p>
        <h1 class="title hero"><span class="q">Who is that?</span> {letters("I want to KNOW!", "pink")}</h1>
        <p class="intro show">Ten books: three sets of three, and one to keep. Written by a dad for his daughter, to read aloud and wonder about together.</p>"""
        else:
            st = B.SETS[k - 1]
            bs = books_in(st["id"])
            single = len(bs) == 1
            when = B.RELEASE.get(bs[0]["id"], "soon")
            n3 = sum(1 for x in B.SETS if len(books_in(x["id"])) > 1)
            label = (f"Book {bs[0]['n']}" if single else f"Set {k} of {n3}") + f" &middot; Coming {e(when)}"
            url = BUNDLE_URL.get(st["id"])
            act = (f'<a class="pill buy" href="{e(url)}">{"Buy it" if single else "Buy the set of 3"}</a>' if url
                   else f'<a class="pill" href="#letters">Tell me when {"it" if single else "the set"} is out</a>')
            note = "" if single else '<p class="fine">Sold as a set of 3. Bundle price to come.</p>'
            covers = "".join(f'<a href="{LIVE}/{b["href"]}" style="--i:{i}">{cover_img(b)}</a>' for i, b in enumerate(bs))
            words = f"""<p class="kick">{label}</p>
        <h2 class="title">{e(st['name'])}</h2>
        <p class="ask">{e(it['question'])}</p>
        <div class="mcovers n{len(bs)}">{covers}</div>
        <div class="act">{act}</div>{note}"""
        out.append(f"""
  <section class="mset" data-m="{k}">
    <div class="mart">{art}{mark}{sticker}<div class="badge mb" aria-hidden="true"><span>{badge}</span></div></div>
    <div class="mband">
        {words}
    </div>
  </section>""")
    return '<div class="mstack">' + "".join(out) + "\n</div>"


def wave(seed, n=26, amp=3.6):
    """A hand-cut edge for the painting to part along: never a ruler-straight line."""
    import random
    r = random.Random(seed)
    xs, x = [], 50.0
    for i in range(n + 1):
        x += r.uniform(-amp, amp) * 0.8
        x = max(50 - amp * 1.6, min(50 + amp * 1.6, x * 0.85 + 50 * 0.15))
        xs.append(round(x, 2))
    ys = [round(-2 + i * 104 / n, 2) for i in range(n + 1)]
    pts = " ".join(f"{a}% {b}%," for a, b in zip(xs, ys)).rstrip(",")
    pts_l = " ".join(f"{a + 0.5}% {b}%," for a, b in zip(xs, ys)).rstrip(",")  # overlap half a percent: no hairline seam
    left = f"polygon(-10% -2%, {pts_l}, -10% 102%)"
    right = f"polygon({pts}, 110% 102%, 110% -2%)"
    return left, right


def painting(k, item):
    left, right = wave(k * 7 + 3)
    src_d, src_m = f"img/p-{item['id']}-d.webp", f"img/p-{item['id']}-m.webp"
    pic = (f'<picture><source media="(max-width: 767px)" srcset="{src_m}">'
           f'<img src="{src_d}" alt="" decoding="async" {"fetchpriority=high" if k < 2 else "loading=lazy"} '
           f'style="object-position:{item["pos"]}"></picture>')
    crit = "".join(f'<img class="crit c{j}" src="img/{c}.webp" alt="" width="240" height="240" loading="lazy">'
                   for j, c in enumerate(item["critters"]))
    return f"""
      <div class="paint" data-k="{k}" role="img" aria-label="{e(item['alt'])}">
        <div class="half l"><div class="cut" style="clip-path:{left}">{pic}</div></div>
        <div class="half r"><div class="cut" style="clip-path:{right}">{pic}</div></div>
        {crit}
      </div>"""


def page():
    items = STAGE
    paints = "".join(painting(k, it) for k, it in enumerate(items))
    badges = ["10 books<br>3 sets + 1 to keep"] + [badge_text(st["id"]) for st in B.SETS]
    blocks = "".join(set_block(k, st, items[k]) for k, st in enumerate(B.SETS, start=1))

    shelf_rows = ""
    for st in B.SETS:
        bs = books_in(st["id"])
        when = B.RELEASE.get(bs[0]["id"], "soon")
        covers = "".join(f'<a href="{LIVE}/{b["href"]}" data-reveal style="--i:{i}">{cover_img(b, "sc")}'
                         f'<span>{e(b["title"])}</span></a>' for i, b in enumerate(bs))
        what = "One book" if len(bs) == 1 else "Set of 3"
        shelf_rows += f"""
    <div class="row" style="--set:{st['colour']}">
      <div class="row-head" data-reveal><h3>{e(st['name'])}</h3><p>{what} &middot; coming {e(when)}</p></div>
      <div class="row-covers">{covers}</div>
    </div>"""

    nav = [("books.html", "The Books"), ("letter.html", "A Note from Peanut's Dad"),
           ("meet-peanut.html", "Meet Peanut"), ("read-together.html", "Read Together"), ("contact.html", "Contact")]
    navl = "".join(f'<a href="{LIVE}/{h}">{e(t)}</a>' for h, t in nav)
    badge_json = json.dumps(badges)

    return f"""<!doctype html>
<html lang="en-AU">
<head>
<script>document.documentElement.classList.add('js')</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Peanut Wants to Know: rhyming picture books for ages 2 to 5</title>
<meta name="claude:search" content="Draft homepage for a series of rhyming picture books for young children. Scrolling moves through painted scenes that part to show each set of three books, which drop into a navy title band like a book cover. Below are all ten covers grouped by set, a note from the author and a sign-up note. A scroll-driven storefront or landing page.">
<meta name="description" content="Ten rhyming picture books for ages 2 to 5, in four sets, written by a dad for his daughter.">
<meta name="robots" content="noindex">
<link rel="preload" href="fonts/fredoka-latin-700-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/andika-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="lenis.css">
<link rel="stylesheet" href="home2.css">
<link rel="icon" href="img/hat.webp">
</head>
<body>
<header class="top">
  <a class="hat" href="#top" aria-label="Peanut Wants to Know, back to the top"><img src="img/hat.webp" alt="" width="294" height="308"></a>
  <nav class="links" aria-label="Main">{navl}</nav>
  <details class="menu"><summary>Menu</summary><nav aria-label="Main">{navl}</nav></details>
</header>

<main id="top">
<section class="stage" id="stage" aria-label="The Peanut Wants to Know sets" style="--n:{len(items)}">
  <div class="pin">
    <div class="window">
      {paints}
      <img class="mark" src="img/wordmark.webp" alt="Peanut Wants to Know" width="692" height="326">
      <div class="badge" aria-hidden="true"><span>{badges[0]}</span></div>
    </div>
    <div class="band">
      <div class="blk" data-k="0">
        <div class="blk-words">
          <p class="kick">Rhyming picture books for ages 2 to 5</p>
          <h1 class="title hero"><span class="q">Who is that?</span> {letters("I want to KNOW!", "pink")}</h1>
          <p class="intro show">Ten books: three sets of three, and one to keep. Written by a dad for his daughter, to read aloud and wonder about together.</p>
          <p class="cue" aria-hidden="true">Scroll to meet the sets</p>
        </div>
      </div>
      {blocks}
    </div>
  </div>
</section>

{phone_sections()}

<section class="shelf" aria-labelledby="shelf-h">
  <div class="wrap">
    <h2 id="shelf-h" data-reveal>All ten, set by set</h2>
    <p class="lede" data-reveal>Each set is three trips with someone Peanut loves, and each book teaches one first idea: colours, big and small, shapes, up and down, day and night. Tap a cover to look inside.</p>
    {shelf_rows}
  </div>
</section>

<section class="note" aria-labelledby="note-h">
  <div class="wrap">
    <h2 id="note-h" class="sr">A note from Peanut's Dad</h2>
    <blockquote data-reveal><p>{e(B.NOTE[0])}</p></blockquote>
    <p data-reveal><a class="pill ghost" href="{LIVE}/letter.html">Read the whole note</a></p>
  </div>
</section>

<section class="letters" id="letters" aria-labelledby="letters-h">
  <div class="wrap">
    <h2 id="letters-h" data-reveal>Hear when each set is out</h2>
    <p data-reveal>A short note when a new set is ready, a free colouring page from the art, and a read-together idea. No more than once a month.</p>
    <p class="soon" data-reveal>Sign-ups open shortly. Until then, say hello at <strong>{B.EMAIL_SHOW}</strong>.</p>
  </div>
</section>
</main>

<footer class="foot">
  <div class="wrap">
    <img src="img/wordmark.webp" alt="Peanut Wants to Know" width="692" height="326" loading="lazy">
    <p>Rhyming picture books for ages 2 to 5, by Peanut's Dad. Published by Peanut's Dad Books.<br>PEANUT WANTS TO KNOW&trade; is a trade mark of Peanut's Dad Books.</p>
    <nav aria-label="Footer">{navl}<a href="{LIVE}/privacy.html">Privacy</a></nav>
  </div>
</footer>

<script>window.PWTK_BADGES = {badge_json};</script>
<script src="lenis.min.js"></script>
<script src="home2.js"></script>
</body>
</html>
"""


def images():
    img = OUT / "img"
    img.mkdir(parents=True, exist_ok=True)
    src = ROOT / "src" / "images"
    for it in STAGE:
        im = Image.open(src / it["img"]).convert("RGB")
        for tag, w in (("d", 1600), ("m", 900)):
            x = im.copy()
            if x.width > w:
                x = x.resize((w, round(x.height * w / x.width)), Image.LANCZOS)
            x.save(img / f"p-{it['id']}-{tag}.webp", "WEBP", quality=78, method=6)
    for it in STAGE:
        f, box, crit = PHONE[it["id"]]
        x = Image.open(src / f).convert("RGB")
        if box:
            x = x.crop(box)
        side = min(x.size)
        x = x.crop(((x.width - side) // 2, (x.height - side) // 2, (x.width + side) // 2, (x.height + side) // 2))
        x.resize((900, 900), Image.LANCZOS).save(img / f"m-{it['id']}.webp", "WEBP", quality=80, method=6)
        if crit:
            shutil.copy(src / "critters" / f"{crit}.webp", img / f"{crit}.webp")
    for b in B.BOOKS:
        x = Image.open(src / f"{b['id']}-cover.jpg").convert("RGB").resize((600, 600), Image.LANCZOS)
        x.save(img / f"{b['id']}-cover.webp", "WEBP", quality=80, method=6)
    for it in STAGE:
        for c in it["critters"]:
            shutil.copy(src / "critters" / f"{c}.webp", img / f"{c}.webp")
    for f in ("wordmark.webp", "hat.webp"):
        shutil.copy(HERE / "assets" / f, img / f)


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "fonts").mkdir(parents=True)
    for f in ("fredoka-latin-600-normal.woff2", "fredoka-latin-700-normal.woff2",
              "andika-latin-400-normal.woff2", "andika-latin-700-normal.woff2"):
        shutil.copy(ROOT / "src" / "fonts" / f, OUT / "fonts" / f)
    for f in ("home2.css", "home2.js", "lenis.min.js", "lenis.css"):
        shutil.copy(HERE / "src" / f, OUT / f)
    images()
    (OUT / "index.html").write_text(page(), encoding="utf-8")
    print("built home2/out")


if __name__ == "__main__":
    main()
