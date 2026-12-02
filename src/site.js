/* Peanut Wants to Know: site settings and small behaviours.
   ---------------------------------------------------------------
   SETTINGS: the only part that changes at launch.
   - Paste each Amazon link when the book goes live. Empty = "Coming soon".
   - Paste the form endpoints once MailerLite and Formspree are set up.
   --------------------------------------------------------------- */
const PWTK = {
  amazon: {
    b1: { au: "", us: "" },   // Colours on the Reef
    b2: { au: "", us: "" },   // Out on Poppy's Boat
    b3: { au: "", us: "" },   // The Rock Pool
    b4: { au: "", us: "" },   // The Daintree Rainforest
    b5: { au: "", us: "" },   // Outback Camping
    b6: { au: "", us: "" },   // The Flower Farm
    b7: { au: "", us: "" },   // Peanut at the Zoo
    b8: { au: "", us: "" },   // The Murray River
    b9: { au: "", us: "" },   // A Rainy Day
    b10: { au: "", us: "" },  // A Long Line of Love
  },
  // Amazon "write a review" links, same pattern as above
  review: { b1: "", b2: "", b3: "", b4: "", b5: "", b6: "", b7: "", b8: "", b9: "", b10: "" },
  signupEndpoint: "",   // MailerLite form action URL
  feedbackEndpoint: "", // Formspree form URL
};

/* Buy blocks: <div data-buy="b1">. With no Amazon link yet, one quiet "Coming to Amazon" line shows.
   Paste a link above and the buy buttons appear, and the book's "Coming soon" tag disappears. */
document.querySelectorAll("[data-book][data-store]").forEach((a) => {
  const url = (PWTK.amazon[a.dataset.book] || {})[a.dataset.store];
  if (url) { a.href = url; a.rel = "noopener"; } else { a.remove(); }
});
document.querySelectorAll("[data-buy]").forEach((box) => {
  const links = PWTK.amazon[box.dataset.buy] || {};
  if (links.au || links.us) {
    box.querySelector(".buy-live").hidden = false;
    box.querySelector(".buy-soon").hidden = true;
  }
});
document.querySelectorAll("[data-soon]").forEach((chip) => {
  const links = PWTK.amazon[chip.dataset.soon] || {};
  if (links.au || links.us) chip.remove();
});

/* Phone menu */
const menuBtn = document.querySelector(".menu-btn");
if (menuBtn) {
  menuBtn.addEventListener("click", () => {
    const open = menuBtn.getAttribute("aria-expanded") !== "true";
    menuBtn.setAttribute("aria-expanded", String(open));
    document.body.classList.toggle("nav-open", open);
  });
}
/* Header gets a soft shadow once you scroll */
const head = document.querySelector(".site-head");
const onScroll = () => head && head.classList.toggle("scrolled", window.scrollY > 8);
window.addEventListener("scroll", onScroll, { passive: true }); onScroll();

/* The Books: set filter tabs */
const tabs = document.querySelectorAll(".tab[data-filter]");
tabs.forEach((t) => t.addEventListener("click", (e) => {
  e.preventDefault();
  const f = t.dataset.filter;
  tabs.forEach((x) => x.setAttribute("aria-pressed", String(x === t)));
  document.querySelectorAll(".set-section[data-set]").forEach((s) => {
    s.hidden = f !== "all" && s.dataset.set !== f;
    s.classList.add("in");
  });
}));
if (location.hash.startsWith("#set-")) {
  const t = document.querySelector(`.tab[data-filter="${location.hash.slice(5)}"]`);
  if (t) t.click();
}

/* Gentle fade-in as sections scroll into view */
const reveals = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const io = new IntersectionObserver((entries) => entries.forEach((en) => {
    if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
  }), { rootMargin: "0px 0px -8% 0px" });
  reveals.forEach((r) => io.observe(r));
} else {
  reveals.forEach((r) => r.classList.add("in"));
}

document.querySelectorAll("[data-review]").forEach((a) => {
  const url = PWTK.review[a.dataset.review];
  if (url) { a.href = url; a.rel = "noopener"; }
  else { a.setAttribute("aria-disabled", "true"); a.removeAttribute("href"); a.textContent = "Reviews open when the book is live"; }
});

