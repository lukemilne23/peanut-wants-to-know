"""Builds the Peanut Wants to Know website from src/ into docs/ (what GitHub Pages publishes).
Run: python3 build.py
Every page shares one header and footer, so a change here updates the whole site."""
import pathlib, shutil

ROOT = pathlib.Path(__file__).parent
SRC, DIST = ROOT / "src", ROOT / "docs"  # GitHub Pages publishes the docs folder
SITE = "https://peanutwantstoknow.com"
EMAIL = "luke@peanutwantstoknow.com"   # public contact address (28 Nov: luke@ for now)
FORMS_LIVE = False  # 28 Nov: forms show "coming soon" until MailerLite and Formspree are set up

NAV = [
    ("index.html", "Home"),
    ("books.html", "The Books"),
    ("letter.html", "A Note from Peanut's Dad"),
    ("meet-peanut.html", "Meet Peanut"),
    ("read-together.html", "Read Together"),
    ("share.html", "Share Your Story"),
]

NOTE = [  # approved 27 Nov (D119), Books 1 to 9
    "These books started at our fish tank. My daughter would sit in her high chair right beside it, her eyes following every fish as it swam past the corals.",
    "I wanted more of those moments, sitting close and wondering about the world together, so I started writing them down.",
    "She's still little. I hope she grows up curious about everything, close to the people who love her, and sure that every question is worth asking.",
    "I wrote these books for her, and for every grown-up who wants that same moment with a little one. You don't need to know the answers. Just sit close, point at the pictures, and say, \u201cI want to know too.\u201d",
]

