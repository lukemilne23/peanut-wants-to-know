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
