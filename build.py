"""Builds the Peanut Wants to Know website from src/ into docs/ (what GitHub Pages publishes).
Run: python3 build.py
Every page shares one header and footer, so a change here updates the whole site."""
import pathlib, shutil, re, json

ROOT = pathlib.Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "docs"  # GitHub Pages publishes the docs folder
SITE = "https://peanutwantstoknow.com"
EMAIL = "luke@peanutwantstoknow.com"
EMAIL_SHOW = EMAIL.replace("@", "@<wbr>")  # on phones the address breaks after the @, not mid-word   # public contact address (28 Nov: luke@ for now)
FORMS_LIVE = False  # 28 Nov: forms show "coming soon" until MailerLite and Formspree are set up

NAV = [
    ("index.html", "Home"),
    ("books.html", "The Books"),
    ("letter.html", "A Note from Peanut's Dad"),
    ("meet-peanut.html", "Meet Peanut"),
    ("read-together.html", "Read Together"),
    ("contact.html", "Contact"),
]

NOTE = [  # approved 27 Nov (D119), Books 1 to 9
    "These books started at our fish tank. My daughter would sit in her high chair right beside it, her eyes following every fish as it swam past the corals.",
    "I wanted more of those moments, sitting close and wondering about the world together, so I started writing them down.",
    "She's still little. I hope she grows up curious about everything, close to the people who love her, and sure that every question is worth asking.",
    "I wrote these books for her, and for every grown-up who wants that same moment with a little one. You don't need to know the answers. Just sit close, point at the pictures, and say, \u201cI want to know too.\u201d",
]

SETS = [
    dict(id="sea", name="The Sea Set", colour="#1F6F8B", light="#D3EDF3",
         intro="Peanut's first three adventures, all by the water: snorkelling the reef, out on Poppy's boat, and poking about the rock pools with Nanny."),
    dict(id="wild", name="The Wild Australia Set", colour="#B5643A", light="#F6E0CE",
         intro="Peanut heads inland: into the rainforest in her gumboots, camping under the outback stars, and out to a flower farm full of tiny things."),
    dict(id="out", name="The Out and About Set", colour="#4E8A3E", light="#E0EED6",
         intro="Adventures closer to home: a day at the zoo, a bush walk along the river, and a rainy day at Nanny and Poppy's house."),
    dict(id="one", name="A book to keep", colour="#7A3558", light="#F1DDE7",
         intro="One special book on its own, about the people who came before us and the things we still do together."),
]

# status: "ready" = finished and on its way to Amazon; "making" = being illustrated or written
BOOKS = [
    # Back-cover blurbs: Books 1-6 as printed; Books 7-10 approved (D130, D137). Titles 7-10 locked 1 Dec (D137).
    dict(id="b1", n=1, set="sea", status="ready", title="Colours on the Reef", lesson="Colours", grownup="with Mummy and Daddy",
         lead="Peanut wants to know who lives under the sea.",
         shout="A RED crab. A YELLOW fish. A BLUE star. And a shy little GREY shark!",
         more="Dive in with Peanut and learn your colours on the reef, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b2", n=2, set="sea", status="ready", title="Out on Poppy's Boat", lesson="Big and small", grownup="with Poppy",
         lead="Peanut wants to know what lives out in the big blue sea.",
         shout="A SMALL silver fish. Two BIG dolphins. And the BIGGEST splash of all!",
         more="Hop aboard Poppy's boat and learn big and small, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b3", n=3, set="sea", status="ready", title="The Rock Pool", lesson="Shapes", grownup="with Nanny",
         lead="Peanut wants to know what hides in the rock pools.",
         shout="A SPIRAL snail. A STAR with five arms. And a rock that looks back!",
         more="Explore the rock pools with Nanny and learn your shapes, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b4", n=4, set="wild", status="ready", title="The Daintree Rainforest", lesson="Up and down", grownup="with Mummy and Daddy",
         lead="Peanut wants to know who lives in the rainforest.",
         shout="A laughing bird UP high. A frog hiding UNDER a leaf. And a lizard who hides AROUND the tree!",
         more="Explore the Daintree with Mum and Dad and learn where things are, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b5", n=5, set="wild", status="ready", title="Outback Camping", lesson="Day and night", grownup="with Poppy and Nanny",
         lead="Peanut wants to know who is out in the outback.",
         shout="Budgies in the MORNING. A dingo at NIGHT. And a river of stars across the sky!",
         more="Go camping with Poppy and Nanny and learn day and night, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b6", n=6, set="wild", status="ready", title="The Flower Farm", lesson="Small things", grownup="with Poppy and Grandma",
         lead="Peanut wants to know what lives among the flowers.",
         shout="A buzzy bee. A snapping snapdragon. A peek-a-boo spider! And a SEED that grows taller than Poppy!",
         more="Visit Grandma and Poppy's flower farm and learn to look closer, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b7", n=7, set="out", status="making", title="Peanut at the Zoo", lesson="Opposites", grownup="with Mummy and Daddy",
         lead="Peanut wants to know who lives at the zoo.",
         shout="A TALL giraffe. A SLOW old tortoise. A LOUD, LOUD roar! And a sleepy lion who's QUIET as can be!",
         more="Spend a day at Perth Zoo with Mummy and Daddy and learn opposites, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b8", n=8, set="out", status="making", title="The Murray River", lesson="Five senses", grownup="with Poppy and Grandma",
         lead="Peanut wants to know what lives along the river.",
         shout="Parrots to SEE. A kookaburra to HEAR. A python to TOUCH! And a golden fish that wobbles like jelly!",
         more="Go bush walking with Poppy and learn your five senses, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b9", n=9, set="out", status="making", title="A Rainy Day", lesson="Weather", grownup="with Nanny and Poppy",
         lead="Peanut wants to know what the weather will do today.",
         shout="SUNNY, WINDY, CLOUDY, then a BOOM of thunder! And a RAINBOW over Nanny and Poppy's garden!",
         more="Spend a rainy day with Nanny and Poppy and learn about the weather, with a bouncy rhyme for little readers to read aloud together."),
    dict(id="b10", n=10, set="one", status="making", title="A Long Line of Love", lesson="Long ago and now", grownup="with Nanny, Poppy, GG and Daddy",
         lead="Peanut wants to know: was Nanny little, LONG AGO?",
         shout="An old recipe book. Hot chips after swimming. Cards for silver coins! The things our family did LONG AGO, we still do NOW.",
         more="Share the traditions that make a long line of love, with a bouncy rhyme for little readers to read aloud together."),
]
BY_SET = {st["id"]: [b for b in BOOKS if b["set"] == st["id"]] for st in SETS}