/* Forms post to the endpoint when one is set. Until then they say so plainly. */
function wireForm(form, endpoint, okText) {
  const msg = form.querySelector(".form-msg");
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (!form.reportValidity()) return;
    if (!endpoint) {
      msg.textContent = "This form isn't connected yet. It goes live with the website launch.";
      return;
    }
    msg.textContent = "Sending...";
    try {
      const res = await fetch(endpoint, { method: "POST", body: new FormData(form), headers: { Accept: "application/json" } });
      if (!res.ok) throw new Error(res.status);
      form.reset();
      msg.textContent = okText;
    } catch (err) {
      msg.textContent = "Sorry, that didn't go through. Please try again, or email us instead.";
    }
  });
}
document.querySelectorAll("form.signup-form").forEach((f) =>
  wireForm(f, PWTK.signupEndpoint, "Thanks! Check your inbox to confirm, and your free printables will follow."));
document.querySelectorAll("form.feedback-form").forEach((f) =>
  wireForm(f, PWTK.feedbackEndpoint, "Thank you! Peanut's Dad reads every one."));

const y = document.getElementById("year");
if (y) y.textContent = new Date().getFullYear();

/* Creatures: they pop in and wiggle when they scroll into view.
   Tap one and it wiggles again and says who it is, like Peanut would. */
const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
const critters = document.querySelectorAll(".critter");
if ("IntersectionObserver" in window && !calm) {
  const co = new IntersectionObserver((entries) => entries.forEach((en) => {
    if (en.isIntersecting) {
      const el = en.target;
      setTimeout(() => el.classList.add("in"), 120 + Math.random() * 380);
      co.unobserve(el);
    }
  }), { rootMargin: "0px 0px -12% 0px" });
  critters.forEach((c) => co.observe(c));
} else {
  critters.forEach((c) => c.classList.add("in"));
}
critters.forEach((c) => c.addEventListener("click", () => {
  c.classList.remove("wiggle", "talk");
  void c.offsetWidth; // restart the animation
  c.classList.add("wiggle", "talk");
  clearTimeout(c._t);
  c._t = setTimeout(() => c.classList.remove("talk"), 2400);
}));

/* A look inside: tap a page to open it full size, then swipe or use the arrows */
const lb = document.querySelector(".lightbox");
const peeks = [...document.querySelectorAll(".peek")];
if (lb && peeks.length && lb.showModal) {
  const track = lb.querySelector(".lb-track");
  track.innerHTML = peeks.map((f) => {
    const img = f.querySelector("img");
    const where = f.querySelector(".peek-where");
    const verse = f.querySelector(".verse");
    return `<figure class="lb-slide"><img src="${img.getAttribute("src")}" alt="${img.alt}">` +
      `<figcaption><span class="peek-where">${where ? where.textContent : ""}</span>` +
      `<span class="verse">${verse ? verse.innerHTML : ""}</span></figcaption></figure>`;
  }).join("");
  const slides = [...track.children];
  const go = (i) => slides[Math.max(0, Math.min(slides.length - 1, i))].scrollIntoView({ behavior: calm ? "auto" : "smooth", inline: "start", block: "nearest" });
  const current = () => Math.round(track.scrollLeft / track.clientWidth);
  peeks.forEach((f, i) => f.querySelector(".zoom").addEventListener("click", () => {
    lb.showModal(); document.body.classList.add("lb-open");
    requestAnimationFrame(() => { track.scrollLeft = i * track.clientWidth; });
  }));
  lb.querySelector(".lb-prev").addEventListener("click", () => go(current() - 1));
  lb.querySelector(".lb-next").addEventListener("click", () => go(current() + 1));
  lb.querySelector(".lb-close").addEventListener("click", () => lb.close());
  lb.addEventListener("close", () => document.body.classList.remove("lb-open"));
  lb.addEventListener("click", (e) => { if (e.target === lb) lb.close(); });
  lb.addEventListener("keydown", (e) => {
    if (e.key === "ArrowRight") go(current() + 1);
    if (e.key === "ArrowLeft") go(current() - 1);
  });
}

/* Contact: copy the email address (mail links don't open for everyone) */
document.querySelectorAll(".copy-email").forEach((b) => b.addEventListener("click", async () => {
  try { await navigator.clipboard.writeText(b.dataset.email); b.textContent = "Copied!"; }
  catch (e) { b.textContent = b.dataset.email; }
  setTimeout(() => { b.textContent = "Copy the address"; }, 2500);
}));
/* Review links only show once at least one book has one */
const rw = document.querySelector(".reviews-wrap");
if (rw && Object.values(PWTK.review).some(Boolean)) {
  rw.hidden = false;
  rw.querySelectorAll("li").forEach((li) => { if (li.querySelector("[aria-disabled]")) li.remove(); });
}

