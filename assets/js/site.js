// --- bands ---

// One open at a time, also in browsers that ignore <details name>.
const bands = document.querySelectorAll('details[name="bands"]');
bands.forEach((band) => band.addEventListener('toggle', () => {
  if (band.open) bands.forEach((other) => { if (other !== band) other.open = false; });
}));

// A link to a band opens it first, so the browser scrolls to the right place.
function openBand(hash) {
  const band = /^#[a-z][\w-]*$/i.test(hash) && document.querySelector(`${hash} > details[name="bands"]`);
  if (band) band.open = true;
  return band;
}
document.querySelectorAll('.jump a').forEach((link) => link.addEventListener('click', () => openBand(link.hash)));

// Same for an address that already names a band, and for the browser's back and forward.
function followHash() {
  if (openBand(location.hash)) document.querySelector(location.hash).scrollIntoView();
}
addEventListener('hashchange', followHash);
followHash();

// --- iPhone Safari paints its bars with the page background: sea, then sand, then woods ---

const hero = document.querySelector('.hero');
const tail = document.querySelector('.tail');
if (hero && tail) {
  const visible = new Map();
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => visible.set(entry.target, entry.isIntersecting));
    document.documentElement.style.backgroundColor =
      visible.get(hero) ? '#AFCDD4' : visible.get(tail) ? '#E5EBDA' : '#F7F2E5';
  });
  observer.observe(hero);
  observer.observe(tail);
}

// --- "Sea & jazz" button ---

// Surf made of filtered noise: each wave crashes, then draws back. Returns the function that schedules one.
function createSurf(ctx, output) {
  const buffer = ctx.createBuffer(1, ctx.sampleRate * 3, ctx.sampleRate);
  const samples = buffer.getChannelData(0);
  for (let i = 0; i < samples.length; i++) samples[i] = Math.random() * 2 - 1;

  const noise = (rate) => {
    const source = ctx.createBufferSource();
    source.buffer = buffer;
    source.loop = true;
    source.playbackRate.value = rate;
    source.start();
    return source;
  };
  const filter = (type, frequency, Q = 1) => new BiquadFilterNode(ctx, { type, frequency, Q });

  const crash = new GainNode(ctx, { gain: 0 });
  const crashTone = filter('bandpass', 700, 0.6);
  noise(1).connect(crashTone).connect(crash).connect(output);

  const backwash = new GainNode(ctx, { gain: 0 });
  const backwashTone = filter('lowpass', 7000);
  noise(0.93).connect(filter('highpass', 2500)).connect(backwashTone).connect(backwash).connect(output);

  return (t) => {
    crash.gain.setTargetAtTime(0.5, t, 0.5);
    crash.gain.setTargetAtTime(0.0001, t + 1.4, 1.1);
    crashTone.frequency.setTargetAtTime(1100, t, 0.6);
    crashTone.frequency.setTargetAtTime(450, t + 1.4, 1.5);
    backwash.gain.setTargetAtTime(0.16, t + 1.6, 0.6);
    backwash.gain.setTargetAtTime(0.0001, t + 3, 1.4);
    backwashTone.frequency.setTargetAtTime(7000, t + 1.6, 0.3);
    backwashTone.frequency.setTargetAtTime(2500, t + 3, 1.5);
  };
}

// Starts surf and music, both fading in. Returns the function that stops them.
function playSound(musicUrl) {
  const ctx = new AudioContext();
  const output = new GainNode(ctx, { gain: 0 });
  output.gain.setValueAtTime(0, ctx.currentTime);
  output.gain.linearRampToValueAtTime(0.9, ctx.currentTime + 2);
  output.connect(ctx.destination);

  const addWave = createSurf(ctx, output);
  let nextWave = ctx.currentTime + 0.3;
  const scheduleWaves = () => {
    while (nextWave < ctx.currentTime + 3) {
      addWave(nextWave);
      nextWave += 6.5 + Math.random() * 3.5;
    }
  };
  scheduleWaves();
  const waves = setInterval(scheduleWaves, 250);

  const music = new Audio(musicUrl);
  music.loop = true;
  music.volume = 0;
  music.play().catch(() => {}); // without the music, the surf still plays
  let volume = 0;
  const fade = setInterval(() => {
    volume = Math.min(0.5, volume + 0.025);
    music.volume = volume;
    if (volume === 0.5) clearInterval(fade);
  }, 150);

  return () => {
    clearInterval(waves);
    clearInterval(fade);
    music.pause();
    ctx.close();
  };
}

const soundButton = document.querySelector('.sound');
if (soundButton) {
  let stop = null;
  soundButton.addEventListener('click', () => {
    if (stop) {
      stop();
      stop = null;
    } else {
      stop = playSound(soundButton.dataset.audio);
    }
    soundButton.setAttribute('aria-pressed', String(Boolean(stop)));
  });
  // Alt+J (Option+J on a Mac); e.code, because Option changes the typed letter
  document.addEventListener('keydown', (e) => {
    if (e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && !e.repeat && e.code === 'KeyJ') {
      e.preventDefault();
      soundButton.click();
    }
  });
}