NOTE_LAST = [  # Book 10 only (D119, D135). 2 Dec (Luke): not shown on the website; the standard note does the job
    "This last book is a little different. It's about the people who love our children: the ones they know, and the ones they only just missed.",
    "Peanut will never meet Grumpy, Nanna Evie or Gran, but she'll grow up with what they left behind: hot chips after swimming, an old recipe book stuffed with clippings, tiles across the table with a cup of tea, and far too many presents at Christmas. They live on in the things we still do together.",
    "Bake the old recipes, tell the stories and play one more game before bed. One day your kids will pass them on too.",
    "I made these ten books so Peanut would grow up asking questions, knowing where she comes from, and feeling loved by a long line of people. I hope they do the same in your home.",
    "Thank you for reading with us.",
]


def cover(b, cls="cover", lazy=True, root="", thumb=False):
    """Real cover if the image exists, otherwise a painted title card."""
    path = SRC / "images" / f"{b['id']}-cover.jpg"
    ld = ' loading="lazy"' if lazy else ""
    if path.exists():
        src = f'{root}images/thumbs/{b["id"]}-cover.webp' if thumb else f'{root}images/{b["id"]}-cover.jpg'
        return f'<img class="{cls}" src="{src}" alt="Front cover of {b["title"]}" width="900" height="900"{ld}>'
    colour = next(s["colour"] for s in SETS if s["id"] == b["set"])
    return (f'<div class="{cls} card-cover" style="--set:{colour}" role="img" aria-label="{b["title"]}, cover coming soon">'
            f'<img src="{root}images/logo-icon.jpg" alt="" width="360" height="360"{ld}>'
            f'<span class="badge">{b["lesson"]}</span><span class="cc-title">{b["title"]}</span><span class="cc-by">by Peanut\'s Dad</span></div>')


INSIDE = {
    "b1": [(1, "Spread 1", ["In the sun, by the sea,", "Peanut laughs, [[\u201cLook at me!\u201d]]", "She has fins on her feet.", "Who is down there to meet?", "[[Who is that? I want to KNOW!]]"]),
           (2, "Spread 5", ["An ORANGE fish, look!", "She peeps out of her nook.", "Her nook is all wiggly.", "It's soft and it's jiggly!", "[[Who is that? I want to KNOW!]]"])],
    "b2": [(1, "Spread 4", ["Who comes leaping so near?", "Two BIG dolphins are here!", "They go up. They go down.", "They go round and around!"]),
           (2, "Spread 10", ["But this BIG fish just eats", "teeny, tiny sea treats!", "**Peanut giggles. Peanut grins.**", "**What a gentle giant! Peanut WINS!**"])],
    "b3": [(2, "Spread 4", ["In the weed, what is there?", "Five long arms, everywhere!", "They go wiggle and swish.", "It's a STAR, not a fish!", "[[Who is that? I want to KNOW!]]"]),
           (1, "Spread 11", ["Then a shell starts to creep!", "[[\u201cIs it magic? Let's peep!\u201d]]", "Out pop legs, and two eyes.", "It's a crab! What a surprise!", "[[Who is that? I want to KNOW!]]"])],
    "b4": [(2, "Spread 4", ["It is raining! Drip, drop!", "UNDER leaves, hop, hop, hop!", "[[\u201cWho is hiding? Let's see...\u201d]]", "It's a frog, green as can be!"]),
           (1, "Spread 5", ["[[\u201cOVER ferns, OVER me,]]", "[[flutters something blue and free!\u201d]]", "Is it a piece of the sky?", "It's a blue butterfly!", "[[Who is that? I want to KNOW!]]"])],
    "b5": [(1, "Spread 2", ["Whoosh! A green cloud flies by,", "swooping low, swooping high!", "Hundreds of budgies, small and bright,", "chirping in the MORNING light!"]),
           (2, "Spread 10", ["It's a dingo! Up high,", "singing songs to the sky!", "**Peanut giggles. Peanut grins.**", "**A MOON song! Peanut WINS!**"])],
    "b6": [(1, "Spread 6", ["Snapdragons, tall in a row.", "Squeeze one gently... SNAP! Hello!", "A red ladybird! Count the spots:", "one, two, three... lots and lots!"]),
           (2, "Spread 7", ["Poppy grows POPPIES! It's true!", "Bright red flowers, just for you!", "Hiding in the red, something green...", "BOING! The bounciest bug she's seen!"])],
    # Books 7 and 8 (website pack, 28 Nov): approved verse (D90, D102), approved art (D121)
    "b7": [(1, "Spread 2", ["A giraffe, as TALL as a tree!", "Peanut's SHORT as short can be.", "Up on Daddy's shoulders... WOW!", "[[\u201cLook at me! I'm TALL now!\u201d]]"]),
           (2, "Spread 10", ["It's the lion! Just a yawn,", "soft and QUIET on the lawn.", "**Peanut giggles. Peanut grins.**", "**A sleepy lion! Peanut WINS!**"])],
    "b8": [(2, "Spread 7", ["LOOK! What's sunning on a log?", "Short and stumpy... not a frog!", "Out pops a tongue, as BLUE as the sky!", "[[\u201cA blue-tongue lizard! Hello! Hi!\u201d]]"]),
           (1, "Spread 11", ["Splash! Poppy's line goes TUG and pull.", "Peanut can FEEL it... the line is full!", "Up comes a fish with a golden belly!", "[[\u201cA yellowbelly! Wobbly as jelly!\u201d]]"])],
}


def verse_line(t):
    t = t.replace("[[", '<span class="pk">').replace("]]", "</span>")
    while "**" in t:
        t = t.replace("**", '<strong class="cheer">', 1).replace("**", "</strong>", 1)
    return t


def look_inside(b, root=""):
    items = INSIDE.get(b["id"], [])
    items = [it for it in items if (SRC / "images" / f"{b['id']}-page{it[0]}.jpg").exists()]
    if not items:
        return ""
    cards = "".join(f"""
      <figure class="peek">
        <button class="zoom" type="button" aria-label="Open this page full size"><img src="{root}images/{b['id']}-page{n}.jpg" alt="A page from {b['title']}, {where.lower()}" width="1000" height="1000" loading="lazy"><span class="zoom-tip" aria-hidden="true">Tap to open</span></button>
        <figcaption><span class="peek-where">{where}</span><span class="verse">{'<br>'.join(verse_line(l) for l in lines)}</span></figcaption>
      </figure>""" for n, where, lines in items)
    return f'<section class="inside reveal" aria-label="A look inside"><h2 class="look-h">A look inside <span class="look-tip">Tap a page to open it</span></h2><div class="peeks">{cards}</div></section>'


# ---------------- Release dates and book pages (redesign, 2 Dec) ----------------
# 2 Dec (Luke): the Sea Set arrives in January 2027, Books 4 to 10 in Q2 2027.
# Once a book's Amazon link is pasted into site.js, its chip disappears and the buy buttons show.
RELEASE = {"b1": "January 2027", "b2": "January 2027", "b3": "January 2027",
           **{f"b{n}": "Q2 2027" for n in range(4, 11)}}  # 2 Dec (Luke): Books 4 to 10 in Q2 2027


