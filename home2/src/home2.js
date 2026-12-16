/* Homepage draft 2: one loop drives the cover stage.
   Each set gets a long, still hold, so wherever you stop scrolling the page looks finished.
   Beats, in units of u (0 = top of the stage; each whole number is one painting):
     k+0.60 – k+0.74   set k's words and covers fade out (the last set stays)
     k+0.64 – k+0.90   painting k parts along its hand-cut edge; the next painting settles
     k-0.26 – k-0.08   set k's words come in; its covers rise into place one after another
     k-0.08 – k+0.60   hold: nothing moves except one creature crossing the painting
     0.45   – 0.70     the wordmark fades and the small hat appears in the header          */
(() => {
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  const range = (v, a, b) => clamp((v - a) / (b - a));
  const lerp = (a, b, t) => a + (b - a) * t;
  const smooth = (t) => t * t * (3 - 2 * t);
  const out3 = (t) => 1 - (1 - t) ** 3;
  const back = (t) => { const c = 1.9; return 1 + (c + 1) * (t - 1) ** 3 + c * (t - 1) ** 2; };

  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const lenis = !reduced && window.Lenis ? new window.Lenis({ lerp: 0.09, smoothWheel: true, wheelMultiplier: 0.9 }) : null;

  const stage = document.getElementById('stage');
  const paints = [...stage.querySelectorAll('.paint')];
  const blocks = [...stage.querySelectorAll('.blk')];
  const badge = stage.querySelector('.badge');
  const badgeText = badge.querySelector('span');
  const mark = stage.querySelector('.mark');
  const top = document.querySelector('.top');
  const N = paints.length;
  const BADGES = window.PWTK_BADGES || [];

  paints.forEach((p, k) => {
    p.style.zIndex = String(N - k);
    p._halves = [...p.querySelectorAll('.half')];
    p._crits = [...p.querySelectorAll('.crit')];
  });
  blocks.forEach((b) => {
    b._k = Number(b.dataset.k);
    b._letters = [...b.querySelectorAll('.l')];
    b._covers = [...b.querySelectorAll('.drop')];
    b._letters.forEach((l, i) => l.style.setProperty('--i', i));
  });

  let lastU = -1, badgeIdx = 0, topOn = false;

  const phone = matchMedia('(max-width: 767px)');
  document.querySelectorAll('.bounce').forEach((w) => w.querySelectorAll('.l').forEach((l, i) => l.style.setProperty('--i', i)));

  function render() {
    if (phone.matches) {
      const on = scrollY > innerHeight * 0.6;
      if (on !== topOn) { topOn = on; top.classList.toggle('on', on); }
      return;
    }
    const r = stage.getBoundingClientRect();
    const vh = innerHeight;
    if (r.bottom < -vh || r.top > vh) return;
    const p = clamp(-r.top / Math.max(1, r.height - vh));
    const u = p * (N - 0.4);
    if (reduced && Math.abs(u - lastU) < 0.0004) return;
    lastU = u;
    const t = performance.now() / 1000;

    // Paintings part, the next one settles
    paints.forEach((el, k) => {
      const part = k < N - 1 ? out3(range(u, k + 0.64, k + 0.9)) : 0;
      el.classList.toggle('parting', part > 0 && part < 1);
      const [L, R] = el._halves;
      L.style.transform = part ? `translate3d(${-part * 60}%,0,0) rotate(${-part * 4}deg)` : '';
      R.style.transform = part ? `translate3d(${part * 60}%,0,0) rotate(${part * 4}deg)` : '';
      const settle = k === 0 ? 1 : out3(range(u, k - 0.4, k + 0.05));
      el.style.transform = `scale(${lerp(1.08, 1, settle)})`;
      el.style.visibility = part >= 0.999 || u < k - 0.45 ? 'hidden' : 'visible';
      // One creature crosses slowly along the bottom of the painting
      el._crits.forEach((c, j) => {
        const x = range(u, k - 0.3, k + 0.75);
        const bob = reduced ? 0 : Math.sin(t * 2 + j) * 5;
        c.style.transform = `translate3d(${lerp(104, -24, x)}vw, ${bob}px, 0)`;
      });
    });

    // Badge text follows the painting in view
    const idx = clamp(Math.floor(u + 0.3), 0, N - 1);
    if (idx !== badgeIdx && BADGES[idx]) {
      badgeIdx = idx;
      badgeText.innerHTML = BADGES[idx];
      if (!reduced) { badge.classList.remove('pop'); void badge.offsetWidth; badge.classList.add('pop'); }
    }

    // Wordmark hands over to the header hat
    const m = 1 - range(u, 0.45, 0.7);
    mark.style.opacity = String(m);
    mark.style.transform = `translate3d(0, ${-(1 - m) * 24}px, 0)`;
    const on = u > 0.62;
    if (on !== topOn) { topOn = on; top.classList.toggle('on', on); }

    // The band: one set at a time, a short fade between, then a long hold
    blocks.forEach((b) => {
      const k = b._k;
      const tin = k === 0 ? 1 : out3(range(u, k - 0.26, k - 0.08));
      const tout = k === N - 1 ? 0 : range(u, k + 0.6, k + 0.74);
      const o = tin * (1 - tout);
      b.style.opacity = String(o);
      b.style.visibility = o > 0.01 ? 'visible' : 'hidden';
      b.style.transform = o >= 0.999 ? '' : `translate3d(0, ${(1 - tin) * 14 - tout * 10}px, 0)`;
      if (k === 0) return;
      b._covers.forEach((c, i) => {
        const e = out3(range(u, k - 0.22 + i * 0.03, k - 0.06 + i * 0.03));
        c.style.opacity = String(e);
        c.style.transform = e >= 0.999 ? '' : `translate3d(0, ${(1 - e) * 18}px, 0) scale(${0.94 + 0.06 * e})`;
      });
    });
  }

  function loop(time) {
    lenis?.raf(time);
    render();
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);

  // In-page links glide
  document.querySelectorAll('a[href^="#"]').forEach((a) => a.addEventListener('click', (ev) => {
    const id = a.getAttribute('href');
    const el = id === '#top' ? 0 : document.querySelector(id);
    if (el == null) return;
    ev.preventDefault();
    if (lenis) lenis.scrollTo(el, { duration: 1.4 });
    else if (el === 0) scrollTo(0, 0); else el.scrollIntoView();
  }));

  // Phone sections: badge, creature and covers arrive as each set scrolls in
  const mio = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('is-in'); mio.unobserve(e.target); }
  }), { threshold: 0.3 }) : null;
  document.querySelectorAll('.mset').forEach((el) => (mio ? mio.observe(el) : el.classList.add('is-in')));

  // Reveals below the stage
  const io = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' }) : null;
  document.querySelectorAll('[data-reveal]').forEach((el) => (io ? io.observe(el) : el.classList.add('is-in')));
})();