SETS = [
    dict(id="sea", name="The Sea Set", colour="#1F6F8B",
         intro="Peanut's first three adventures, all by the water: snorkelling the reef, out on Poppy's boat, and poking about the rock pools with Nanny."),
    dict(id="wild", name="The Wild Australia Set", colour="#B5643A",
         intro="Peanut heads inland: into the rainforest in her gumboots, camping under the outback stars, and out to a flower farm full of tiny things."),
    dict(id="out", name="The Out and About Set", colour="#4E8A3E",
         intro="Adventures closer to home: a day at the zoo, a bush walk along the river, and a rainy day at Nanny and Poppy's house."),
    dict(id="one", name="A book to keep", colour="#7A3558",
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

NOTE_LAST = [  # approved 27 Nov (D119), wording updated 1 Dec (D135), Book 10 only
    "This last book is a little different. It's about the people who love our children: the ones they know, and the ones they only just missed.",
    "Peanut will never meet Grumpy, Nanna Evie or Gran, but she'll grow up with what they left behind: hot chips after swimming, an old recipe book stuffed with clippings, tiles across the table with a cup of tea, and far too many presents at Christmas. They live on in the things we still do together.",
    "Bake the old recipes, tell the stories and play one more game before bed. One day your kids will pass them on too.",
    "I made these ten books so Peanut would grow up asking questions, knowing where she comes from, and feeling loved by a long line of people. I hope they do the same in your home.",
    "Thank you for reading with us.",
]


def cover(b, cls="cover", lazy=True):
    """Real cover if the image exists, otherwise a painted title card."""
    path = SRC / "images" / f"{b['id']}-cover.jpg"
    ld = ' loading="lazy"' if lazy else ""
    if path.exists():
        return f'<img class="{cls}" src="images/{b["id"]}-cover.jpg" alt="Front cover of {b["title"]}" width="900" height="900"{ld}>'
    colour = next(s["colour"] for s in SETS if s["id"] == b["set"])
    return (f'<div class="{cls} card-cover" style="--set:{colour}" role="img" aria-label="{b["title"]}, cover coming soon">'
            f'<img src="images/logo-icon.jpg" alt="" width="360" height="360"{ld}>'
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


def look_inside(b):
    items = INSIDE.get(b["id"], [])
    items = [it for it in items if (SRC / "images" / f"{b['id']}-page{it[0]}.jpg").exists()]
    if not items:
        return ""
    cards = "".join(f"""
      <figure class="peek">
        <img src="images/{b['id']}-page{n}.jpg" alt="A page from {b['title']}, {where.lower()}" width="1000" height="1000" loading="lazy">
        <figcaption><span class="peek-where">{where}</span><span class="verse">{'<br>'.join(verse_line(l) for l in lines)}</span></figcaption>
      </figure>""" for n, where, lines in items)
    return f'<div class="inside"><p class="look-label">A look inside</p><div class="peeks">{cards}</div></div>'


def look_inside_old(b):
    pages = [p for p in (1, 2) if (SRC / "images" / f"{b['id']}-page{p}.jpg").exists()]
    if not pages:
        return ""
    imgs = "".join(f'<img src="images/{b["id"]}-page{p}.jpg" alt="A page from {b["title"]}" width="1000" height="1000" loading="lazy">' for p in pages)
    return f'<p class="look-label">A look inside</p><div class="look">{imgs}</div>'


def status_chip(b):
    # 28 Nov (Luke): no "Finished" tag; only books still being made get a tag
    return "" if b["status"] == "ready" else '<span class="chip making">Coming soon</span>'



HAT_SVG = '<svg class="o" viewBox="0 0 40 40" aria-hidden="true"><circle cx="20" cy="24" r="14" fill="#2A9DB5"/><path d="M12 20c3-2 6 1 9-1s5 3 8 1" stroke="#8DBF6A" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M5 17c0-9 7-14 15-14s15 5 15 14c-5 2-25 2-30 0z" fill="#D6336C"/></svg>'


def page(slug, title, desc, body):
    nav = "\n".join(
        f'<a href="{href}"{" aria-current=\"page\"" if href == slug else ""}>{label}</a>' for href, label in NAV)
    full_title = "Peanut Wants to Know" if slug == "index.html" else f"{title} | Peanut Wants to Know"
    canon = SITE + "/" + ("" if slug == "index.html" else slug)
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
<meta property="og:image" content="{SITE}/images/og-card.jpg">
<meta property="og:type" content="website">
<link rel="icon" href="images/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Andika:wght@400;700&family=Fredoka:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
</head>
<body>
<a class="skip" href="#main">Skip to the content</a>
<header class="site-head">
  <div class="wrap">
    <a class="brand" href="index.html" aria-label="Peanut Wants to Know, home">
      <img class="wordmark" src="images/logo-wordmark.jpg" alt="Peanut Wants to Know" width="720" height="384">
    </a>
    <nav class="nav" aria-label="Main">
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
      <p><strong>Peanut Wants to Know</strong><br>Picture books by Peanut's Dad, published by Peanut's Dad Books.</p>
      <p class="fine">&copy; <span id="year">2026</span> Peanut's Dad Books. Written in Australia.</p>
    </div>
    <nav aria-label="Footer">
      <a href="books.html">The Books</a>
      <a href="letter.html">A Note from Peanut's Dad</a>
      <a href="share.html">Contact</a>
      <a href="privacy.html">Privacy</a>
    </nav>
  </div>
</footer>
<script src="site.js"></script>
</body>
</html>
"""


def buy_buttons(b, cls="btn alt"):
    return (f'<div class="actions buy"><a class="{cls}" data-book="{b["id"]}" data-store="au">Buy on Amazon.com.au</a>'
            f'<a class="{cls}" data-book="{b["id"]}" data-store="us">Buy on Amazon.com</a></div>')


def signup(heading="Letters from Peanut's Dad", text=None):
    text = text or ("Every now and then I'll send a short note: when a new book is ready, a free colouring page "
                    "from the art, and a read-together idea for the week. No more than once a month, and you can leave any time.")
    if not FORMS_LIVE:
        return f"""
<section class="section"><div class="wrap">
  <div class="signup">
    <div>
      <h2>{heading}</h2>
      <p>{text}</p>
    </div>
    <div class="soon-card">
      <span class="chip making">Coming soon</span>
      <h3>The letters start soon</h3>
      <p>Sign-ups open shortly. In the meantime, you're welcome to say hello at <strong>{EMAIL}</strong>.</p>
    </div>
  </div>
</div></section>"""
    return f"""
<section class="section"><div class="wrap">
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


def letter_block(note=None, heading="A note from Peanut's Dad", hid="letter-h", sign="", kicker=""):
    paras = "\n".join(f"<p>{p}</p>" for p in (note or NOTE))
    k = f'<p class="letter-kicker">{kicker}</p>' if kicker else ""
    return f"""
<article class="letter" aria-labelledby="{hid}">
  <img class="letter-icon" src="images/logo-icon.jpg" alt="" width="360" height="360">
  {k}<h2 id="{hid}">{heading}</h2>
  {paras}
  <p class="letter-sign">{sign + "<br>" if sign else ""}<span>Peanut's Dad</span></p>
</article>"""


# ---------------- Pages ----------------

def home():
    def mini(b):
        return f"""
        <a class="mini" href="books.html#{b['id']}">
          {cover(b, 'cover')}
          <span class="mini-title">{b['title']}</span>
          <span class="mini-meta"><span class="badge">{b['lesson']}</span> {status_chip(b)}</span>
        </a>"""
    sets = "\n".join(f"""
    <div class="set-block">
      <div class="set-head"><h3>{st['name']}</h3><p>{st['intro']}</p></div>
      <div class="minis{' single' if len(BY_SET[st['id']]) == 1 else ''}">{''.join(mini(b) for b in BY_SET[st['id']])}</div>
    </div>""" for st in SETS)
    body = f"""
<section class="hero"><div class="wrap">
  <div>
    <p class="kicker">Rhyming picture books for ages 2 to 5</p>
    <h1>Every question is <span class="pinkword">worth asking.</span></h1>
    <p class="lede">Ten picture books I made for my daughter, for us to sit close and wonder about the world together. Now I'm sharing them with every family who wants those same moments.</p>
    <div class="actions">
      <a class="btn" href="letter.html">Read my note</a>
      <a class="btn alt" href="books.html">See the books</a>
    </div>
  </div>
  <div class="cover-stack" aria-label="Three of the book covers">
    <img src="images/b4-cover.jpg" alt="The Daintree Rainforest cover" width="900" height="900">
    <img src="images/b6-cover.jpg" alt="The Flower Farm cover" width="900" height="900">
    <img src="images/b1-cover.jpg" alt="Colours on the Reef cover" width="900" height="900">
  </div>
</div></section>

<section class="sea"><div class="wrap">
  <div class="sea-head">
    <h2>Ten books, three sets, and one to keep</h2>
    <p>Each set has a book with Mummy and Daddy and books with the grandparents, so there's one for every grown-up who reads with Peanut. And in every book she asks the question every small child asks, again and again: <span class="peanut-says refrain">Who is that? I want to <span class="know"><span>K</span><span>N</span><span>O</span><span>W</span><span>!</span></span></span></p>
  </div>
  {sets}
</div></section>

<section class="section"><div class="wrap letter-wrap">
{letter_block()}
</div></section>

<section class="section tight"><div class="wrap">
  <h2>Made for reading out loud</h2>
  <div class="trio">
    <div class="item"><h3>A rhyme that bounces</h3><p>Short, singable lines that little ones learn by heart, so they can "read" along before they can read.</p></div>
    <div class="item"><h3>One small lesson</h3><p>Colours, shapes, opposites, the weather, the five senses. Each book teaches one idea and never feels like a lesson.</p></div>
    <div class="item"><h3>Grown-ups hiding in plain sight</h3><p>You never see Mummy, Daddy, Poppy, Nanny or Grandma's faces, only their traces: a hand, big shoes, round sunglasses. Ask your child who they think it is.</p></div>
  </div>
</div></section>
{signup()}"""
    return page("index.html", "Home",
                "Peanut Wants to Know: ten rhyming picture books for ages 2 to 5, written by a dad for his daughter.",
                body)


def book_row(b):
    action = buy_buttons(b) if b["status"] == "ready" else (
        '<p class="soon">This one is still being made, and it\'s coming soon.</p>')
    st = next(x for x in SETS if x["id"] == b["set"])
    label = st["name"] if b["set"] != "one" else "A book to keep"
    return f"""
  <article class="book-row" id="{b['id']}">
    <div>{cover(b)}</div>
    <div>
      <p class="kicker">{label}, Book {b['n']} {status_chip(b)}</p>
      <h3 class="row-title">{b['title']}</h3>
      <p class="blurb">{b['lead']}<br><span class="shout">{b['shout']}</span></p>
      <p>{b['more']}</p>
      <dl class="facts">
        <dt>Learning</dt><dd>{b['lesson']}</dd>
        <dt>Reading with</dt><dd>{b['grownup'].replace('with ', '')}</dd>
        <dt>Ages</dt><dd>2 to 5</dd>
      </dl>
      {action}
    </div>
    {look_inside(b)}
  </article>"""


def books():
    jump = " · ".join(f'<a href="#set-{st["id"]}">{st["name"]}</a>' for st in SETS)
    sets = "\n".join(f"""
<section class="set-section" id="set-{st['id']}" style="--set:{st['colour']}"><div class="wrap">
  <div class="set-banner"><h2>{st['name']}</h2><p>{st['intro']}</p></div>
  {''.join(book_row(b) for b in BY_SET[st['id']])}
</div></section>""" for st in SETS)
    body = f"""
<section class="page-head"><div class="wrap">
  <h1>The Books</h1>
  <p class="lede">Each book follows Peanut on one small adventure with her grown-ups. Inside every book you'll find a "Can you find?" page, a moment for your little one to choose their favourite, and my note at the back.</p>
  <p class="jump">{jump}</p>
  <p class="fine">Every book is a 36-page paperback, 8.5 &times; 8.5 in. <em>A Long Line of Love</em> runs to 40 pages.</p>
</div></section>
{sets}
<section><div class="wrap">
  <aside class="callout">
    <h3>A book for every grandparent</h3>
    <p>Grandparents, these are made for you. There's a Poppy book, a Nanny book and a Grandma book, so you can give the one that's about you. Order through Amazon and send it straight to the grandkids.</p>
  </aside>
</div></section>
{signup()}"""
    return page("books.html", "The Books",
                "All ten Peanut Wants to Know books: the Sea Set, the Wild Australia Set, the Out and About Set, and A Long Line of Love.",
                body)


def letter():
    body = f"""
<section class="section"><div class="wrap letter-wrap">
{letter_block(kicker="At the back of every book")}
</div></section>
<section class="section tight"><div class="wrap narrow">
  <h2>Why I'm sharing them</h2>
  <p>I didn't set out to write books to sell. I wanted to make something special for my daughter, something that was ours. Somewhere along the way I realised the moment we share at bedtime isn't just ours. It's every parent's, and every grandparent's.</p>
    <p>The grown-ups only ever appear as hands, shoes and sunglasses, so every family reading can picture their own.</p>
  <p>If a book helps you find one of those moments with your own kids, that's the best thing it could do. <a href="share.html">I'd love to hear about it.</a></p>
</div></section>
<section class="section"><div class="wrap letter-wrap">
{letter_block(NOTE_LAST, heading="The last note", hid="letter-last", sign="Stay curious, and keep remembering.", kicker="From A Long Line of Love, Book 10")}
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
  <img class="art" src="images/traces.jpg" alt="Painted traces of the grown-ups: footprints, a big hand holding a small one, a stripy towel, thongs, round sunglasses on a bucket, and a black hat with a fishing rod" width="1000" height="1000" loading="lazy">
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


def read_together():
    tips = [("Let them say the line", "When you reach \u201cWho is that?\u201d, pause and let your little one finish it. Bigger voice each time."),
            ("Point before you read", "Look at the picture first. Ask what they can see, then turn to the words."),
            ("Hunt for the traces", "Who does the big hand belong to? Whose sunglasses are those? There's no wrong answer."),
            ("Choose a favourite", "Every book ends by asking which one YOU loved best. Ask, then tell them yours."),
            ("Play \u201cCan you find?\u201d", "Use the find-it page near the end of each book. Go slow and let them win."),
            ("Say \u201cI don't know\u201d", "You don't need the answers. Wonder out loud together. That's the whole point.")]
    t = "\n".join(f'<div class="tip"><h3>{h}</h3><p>{p}</p></div>' for h, p in tips)
    body = f"""
<section class="page-head"><div class="wrap">
  <h1>Read Together</h1>
  <p class="lede">Some small ideas for bedtime, from one parent to another. None of this is homework. It's just ways to make the moment last a little longer.</p>
</div></section>
<section><div class="wrap"><div class="tips">{t}</div></div></section>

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
    <p>A form to send in your family's reading moments is on its way. Until then, I'd love to hear from you by email at <strong>{EMAIL}</strong>.</p>
    <p class="fine">Please don't include your child's full name or photos.</p>
  </div>"""
    story_box = story_form if FORMS_LIVE else story_soon
    body = f"""
<section class="page-head"><div class="wrap">
  <h1>Share Your Story</h1>
  <p class="lede">Did your little one shout along with Peanut? Find the grown-ups' traces? Want to read it again and again? I'd love to hear about it. Every message gets read, by me.</p>
</div></section>

<section><div class="wrap share-grid">
  {story_box}

  <div>
    <h2>From families</h2>
    <div class="callout">
      <p>The first families are reading now. With their permission, their stories will appear here.</p>
    </div>
    <h3>Leaving a review</h3>
    <p>If a book found a place on your shelf, an honest review on Amazon helps other parents find it. It means a lot to a small, home-made series.</p>
    <ul class="list">{reviews}</ul>
    <h3>Anything else</h3>
    <p>For schools, libraries and everything else, email <strong>{EMAIL}</strong></p>
  </div>
</div></section>"""
    return page("share.html", "Share Your Story",
                "Tell Peanut's Dad about your family's reading moments, leave a review, or get in touch.",
                body)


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
    <li><strong>Share Your Story:</strong> your first name, email, town if you give it, which book, your message, and whether we may quote you.</li>
    <li><strong>Basic site statistics:</strong> pages viewed and rough location by country, with no advertising tracking.</li>
  </ul>
  <p>The books and this site are for families. We never ask for a child's name, age, photo or any other details about a child. Please don't send them.</p>
  <h2>How we use it</h2>
  <p>To send the emails you asked for, to reply to your message, and, only if you tick the box, to show your words on this site with your first name and town. You can ask us to take them down at any time.</p>
  <h2>Who else sees it</h2>
  <p>Our email service and form service store the details on our behalf. Some of these services keep data outside Australia. We don't sell, rent or share your details with anyone else. Buying a book happens on Amazon, under Amazon's own privacy policy.</p>
  <h2>Your choices</h2>
  <p>Every email has an unsubscribe link. You can ask to see, correct or delete what we hold about you by emailing us, and we'll reply within 30 days. If you're not happy with how we've handled your information, you can contact the Office of the Australian Information Commissioner at oaic.gov.au.</p>
  <p class="fine">Last updated November 2026.</p>
</div></section>"""
    return page("privacy.html", "Privacy",
                "How Peanut's Dad Books handles the details you share on this website.", body)


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    shutil.copytree(SRC, DIST)
    pages = {"index.html": home(), "books.html": books(), "letter.html": letter(),
             "meet-peanut.html": meet(), "read-together.html": read_together(),
             "share.html": share(), "privacy.html": privacy()}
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
    print("built:", ", ".join(pages))


if __name__ == "__main__":
    main()