CRITTERS = {  # name: (what Peanut says when you tap it, book id)
    "crab": ("A red crab!", "b1"), "clownfish": ("An orange fish!", "b1"), "turtle": ("A sea turtle!", "b1"),
    "dolphin": ("Two BIG dolphins!", "b2"), "starfish": ("A STAR, not a fish!", "b3"),
    "frog": ("A frog, green as can be!", "b4"), "butterfly": ("A blue butterfly!", "b4"),
    "grasshopper": ("BOING! A bouncy bug!", "b6"), "giraffe": ("A giraffe, as TALL as a tree!", "b7"),
    "lion": ("A sleepy lion!", "b7"), "lizard": ("A blue-tongue lizard!", "b8"), "perch": ("Wobbly as jelly!", "b8"),
}
BOOK_CRITTER = {"b1": "crab", "b2": "dolphin", "b3": "starfish", "b4": "frog", "b5": "butterfly", "b6": "grasshopper",
                "b7": "giraffe", "b8": "lizard", "b9": "frog", "b10": "turtle"}


def critter(name, pos="", root="", size=""):
    say, _ = CRITTERS[name]
    return (f'<button class="critter {pos} {size}" type="button" data-say="{say}" aria-label="Who is that? {say}">'
            f'<img src="{root}images/critters/{name}.webp" alt="" width="240" height="240" loading="lazy"></button>')


def slug(b):
    return re.sub(r"[^a-z0-9]+", "-", b["title"].lower().replace("'", "")).strip("-")


for _b in BOOKS:
    _b["slug"] = slug(_b)
    _b["href"] = f"books/{_b['slug']}.html"


def set_of(b):
    return next(x for x in SETS if x["id"] == b["set"])


def status_chip(b):
    # 28 Nov (Luke): no "Finished" tag. 2 Dec: the Sea Set shows its month.
    when = RELEASE.get(b["id"])
    text = f"Coming {when}" if when else "Coming soon"
    return f'<span class="chip making" data-soon="{b["id"]}">{text}</span>'


def buy_block(b, root=""):
    when = RELEASE.get(b["id"])
    soon = f"Coming to Amazon in {when}." if when else "Coming to Amazon soon."
    return f"""
      <div class="buy-block" data-buy="{b['id']}">
        <div class="buy-live" hidden>
          <a class="btn" data-book="{b['id']}" data-store="au">Buy on Amazon.com.au</a>
          <a class="btn alt" data-book="{b['id']}" data-store="us">Buy on Amazon.com</a>
        </div>
        <p class="buy-soon"><strong>{soon}</strong> <a href="{root}index.html#letters">Get a note from Peanut's Dad when it's out</a></p>
      </div>"""


def card(b, root="", show_title=True, lazy=True):
    """A book card: cover, badge and tag. The cover already carries the title."""
    t = f'<span class="card-title">{b["title"]}</span>' if show_title else ""
    return f"""
        <a class="bcard" href="{root}{b['href']}" aria-label="{b['title']}, Book {b['n']}">
          <span class="bcover">{cover(b, 'cover', lazy, root, thumb=True)}</span>
          {t}
          <span class="bmeta"><span class="badge">{b['lesson']}</span>{status_chip(b)}</span>
        </a>"""


HAT_SVG = '<svg class="o" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="24" r="14" fill="#2A9DB5"/><path d="M12 20c3-2 6 1 9-1s5 3 8 1" stroke="#8DBF6A" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M5 17c0-9 7-14 15-14s15 5 15 14c-5 2-25 2-30 0z" fill="#D6336C"/></svg>'

MENU_SVG = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/></svg>'


def page(slug_, title, desc, body, root="", current=None, og="images/og-card.jpg"):
    current = current or slug_
    nav = "\n".join(
        f'<a href="{root}{href}"{" aria-current=\"page\"" if href == current else ""}>{label}</a>' for href, label in NAV)
    full_title = "Peanut Wants to Know" if slug_ == "index.html" else f"{title} | Peanut Wants to Know"
    canon = SITE + "/" + ("" if slug_ == "index.html" else slug_)
    return f"""<!DOCTYPE html>
<html lang="en-AU">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{full_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{full_title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}/{og}">
<meta property="og:type" content="website">
<link rel="icon" href="{root}images/favicon.png">
<link rel="preload" href="{root}fonts/fredoka-latin-600-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{root}fonts/andika-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}style.css">
<script>document.documentElement.classList.add("js")</script>
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="{root}index.html" aria-label="Peanut Wants to Know, home">
      <img class="wordmark" src="{root}images/logo-wordmark.jpg" alt="Peanut Wants to Know" width="720" height="384">
    </a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav">{MENU_SVG}<span>Menu</span></button>
    <nav class="nav" id="site-nav" aria-label="Main">
{nav}
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <div>
      <img class="foot-mark" src="{root}images/logo-icon.jpg" alt="" width="360" height="360" loading="lazy">
      <p><strong>Peanut Wants to Know</strong><br>Rhyming picture books for ages 2 to 5, by Peanut's Dad. Published by Peanut's Dad Books.</p>
      <p class="fine">&copy; <span id="year">2026</span> Peanut's Dad Books. Written in Australia.</p>
    </div>
    <nav aria-label="Footer">
      <a href="{root}books.html">The Books</a>
      <a href="{root}letter.html">A Note from Peanut's Dad</a>
      <a href="{root}read-together.html">Read Together</a>
      <a href="{root}contact.html">Contact</a>
      <a href="{root}privacy.html">Privacy</a>
    </nav>
  </div>
</footer>
<dialog class="lightbox" aria-label="Page from the book">
  <div class="lb-track"></div>
  <button class="lb-btn lb-prev" type="button" aria-label="Previous page">&larr;</button>
  <button class="lb-btn lb-next" type="button" aria-label="Next page">&rarr;</button>
  <button class="lb-close" type="button" aria-label="Close">&times;</button>
</dialog>
<script src="{root}site.js"></script>
</body>
</html>
"""