/* Help me choose: two taps, two books. One for the grown-up reading it, one for what they'd like to learn. */
document.querySelectorAll(".chooser").forEach((box) => {
  const dataEl = box.closest("section").querySelector("#chooser-data");
  if (!dataEl) return;
  const data = JSON.parse(dataEl.textContent);
  const steps = [...box.querySelectorAll(".ch-step")];
  const dots = [...box.querySelectorAll(".ch-dots span")];
  const result = box.querySelector(".ch-result");
  let picks = [];
  const show = (i) => {
    steps.forEach((s, k) => { s.hidden = k !== i; });
    dots.forEach((d, k) => d.classList.toggle("on", k <= i));
  };
  const esc = (t) => String(t).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const lower = (t) => ({ "weather": "the weather", "five senses": "the five senses" })[t.toLowerCase()] || t.toLowerCase();
  const card = (b, tag, why) =>
    `<a class="ch-pick" href="${esc(b.href)}"><img src="${esc(b.img)}" alt="Front cover of ${esc(b.title)}" width="600" height="600">` +
    `<span><span class="ch-tag">${esc(tag)}</span><strong>${esc(b.title)}</strong><span class="ch-why">${why}</span>` +
    `<span class="chip making">Coming ${esc(b.when)}</span></span></a>`;
  const finish = () => {
    const reader = data.readers[picks[0]], lesson = data.lessons[picks[1]];
    const learnId = lesson.book;
    // the reader's book: their first book that isn't already the learning pick
    const readId = reader.books.find((id) => id !== learnId) || reader.books[0];
    const learn = data.books[learnId], read = data.books[readId];
    const who = reader.label === "The whole family" ? "the whole family" : reader.label;
    const inIt = { "Mummy or Daddy": "Mummy and Daddy are", "Poppy": "Poppy is", "Nanny": "Nanny is", "Grandma": "Grandma is" }[reader.label];
    const alsoWho = reader.books.includes(learnId) && inIt ? ` ${inIt} in this one too.` : "";
    steps.forEach((s) => { s.hidden = true; });
    result.hidden = false;
    result.innerHTML =
      `<p class="kicker">Peanut's two picks for you</p><div class="ch-picks">` +
      card(read, `For ${who}`, `Read ${esc(read.with)}. ${esc(read.title)} is all about ${esc(lower(read.lesson))}.`) +
      card(learn, `For learning ${lower(lesson.label)}`, `A whole book about ${esc(lower(lesson.label))}, read ${esc(learn.with)}.`) +
      `</div><div class="actions"><button class="btn alt ch-again" type="button">Start again</button></div>`;
    dots.forEach((d) => d.classList.add("on"));
    result.querySelector(".ch-again").addEventListener("click", () => { picks = []; result.hidden = true; show(0); steps[0].querySelector("button").focus(); });
  };
  steps.forEach((s, i) => s.querySelectorAll(".ch-opt").forEach((b) => b.addEventListener("click", () => {
    picks[i] = Number(b.dataset.i);
    s.querySelectorAll(".ch-opt").forEach((x) => x.classList.toggle("picked", x === b));
    setTimeout(() => {
      if (i + 1 < steps.length) { show(i + 1); steps[i + 1].querySelector("button").focus(); } else { finish(); }
    }, 220);
  })));
  show(0);
});

/* Read Together: "Read it with me" steps through a verse one line at a time, showing that line's cue */
document.querySelectorAll(".ra-card").forEach((card) => {
  const lines = [...card.querySelectorAll(".ra-line")];
  const step = card.querySelector(".ra-step"), reset = card.querySelector(".ra-reset");
  let at = -1;
  card.classList.add("ra-ready");
  const show = () => {
    lines.forEach((l, k) => { l.classList.toggle("now", k === at); l.classList.toggle("done", k < at); });
    step.textContent = at < 0 ? "Read it with me" : at < lines.length - 1 ? "Next line" : "All done!";
    step.disabled = at >= lines.length - 1;
    reset.hidden = at < 0;
  };
  step.addEventListener("click", () => { if (at < lines.length - 1) { at += 1; card.classList.add("stepping"); show(); } });
  reset.addEventListener("click", () => { at = -1; card.classList.remove("stepping"); show(); step.focus(); });
  show();
});
