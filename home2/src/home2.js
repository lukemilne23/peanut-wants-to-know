/* Homepage draft 2: one loop drives the cover stage.
   Beats, in units of u (0 = top of the stage; each whole number is one painting):
     k+0.60 – k+0.95   painting k parts along its hand-cut edge; painting k+1 settles from 1.12
     k-0.12 – k+0.12   set k's words come in; its title letters bounce up
     k+0.02 – k+0.40   set k's covers fall out of the painting into the band, one after another
     k+0.62 – k+0.80   set k's words leave (the last set stays)
     0.45   – 0.70     the wordmark fades and the small hat appears in the header           */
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

  function render() {
    const r = stage.getBoundingClientRect();
    const vh = innerHeight;
    if (r.bottom < -vh || r.top > vh) return;
    const p = clamp(-r.top / Math.max(1, r.height - vh));
    const u = p * (N - 0.4);
    if (reduced && Math.abs(u - lastU) < 0.0004) return;
    lastU = u;
    const t = performance.now() / 1000;
    const fall = innerWidth < 768 ? 22 : 42;

    // Paintings part, the next one settles
    paints.forEach((el, k) => {
      const part = k < N - 1 ? smooth(range(u, k + 0.6, k + 0.95)) : 0;
      const [L, R] = el._halves;
      L.style.transform = part ? `translate3d(${-part * 60}%,0,0) rotate(${-part * 5}deg)` : '';
      R.style.transform = part ? `translate3d(${part * 60}%,0,0) rotate(${part * 5}deg)` : '';
      const settle = k === 0 ? 1 : out3(range(u, k - 0.4, k + 0.15));
      el.style.transform = `scale(${lerp(1.12, 1, settle)})`;
      el.style.visibility = part >= 0.999 || u < k - 0.45 ? 'hidden' : 'visible';
      // Creatures swim or fly across, faster than the painting moves (the near layer)
      el._crits.forEach((c, j) => {
        const x = range(u, k - 0.35 + j * 0.18, k + 0.9 + j * 0.18);
        const bob = reduced ? 0 : Math.sin(t * 2 + j) * 6;
        c.style.transform = `translate3d(${lerp(108, -30, x)}vw, ${bob}px, 0)`;
        c.style.top = j % 2 ? '14%' : '58%';
      });
    });

    // Badge text follows the painting in view
    const idx = clamp(Math.floor(u + 0.25), 0, N - 1);
    if (idx !== badgeIdx && BADGES[idx]) {
      badgeIdx = idx;
      badgeText.innerHTML = BADGES[idx];
      badge.classList.remove('pop'); void badge.offsetWidth; badge.classList.add('pop');
    }

    // Wordmark hands over to the header hat
    const m = 1 - range(u, 0.45, 0.7);
    mark.style.opacity = String(m);
    mark.style.transform = `translate3d(0, ${-(1 - m) * 30}px, 0)`;
    const on = u > 0.62;
    if (on !== topOn) { topOn = on; top.classList.toggle('on', on); }

    // The band: words in and out, letters bounce, covers fall into place
    blocks.forEach((b) => {
      const k = b._k;
      const tin = k === 0 ? 1 : out3(range(u, k - 0.2, k + 0.02));
      const tout = k === N - 1 ? 0 : range(u, k + 0.66, k + 0.8);
      const o = tin * (1 - tout);
      b.style.opacity = String(o);
      b.style.visibility = o > 0.01 ? 'visible' : 'hidden';
      b.style.transform = `translate3d(0, ${(1 - tin) * 28 - tout * 28}px, 0)`;
      if (k === 0) return;
      b._letters.forEach((l, i) => {
        const e = back(range(u, k - 0.2 + i * 0.014, k + 0.02 + i * 0.014));
        l.style.transform = e >= 1 ? '' : `translate3d(0, ${(1 - e) * 0.9}em, 0) rotate(${(1 - e) * -12}deg)`;
      });
      b._covers.forEach((c, i) => {
        const e = out3(range(u, k - 0.1 + i * 0.07, k + 0.22 + i * 0.07));
        c.style.transform = e >= 1 ? '' : `translate3d(0, ${-(1 - e) * fall}vh, 0) rotate(${(1 - e) * (i - 1) * 9}deg)`;
        c.style.opacity = String(clamp(e * 3));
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

  // Reveals below the stage
  const io = 'IntersectionObserver' in window ? new IntersectionObserver((es) => es.forEach((e) => {
    if (e.isIntersecting) { e.target.classList.add('is-in'); io.unobserve(e.target); }
  }), { rootMargin: '0px 0px -10% 0px' }) : null;
  document.querySelectorAll('[data-reveal]').forEach((el) => (io ? io.observe(el) : el.classList.add('is-in')));
})();