def signup(heading="Letters from Peanut's Dad", text=None):
    text = text or ("Every now and then I'll send a short note: when a new book is ready, a free colouring page "
                    "from the art, and a read-together idea for the week. No more than once a month, and you can leave any time.")
    if not FORMS_LIVE:
        return f"""
<section class="section reveal" id="letters"><div class="wrap">
  <div class="signup">
    <div>
      <h2>{heading}</h2>
      <p>{text}</p>
    </div>
    <div class="soon-card">
      <span class="chip making">Coming soon</span>
      <h3>The letters start soon</h3>
      <p>Sign-ups open shortly. In the meantime, you're welcome to say hello at <strong>{EMAIL_SHOW}</strong>.</p>
    </div>
  </div>
</div></section>"""
    return f"""
<section class="section reveal" id="letters"><div class="wrap">
  <div class="signup">
    <div>
      <h2>{heading}</h2>
      <p>{text}</p>
    </div>
    <form class="signup-form" novalidate>
      <div class="row">
        <div class="field"><label for="su-name">Your first name</label><input id="su-name" name="name" type="text" autocomplete="given-name"></div>
        <div class="field"><label for="su-email">Email</label><input id="su-email" name="email" type="email" required autocomplete="email"></div>
      </div>
      <label class="check" for="su-consent"><input id="su-consent" name="consent" type="checkbox" required> Yes, send me occasional emails from Peanut's Dad Books. I can unsubscribe at any time.</label>
      <button class="btn" type="submit">Sign me up</button>
      <p class="form-msg" role="status" aria-live="polite"></p>
      <p class="fine">We only ask for a grown-up's name and email, never a child's. See our <a href="privacy.html">privacy policy</a>.</p>
    </form>
  </div>
</div></section>"""


def letter_block(note=None, heading="A note from Peanut's Dad", hid="letter-h", sign="", kicker="", more=""):
    paras = "\n".join(f"<p>{p}</p>" for p in (note or NOTE))
    k = f'<p class="letter-kicker">{kicker}</p>' if kicker else ""
    signline = f'<p class="letter-sign">{sign + "<br>" if sign else ""}<span>Peanut\'s Dad</span></p>' if not more else more
    return f"""
<article class="letter" aria-labelledby="{hid}">
  <img class="letter-icon" src="images/logo-icon.jpg" alt="" width="360" height="360">
  {k}<h2 id="{hid}">{heading}</h2>
  {paras}
  {signline}
</article>"""


GRAND = [("b2", "Poppy"), ("b3", "Nanny"), ("b6", "Grandma")]


def grandparents(root=""):
    covers = "".join(f"""
      <a class="gp" href="{root}{BOOKS[int(i[1:]) - 1]['href']}">{cover(BOOKS[int(i[1:]) - 1], 'cover', True, root, thumb=True)}<span>The {who} book</span></a>"""
                     for i, who in GRAND)
    return f"""
<section class="section reveal"><div class="wrap">
  <div class="gift">
    <div>
      <p class="kicker">A gift idea</p>
      <h2>A book for every grandparent</h2>
      <p>There's a Poppy book, a Nanny book and a Grandma book, so every grandparent can give the one that's about them. Read it together on the next visit, or send it straight to the grandkids.</p>
    </div>
    <div class="gp-row">{covers}</div>
    {critter('lizard', 'at-gift')}
  </div>
</div></section>"""


# ---------------- Pages ----------------

SHELF_CRITTER = {"sea": "starfish", "wild": "frog", "out": "giraffe", "one": "perch"}
SET_BG = {"sea": "set-sea.webp", "wild": "set-wild.webp", "out": "set-out.webp", "one": "set-one.webp"}
SET_BG_POS = {"sea": "center 40%", "wild": "center 30%", "out": "center 35%", "one": "center 30%"}


# ---------------- Help me choose: two taps, two books ----------------
# 2 Dec (Luke): two questions, two books. One book is picked for the grown-up reading it,
# the other for what they'd like to learn, and each is labelled with why.
READERS = [  # (label, books with that grown-up, best first)
    ("Mummy or Daddy", ["b1", "b4", "b7", "b10"]),
    ("Poppy", ["b2", "b5", "b6", "b8", "b9"]),
    ("Nanny", ["b3", "b5", "b9", "b10"]),
    ("Grandma", ["b6", "b8"]),
    ("The whole family", ["b10", "b9", "b5", "b6"]),
]
LESSONS = [(b["lesson"], b["id"]) for b in BOOKS]  # one lesson per book, in book order
CHOOSER = [("Who will read it the most?", [l for l, _ in READERS]),
           ("What would you like to learn together?", [l for l, _ in LESSONS])]


def chooser(root=""):
    data = {
        "readers": [{"label": l, "books": ids} for l, ids in READERS],
        "lessons": [{"label": l, "book": i} for l, i in LESSONS],
        "books": {b["id"]: {"n": b["n"], "title": b["title"], "href": root + b["href"],
                            "img": f"{root}images/thumbs/{b['id']}-cover.webp", "lesson": b["lesson"],
                            "with": b["grownup"], "when": RELEASE.get(b["id"], "soon")} for b in BOOKS},
    }
    steps = "".join(f"""
      <fieldset class="ch-step" data-step="{i}"{'' if i == 0 else ' hidden'}>
        <legend><span class="ch-num">{i + 1} of {len(CHOOSER)}</span>{q}</legend>
        <div class="ch-opts{' many' if len(opts) > 6 else ''}">{''.join(f'<button type="button" class="ch-opt" data-i="{j}">{l}</button>' for j, l in enumerate(opts))}</div>
      </fieldset>""" for i, (q, opts) in enumerate(CHOOSER))
    return f"""
<section class="section chooser-wrap reveal" id="help-me-choose"><div class="wrap">
  <div class="chooser">
    {critter('butterfly', 'at-tr', root, 'small')}
    <div class="ch-head">
      <p class="kicker">Can't choose?</p>
      <h2>Let Peanut help you pick</h2>
      <p>Two quick taps and Peanut picks two books: one for the grown-up reading, and one for what you'd like to learn.</p>
    </div>
    <div class="ch-body">{steps}
      <div class="ch-result" hidden aria-live="polite"></div>
      <div class="ch-dots" aria-hidden="true">{''.join('<span></span>' for _ in CHOOSER)}</div>
    </div>
  </div>
</div>
<script type="application/json" id="chooser-data">{json.dumps(data)}</script>
</section>"""


