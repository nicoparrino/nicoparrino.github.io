// One band open at a time (for browsers without <details name>), section links, and the "Sea & jazz" button.
document.querySelectorAll('details[name="bands"]').forEach((d, _, all) =>
  d.addEventListener('toggle', () => { if (d.open) all.forEach((o) => { if (o !== d) o.open = false; }); }));

// a link to a band opens it first, so the browser then scrolls to the right place
const openBand = (hash) => { const d = hash && document.querySelector(`${hash} > details[name="bands"]`); if (d) d.open = true; return d; };
document.querySelectorAll('.jump a').forEach((a) => a.addEventListener('click', () => openBand(a.hash)));
// same for an address that already names a band, and for the browser's back and forward
const followHash = () => { if (/^#[a-z][\w-]*$/i.test(location.hash) && openBand(location.hash)) document.querySelector(location.hash).scrollIntoView(); };
addEventListener('hashchange', followHash); followHash();

// iPhone Safari paints its bars with the page background: sea at the top, sand in between, woods at the bottom
const hero = document.querySelector('.hero'), tail = document.querySelector('.tail');
if (hero && tail) {
  const seen = new Map();
  const io = new IntersectionObserver((es) => {
    es.forEach((e) => seen.set(e.target, e.isIntersecting));
    document.documentElement.style.backgroundColor = seen.get(hero) ? '#AFCDD4' : seen.get(tail) ? '#E5EBDA' : '#F7F2E5';
  });
  io.observe(hero); io.observe(tail);
}

const btn = document.querySelector('.sound');
// Alt+J (Option+J on a Mac) from anywhere on the page; e.code, because Option changes the typed letter
btn && document.addEventListener('keydown', (e) => {
  if (e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.repeat && e.code === 'KeyJ') { e.preventDefault(); btn.click(); }
});
let snd = null;
btn && btn.addEventListener('click', () => {
  if (snd) { clearInterval(snd.t); snd.au.pause(); snd.ctx.close(); snd = null; btn.setAttribute('aria-pressed', 'false'); return; }
  const A = window.AudioContext || window.webkitAudioContext; if (!A) return;
  const ctx = new A(), now = ctx.currentTime, R = Math.random;
  const out = ctx.createGain(); out.gain.setValueAtTime(0, now); out.gain.linearRampToValueAtTime(0.9, now + 2); out.connect(ctx.destination);
  // surf: band-passed noise swelling and drawing back, every 6.5-10 s
  const nb = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate), nd = nb.getChannelData(0);
  for (let i = 0; i < nd.length; i++) nd[i] = R() * 2 - 1;
  const noise = () => { const n = ctx.createBufferSource(); n.buffer = nb; n.loop = true; return n; };
  const filt = (type, f, q) => { const b = ctx.createBiquadFilter(); b.type = type; b.frequency.value = f; if (q) b.Q.value = q; return b; };
  const crash = ctx.createGain(), back = ctx.createGain(); crash.gain.value = 0; back.gain.value = 0;
  const cf = filt('bandpass', 700, 0.6), bf = filt('highpass', 2500), bl = filt('lowpass', 7000), n1 = noise(), n2 = noise();
  n1.connect(cf); cf.connect(crash); crash.connect(out); n2.connect(bf); bf.connect(bl); bl.connect(back); back.connect(out);
  n1.start(); n2.start(); n2.playbackRate.value = 0.93;
  const wave = (t) => {
    crash.gain.setTargetAtTime(0.5, t, 0.5); crash.gain.setTargetAtTime(0.0001, t + 1.4, 1.1);
    cf.frequency.setTargetAtTime(1100, t, 0.6); cf.frequency.setTargetAtTime(450, t + 1.4, 1.5);
    back.gain.setTargetAtTime(0.16, t + 1.6, 0.6); back.gain.setTargetAtTime(0.0001, t + 3, 1.4);
    bl.frequency.setTargetAtTime(7000, t + 1.6, 0.3); bl.frequency.setTargetAtTime(2500, t + 3, 1.5);
  };
  let wv = now + 0.3;
  const tick = () => { while (wv < ctx.currentTime + 3) { wave(wv); wv += 6.5 + R() * 3.5; } };
  // music, fading in
  const au = new Audio(btn.dataset.audio); au.loop = true; au.volume = 0; au.play().catch(() => {});
  let vol = 0; const fade = setInterval(() => { vol = Math.min(0.5, vol + 0.025); au.volume = vol; if (vol >= 0.5) clearInterval(fade); }, 150);
  tick(); snd = { ctx, au, t: setInterval(tick, 250) }; btn.setAttribute('aria-pressed', 'true');
});