def home():
    shelves = "\n".join(f"""
<section class="set-band" style="--set:{st['colour']};--img:url(images/{SET_BG[st['id']]});--pos:{SET_BG_POS[st['id']]}"><div class="wrap">
    <div class="shelf-block reveal">
      <div class="shelf-head"><h3>{st['name']}</h3><p>{st['intro']}</p>{critter(SHELF_CRITTER[st['id']], 'at-shelf', size='small')}</div>
      <div class="shelf{' one' if len(BY_SET[st['id']]) == 1 else ''}">{''.join(card(b, show_title=False) for b in BY_SET[st['id']])}</div>
    </div>
</div></section>""" for st in SETS)
    perks = [("Ages 2 to 5", "Square paperbacks made for small hands and big laps."),
             ("A rhyme that bounces", "Short, singable lines little ones learn by heart."),
             ("One small lesson", "Colours, shapes, opposites, the weather and more."),
             ("Grown-ups in hiding", "Only their hands, shoes and hats. Who could it be?")]
    perk_html = "".join(f'<li><strong>{h}</strong><span>{t}</span></li>' for h, t in perks)
    body = f"""
<section class="hero hero-home"><div class="wrap">
  <div class="hero-top">
    <a class="launch-pill" href="books.html#set-sea"><span class="dot"></span>The Sea Set arrives January 2027</a>
    <h1>Every question is <span class="pinkword">worth asking.</span></h1>
  </div>
  <div class="hero-bottom">
    <p class="lede">Ten rhyming picture books I made for my daughter, to sit close and wonder about the world together. Now they're for your family too.</p>
    <div class="actions">
      <a class="btn" href="books.html">See the books</a>
      <a class="btn alt" href="letter.html">Why I wrote them</a>
    </div>
  </div>
  <div class="hero-art">
  {critter('butterfly', 'at-tl')}{critter('crab', 'at-bl')}
  <div class="cover-stack float" aria-label="The three books in the Sea Set">
    <img src="images/thumbs/b2-cover.webp" alt="Out on Poppy's Boat cover" width="900" height="900">
    <img src="images/thumbs/b3-cover.webp" alt="The Rock Pool cover" width="900" height="900">
    <img src="images/thumbs/b1-cover.webp" alt="Colours on the Reef cover" width="900" height="900">
  </div>
  </div>
</div></section>

<section class="perks-wrap"><div class="wrap"><ul class="perks">{perk_html}</ul></div></section>

<section class="series-intro"><div class="wrap">
  <div class="series-head reveal">
    <h2>Ten books, three sets, and one to keep</h2>
    <p>In every book Peanut asks the question every small child asks: <span class="peanut-says refrain">Who is that? I want to <span class="know"><span>K</span><span>N</span><span>O</span><span>W</span><span>!</span></span></span> Little readers are shouting it with her by page three.</p>
  </div>
  {critter('clownfish', 'at-tr')}
</div></section>
{shelves}
<section class="series-more"><div class="wrap"><a class="btn" href="books.html">Explore all ten books</a> <a class="btn alt" href="#help-me-choose">Help me choose</a></div></section>
{chooser()}

<section class="section reveal"><div class="wrap note-split">
  <div class="note-side">
    <p class="kicker">At the back of every book</p>
    <h2>Why a dad wrote ten picture books</h2>
    <p>I didn't set out to write books to sell. I wanted to make something special for my daughter. Every book ends with this note to the grown-up reading it.</p>
  </div>
  {letter_block(NOTE[:2], more='<p class="letter-more"><a class="btn" href="letter.html">Read the whole note</a></p>')}
</div></section>
{grandparents()}
{signup()}"""
    return page("index.html", "Home",
                "Peanut Wants to Know: ten rhyming picture books for ages 2 to 5, written by a dad for his daughter.",
                body)


def books():
    tabs = '<a class="tab" href="#all" data-filter="all" aria-pressed="true">All ten</a>' + "".join(
        f'<a class="tab" href="#set-{st["id"]}" data-filter="{st["id"]}" aria-pressed="false" style="--set:{st["colour"]}">{st["name"].replace("The ", "")}</a>'
        for st in SETS)
    sets = "\n".join(f"""
<section class="set-section reveal" id="set-{st['id']}" data-set="{st['id']}" style="--set:{st['colour']}"><div class="wrap">
  <div class="set-banner painted-banner" style="--img:url(images/{SET_BG[st['id']]});--pos:{SET_BG_POS[st['id']]}"><h2>{st['name']}</h2><p>{st['intro']}</p></div>
  <div class="grid{' one' if len(BY_SET[st['id']]) == 1 else ''}">{''.join(card(b) for b in BY_SET[st['id']])}</div>
</div></section>""" for st in SETS)
    body = f"""
<section class="page-head with-critters"><div class="wrap">
  {critter('turtle', 'at-head1')}{critter('lion', 'at-head2', size='small')}
  <h1>The Books</h1>
  <p class="lede">Ten small adventures, each with one of Peanut's grown-ups and one thing to learn. Tap a cover for the story, a look inside and where to buy it.</p>
  <nav class="tabs" aria-label="Show a set">{tabs}</nav>
  <p class="choose-link"><a href="#help-me-choose">Can't choose? Two taps and Peanut will pick for you</a></p>
</div></section>
{sets}
{chooser()}
<section class="wrap"><p class="fine spec">Every book is a 36-page square paperback, 8.5 &times; 8.5 in. <em>A Long Line of Love</em> runs to 40 pages. Inside each one: a "Can you find?" page, a moment to choose a favourite, and a note from Peanut's Dad.</p></section>
{grandparents()}
{signup()}"""
    return page("books.html", "The Books",
                "All ten Peanut Wants to Know books: the Sea Set, the Wild Australia Set, the Out and About Set, and A Long Line of Love.",
                body)


def book_page(b):
    r = "../"
    st = set_of(b)
    label = st["name"] if b["set"] != "one" else "A book to keep"
    others = [x for x in BY_SET[b["set"]] if x is not b] or [x for x in BOOKS if x["set"] == "sea"]
    others_h = f"More from {st['name']}" if b["set"] != "one" else "Start with the Sea Set"
    i = BOOKS.index(b)
    prev_b, next_b = BOOKS[i - 1] if i else None, BOOKS[i + 1] if i + 1 < len(BOOKS) else None
    pn = ""
    if prev_b:
        pn += f'<a class="pn prev" href="{prev_b["slug"]}.html"><span>&larr; Book {prev_b["n"]}</span>{prev_b["title"]}</a>'
    else:
        pn += '<span></span>'
    if next_b:
        pn += f'<a class="pn next" href="{next_b["slug"]}.html"><span>Book {next_b["n"]} &rarr;</span>{next_b["title"]}</a>'
    body = f"""
<section class="book-hero" style="--set:{st['colour']};--light:{st['light']}"><div class="wrap">
  <p class="crumbs"><a href="{r}books.html">The Books</a> <span aria-hidden="true">›</span> <a href="{r}books.html#set-{st['id']}">{label}</a></p>
  <div class="book-top">
    <div class="book-cover">{cover(b, 'cover', False, r)}{critter(BOOK_CRITTER[b['id']], 'at-cover', r)}</div>
    <div class="book-copy">
      <p class="kicker">{label} · Book {b['n']} {status_chip(b)}</p>
      <h1>{b['title']}</h1>
      <p class="blurb">{b['lead']}<br><span class="shout">{b['shout']}</span></p>
      <p>{b['more']}</p>
      <dl class="facts">
        <dt>Learning</dt><dd><span class="badge">{b['lesson']}</span></dd>
        <dt>Reading with</dt><dd>{b['grownup'].replace('with ', '')}</dd>
        <dt>Ages</dt><dd>2 to 5</dd>
        <dt>Format</dt><dd>{'40' if b['id'] == 'b10' else '36'}-page paperback, 8.5 &times; 8.5 in</dd>
      </dl>
      {buy_block(b, r)}
    </div>
  </div>
</div></section>
<div class="wrap">{look_inside(b, r)}</div>
<section class="section tight reveal"><div class="wrap">
  <h2 class="more-h">{others_h}</h2>
  <div class="grid">{''.join(card(x, r) for x in others)}</div>
  <nav class="prevnext" aria-label="Other books">{pn}</nav>
</div></section>"""
    html = page(b["href"], b["title"],
                f"{b['title']}: a Peanut Wants to Know picture book for ages 2 to 5. {b['lead']}",
                body, root=r, current="books.html", og=f"images/{b['id']}-cover.jpg")
    return html


def page_band(img, pos="center"):
    return f'<div class="band-strip" style="--img:url(images/{img});--pos:{pos}" aria-hidden="true"></div>'


def letter():
    body = f"""
{page_band('band-beach.jpg', 'center 60%')}
<section class="section overlap"><div class="wrap letter-wrap">
{letter_block(kicker="At the back of every book")}
</div></section>
<section class="section tight"><div class="wrap narrow">
  <h2>Why I'm sharing them</h2>
  <p>I didn't set out to write books to sell. I wanted to make something special for my daughter, something that was ours. Somewhere along the way I realised the moment we share at bedtime isn't just ours. It's every parent's, and every grandparent's.</p>
    <p>The grown-ups only ever appear as hands, shoes and sunglasses, so every family reading can picture their own.</p>
  <p>If a book helps you find one of those moments with your own kids, that's the best thing it could do. <a href="contact.html">I'd love to hear about it.</a></p>
</div></section>
{signup("Write to me, and I'll write back", "Join the letters and I'll send a short note now and then: new books, a free colouring page, and a read-together idea. No more than once a month.")}"""
    return page("letter.html", "A Note from Peanut's Dad",
                "Why a dad wrote ten Peanut Wants to Know books for his daughter, and why he's sharing them with every family.",
                body)


def meet():
    traces = [("Mummy and Daddy", "A big hand holding a little one. A warm towel hug. Daddy's shoulders, perfect for seeing over the crowd."),
              ("Poppy and Nanny", "Poppy's big old shoes, his black hat and his boat. Nanny's round sunglasses, her bucket and spade, and her cosy blanket by the campfire."),
              ("Poppy and Grandma", "Poppy's tie-dye sleeve and worn sandals. Grandma's silver rings, beaded bracelets and painted watering can."),
              ("GG and the ones we remember", "Great-grandma GG's jelly slice, an old recipe book stuffed with clippings, and tiles spread across the table with a cup of tea.")]
    tcards = "\n".join(f'<div class="trace"><p class="who">{w}</p><p>{t}</p></div>' for w, t in traces)
    body = f"""
<section class="hero"><div class="wrap">
  <div>
    <p class="kicker">Meet Peanut</p>
    <h1>Pink hat. Big grin. <span class="pinkword">So many questions.</span></h1>
    <p class="lede">Peanut is small, brave and endlessly curious. She would rather peek under the rock than walk past it, and she always, always wants to know.</p>
    <p class="peanut-says refrain">Who is that? I want to <span class="know"><span>K</span><span>N</span><span>O</span><span>W</span><span>!</span></span></p>
    <p>Little readers learn that line by the second page. By the third, they're shouting it with her.</p>
  </div>
  <img class="art" src="images/b1-turtle.jpg" alt="Peanut in her snorkel mask waving to a green sea turtle on the reef" width="1000" height="1000">
</div></section>

<section class="section"><div class="wrap traces-wrap">
  <div>
    <h2>Can you spot the grown-ups?</h2>
    <p>Peanut's grown-ups are always close by, but you only ever see their traces. It keeps Peanut at the centre of the story, and it lets every child imagine their own Mum, Dad, Poppy, Nanny or Grandma on the page.</p>
    <div class="traces">{tcards}</div>
  </div>
  <div class="hero-art">{critter('grasshopper', 'at-tr', size='small')}<img class="art" src="images/traces.jpg" alt="Painted traces of the grown-ups: footprints, a big hand holding a small one, a stripy towel, thongs, round sunglasses on a bucket, and a black hat with a fishing rod" width="1000" height="1000" loading="lazy"></div>
</div></section>

<section class="section tight"><div class="wrap brave">
  <img class="art" src="images/b5-page2.jpg" alt="Peanut under a full moon in the outback, howling back at a dingo" width="1000" height="975" loading="lazy">
  <div>
  <h2>Brave, with a little shiver</h2>
  <p>The world has big things in it, and Peanut meets them. A shy grey shark, a dingo howling in the dark, a clap of thunder, a lion's roar. Every scary moment ends safely, with a grin and a cheer, because that's how small children learn to be brave: a little wonder, a little fear, and someone they love close by.</p>
  </div>
</div></section>"""
    return page("meet-peanut.html", "Meet Peanut",
                "Meet Peanut, the curious girl in the pink hat, and find the hidden grown-ups in every book.",
                body)


# ---------------- Read Together: "How to read it" (draft, 2 Dec) ----------------
# Approved printed verse only. Each line can carry a cue: (label, what to do).
READ_ALOUD = [
    dict(book="b1", spread=1, skill="Joining in",
         why="The refrain comes back again and again, so little ones learn it fast and start saying it with you. Joining in like this is one of the first steps to reading along.",
         lines=[("In the sun, by the sea,", ("Point", "Point to the sun and the sea before you read.")),
                ("Peanut laughs, [[\u201cLook at me!\u201d]]", ("Peanut's voice", "Pink words are Peanut talking. Try a little voice.")),
                ("She has fins on her feet.", ("Point", "Find her flippers. Wiggle your toes.")),
                ("Who is down there to meet?", ("Wonder", "Wonder out loud: who could it be?")),
                ("[[Who is that? I want to KNOW!]]", ("Pause", "Stop just before KNOW and let them shout it."))]),
    dict(book="b3", spread=3, skill="Shapes and counting",
         why="The lesson word is always in capitals. Counting the sides out loud turns a new word, TRIANGLE, into something they can see and touch.",
         lines=[("Here's a hat on the rock!", ("Point", "Find the little hat-shaped shell.")),
                ("Is it stuck? Knock, knock!", ("Knock", "Knock twice on the page.")),
                ("From the side: one, two, three!", ("Count", "Count the sides on your fingers together.")),
                ("It's a TRIANGLE! Look and see!", ("Big word", "Say the capitals word big. That's the lesson."))]),
    dict(book="b7", spread=10, skill="Opposites",
         why="Opposites are easier to learn when you can hear them. Big voice, little voice: they feel the difference between LOUD and QUIET.",
         lines=[("Now that LOUD lion gives a yawn...", ("Big voice", "Read it LOUD, with a big lion yawn.")),
                ("soft and QUIET on the lawn.", ("Whisper", "Now whisper it, as quiet as you can.")),
                ("Peanut giggles. Peanut grins.", ("Giggle", "Have a giggle together.")),
                ("**A sleepy lion! Peanut WINS!**", ("Cheer", "Cheer it together, arms up. It's in every book."))]),
    dict(book="b8", spread=4, skill="Rhyme and listening",
         why="Rhyme lets children guess the word that's coming: strong and long, well and tell. Guessing the next word is how early readers start to read ahead.",
         lines=[("Along the bush track, the wind blows strong,", ("Sound", "Make the wind sound together.")),
                ("WHOOSH through the gum trees, all day long.", ("Big voice", "WHOOSH! As big as you like.")),
                ("Close your eyes and LISTEN well...", ("Eyes shut", "Both close your eyes. What can you hear?")),
                ("someone's laughing! Can you tell?", ("Guess", "Let them guess before you turn the page."))]),
]
CUE_KEYS = [("Point", "Point at the picture"), ("Pause", "Stop and let them finish"), ("Big voice", "Say it big"),
            ("Whisper", "Say it soft"), ("Peanut's voice", "Pink words are Peanut")]


def read_aloud():
    cards = []
    for i, v in enumerate(READ_ALOUD):
        b = BOOKS[int(v["book"][1:]) - 1]
        st = set_of(b)
        lines = "".join(
            f'<li class="ra-line" data-cue="{c[0]}">'
            f'<span class="ra-verse">{verse_line(t)}</span>'
            f'<span class="ra-cue"><b>{c[0]}</b> {c[1]}</span></li>' for t, c in v["lines"])
        cards.append(f"""
    <article class="ra-card reveal" style="--set:{st['colour']};--light:{st['light']}">
      <a class="ra-book" href="{b['href']}"><img src="images/thumbs/{b['id']}-cover.webp" alt="" width="600" height="600" loading="lazy">
        <span><strong>{b['title']}</strong><span class="badge">{b['lesson']}</span></span></a>
      <p class="ra-skill">What they're learning: <strong>{v['skill']}</strong></p>
      <ol class="ra-lines">{lines}</ol>
      <div class="ra-controls">
        <button class="btn ra-step" type="button">Read it with me</button>
        <button class="btn alt ra-reset" type="button" hidden>Start again</button>
      </div>
      <p class="ra-why">{v['why']}</p>
    </article>""")
    keys = "".join(f'<li><b>{k}</b> {t}</li>' for k, t in CUE_KEYS)
    return f"""
<section class="section read-aloud" id="how-to-read-it"><div class="wrap">
  <div class="ra-head">
    <p class="kicker">How to read it</p>
    <h2>Four verses, and how to make them come alive</h2>
    <p>Each little cue tells you what to do on that line: point, pause, whisper, or say it big. Tap <strong>Read it with me</strong> to go line by line, or just read the cues as you go.</p>
    <ul class="ra-keys">{keys}</ul>
  </div>
  <div class="ra-grid">{''.join(cards)}</div>
</div></section>"""


def read_together():
    tips = [("Let them say the line", "When you reach \u201cWho is that?\u201d, pause and let your little one finish it. Bigger voice each time."),
            ("Point before you read", "Look at the picture first. Ask what they can see, then turn to the words."),
            ("Hunt for the traces", "Who does the big hand belong to? Whose sunglasses are those? There's no wrong answer."),
            ("Choose a favourite", "Every book ends by asking which one YOU loved best. Ask, then tell them yours."),
            ("Play \u201cCan you find?\u201d", "Use the find-it page near the end of each book. Go slow and let them win."),
            ("Say \u201cI don't know\u201d", "You don't need the answers. Wonder out loud together. That's the whole point.")]
    t = "\n".join(f'<div class="tip"><h3>{h}</h3><p>{p}</p></div>' for h, p in tips)
    body = f"""
<section class="hero inner-hero"><div class="wrap">
  <div>
  <h1>Read Together</h1>
  <p class="lede">Some small ideas for bedtime, from one parent to another. None of this is homework. It's just ways to make the moment last a little longer.</p>
  </div>
  <div class="hero-art">{critter('frog', 'at-tr')}<img class="art" src="images/b4-page2.jpg" alt="Peanut in her yellow raincoat finding a green frog under a leaf" width="1000" height="935"></div>
</div></section>
{read_aloud()}
<section><div class="wrap"><h2 class="tips-h">More little ideas</h2><div class="tips">{t}</div></div></section>

<section class="section"><div class="wrap printables">
  <img class="art" src="images/b1-crab.jpg" alt="Peanut on the reef meeting a red crab" width="1000" height="1000" loading="lazy">
  <div>
    <h2>Free colouring pages</h2>
    <p>Colouring pages made from the book art are on the way, one for every book. Each comes with a little question to talk about while you colour.</p>
    <ul class="list">
      <li><strong>The Sea Set:</strong> the red crab and blue star, the biggest and smallest things from Poppy's boat, and a shape hunt in the rock pool</li>
      <li><strong>The Wild Australia Set:</strong> a frog UNDER a leaf, a day-and-night camp scene, and a ladybird to count the spots on</li>
      <li><strong>The Out and About Set:</strong> zoo opposites, a five senses walk, and a rainbow after the rain</li>
    </ul>
    <p>They're coming soon, along with the letters from Peanut's Dad.</p>
  </div>
</div></section>
{signup("Get the colouring pages first")}"""
    return page("read-together.html", "Read Together",
                "Simple read-aloud ideas for parents and grandparents, plus free colouring pages from the Peanut Wants to Know books.",
                body)


def share():
    opts = "".join(f'<option value="{b["title"]}">{b["title"]}</option>' for b in BOOKS if b["status"] == "ready")
    reviews = "".join(f'<li>{b["title"]}: <a class="link-btn" data-review="{b["id"]}">Review on Amazon</a></li>' for b in BOOKS if b["status"] == "ready")
    story_form = """  <form class="feedback-form" novalidate>
    <div class="row">
      <div class="field"><label for="fb-name">Your first name</label><input id="fb-name" name="name" type="text" required autocomplete="given-name"></div>
      <div class="field"><label for="fb-town">Your town (optional)</label><input id="fb-town" name="town" type="text" autocomplete="address-level2"></div>
    </div>
    <div class="field"><label for="fb-email">Email, so I can reply</label><input id="fb-email" name="email" type="email" required autocomplete="email"></div>
    <div class="field"><label for="fb-book">Which book?</label>
      <select id="fb-book" name="book"><option value="">Choose a book</option>OPTS<option value="More than one">More than one</option></select></div>
    <div class="field"><label for="fb-msg">Your story</label><textarea id="fb-msg" name="message" rows="6" required></textarea></div>
    <label class="check" for="fb-quote"><input id="fb-quote" name="may_quote" type="checkbox"> You can share my words on this website with my first name and town.</label>
    <button class="btn" type="submit">Send to Peanut's Dad</button>
    <p class="form-msg" role="status" aria-live="polite"></p>
    <p class="fine">Please don't include your child's full name or photos. See our <a href="privacy.html">privacy policy</a>.</p>
  </form>
""".replace("OPTS", opts)
    story_soon = f"""  <div class="soon-card">
    <span class="chip making">Coming soon</span>
    <h2>Story sharing opens soon</h2>
    <p>A form to send in your family's reading moments is on its way. Until then, I'd love to hear from you by email at <strong>{EMAIL_SHOW}</strong>.</p>
    <p class="fine">Please don't include your child's full name or photos.</p>
  </div>"""
    story_box = story_form if FORMS_LIVE else story_soon
    story_box = story_form if FORMS_LIVE else ""
    body = f"""
<section class="hero inner-hero"><div class="wrap">
  <div>
  <h1>Say hello</h1>
  <p class="lede">Did your little one shout along with Peanut? Spot the grown-ups' traces? Ask for it again and again? I'd love to hear about it. Every message gets read, by me.</p>
  <div class="contact-card">
    <p class="kicker">Email Peanut's Dad</p>
    <p class="contact-email"><a href="mailto:{EMAIL}">{EMAIL_SHOW}</a></p>
    <button class="btn alt copy-email" type="button" data-email="{EMAIL}">Copy the address</button>
  </div>
  </div>
  <div class="hero-art">{critter('dolphin', 'at-tr')}<img class="art" src="images/b2-page1.jpg" alt="Peanut on Poppy's boat waving at two leaping dolphins" width="1000" height="908"></div>
</div></section>

<section class="section tight"><div class="wrap">
  <div class="why-write">
    <div class="tip"><h3>Your reading moments</h3><p>The line they shout, the page they always turn back to, the grown-up they spotted. Once story sharing opens, I'd love to show some here, but only with your permission.</p></div>
    <div class="tip"><h3>Schools, libraries and groups</h3><p>Reading Peanut with a class, a playgroup or a library story time? Get in touch about copies for your group.</p></div>
    <div class="tip"><h3>Anything else</h3><p>A question about the books, a kind word, or a spelling mistake I missed. All welcome.</p></div>
  </div>
  <p class="fine">Please don't include your child's full name or photos. See the <a href="privacy.html">privacy policy</a>.</p>
</div></section>
<section class="reviews-wrap" hidden><div class="wrap">
  <h2>Leaving a review</h2>
  <p>If a book found a place on your shelf, an honest review on Amazon helps other parents find it. It means a lot to a small, home-made series.</p>
  <ul class="list">{reviews}</ul>
</div></section>
{story_box}"""
    return page("contact.html", "Contact",
                "Get in touch with Peanut's Dad: share your family's reading moments, ask about copies for schools and libraries, or just say hello.",
                body)


def not_found():
    body = f"""
<section class="hero inner-hero"><div class="wrap">
  <div>
    <p class="kicker">Page not found</p>
    <h1>Who is that? <span class="pinkword">I want to know!</span></h1>
    <p class="lede">Peanut looked everywhere, under every rock and behind every tree, but this page isn't here. It may have moved, or the link might have a little typo.</p>
    <div class="actions"><a class="btn" href="/index.html">Go to the home page</a> <a class="btn alt" href="/books.html">See the books</a></div>
  </div>
  <div class="hero-art">{critter('crab', 'at-tr', '/')}<img class="art" src="/images/b3-page1.jpg" alt="Peanut crouching by a rock pool, peeking at a little crab" width="1000" height="888"></div>
</div></section>"""
    # absolute paths, because GitHub shows this page at whatever address was mistyped
    return page("404.html", "Page not found", "This page isn't here.", body, root="/")


def privacy():
    body = f"""
<section class="page-head"><div class="wrap narrow">
  <h1>Privacy</h1>
  <p class="lede">Short version: we only collect what we need to write back to you, we never sell it, and we never collect information about children.</p>
  <h2>Who we are</h2>
  <p>This website is run by Peanut's Dad Books, the publisher of the Peanut Wants to Know picture books. You can reach us at {EMAIL}.</p>
  <h2>What we collect</h2>
  <ul class="list">
    <li><strong>Letters from Peanut's Dad:</strong> your first name (optional) and email, and the fact that you said yes to emails.</li>
    <li><strong>Story sharing (on the Contact page, once it opens):</strong> your first name, email, town if you give it, which book, your message, and whether we may quote you.</li>
  </ul>
  <p>The books and this site are for families. We never ask for a child's name, age, photo or any other details about a child. Please don't send them.</p>
  <h2>How we use it</h2>
  <p>To send the emails you asked for, to reply to your message, and, only if you tick the box, to show your words on this site with your first name and town. You can ask us to take them down at any time.</p>
  <h2>Who else sees it</h2>
  <p>Our email service and form service store the details on our behalf. Some of these services keep data outside Australia. We don't sell, rent or share your details with anyone else. Buying a book happens on Amazon, under Amazon's own privacy policy.</p>
  <h2>Your choices</h2>
  <p>Every email has an unsubscribe link. You can ask to see, correct or delete what we hold about you by emailing us, and we'll reply within 30 days. If you're not happy with how we've handled your information, you can contact the Office of the Australian Information Commissioner at oaic.gov.au.</p>
  <h2>No tracking</h2>
  <p>This site doesn't use advertising trackers, analytics or third-party cookies, and the fonts and pictures are served from the site itself. Browsing it doesn't share anything about you with anyone.</p>
  <p class="fine">Last updated December 2026.</p>
</div></section>"""
    return page("privacy.html", "Privacy",
                "How Peanut's Dad Books handles the details you share on this website.", body)


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC, DIST)
    pages = {"index.html": home(), "books.html": books(), "letter.html": letter(),
             "meet-peanut.html": meet(), "read-together.html": read_together(),
             "contact.html": share(), "privacy.html": privacy()}
    for b in BOOKS:
        pages[b["href"]] = book_page(b)
    not_found_html = not_found()
    (DIST / "books").mkdir(exist_ok=True)
    (DIST / "404.html").write_text(not_found_html, encoding="utf-8")
    (DIST / "share.html").write_text('<!DOCTYPE html><meta charset="utf-8"><title>Contact | Peanut Wants to Know</title>'
                                     '<meta http-equiv="refresh" content="0; url=contact.html"><link rel="canonical" href="' + SITE + '/contact.html">'
                                     '<a href="contact.html">Contact Peanut\'s Dad</a>', encoding="utf-8")
    for name, html in pages.items():
        (DIST / name).write_text(html, encoding="utf-8")
    # sitemap for search engines
    urls = "".join(f"<url><loc>{SITE}/{'' if n == 'index.html' else n}</loc></url>" for n in pages)
    (DIST / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>')
    (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (DIST / "CNAME").write_text(SITE.split("//")[1] + "\n")
    (DIST / ".nojekyll").write_text("")
    # remove working files that shouldn't be published
    for junk in ("australia_path.txt", "map-painted.jpg"):
        (DIST / "images" / junk).unlink(missing_ok=True)
    print("built:", len(pages), "pages")


if __name__ == "__main__":
    main()
