/* kinetic.js: the Kinetic Impact toolbox. One file, plain JavaScript, nothing to install.

   The picture is 1080 x 1920 pixels, 30 pictures a second. A single picture is called a "frame".
   One promise holds everything together:  render(12) draws frame 12, and it looks the same every time.
   So a story never says "wait a moment, then move". It says "at frame 12 the jar is here".

   How to read a story file:
     t        the frame we are drawing. It can be a fraction such as 12.25 (that is how motion blur works)
     g        the pen: the canvas we draw on (the browser calls it a "2D context")
     K.at()   the frame on which a word starts, read from words.json

   Contents: 1 numbers   2 words   3 impact   4 pictures   5 light and dust   6 cards and buttons
             7 split screen   8 captions and marker   9 the stage (draws a frame) */

const K = { W: 1080, H: 1920, FPS: 30 };

/* ------------------------------------------------------------------ 1. NUMBERS
   Every movement is a number that runs from 0 to 1. The curves below decide how it runs. */
K.clamp = (x, low = 0, high = 1) => Math.min(high, Math.max(low, x));
K.mix = (a, b, k) => a + (b - a) * k;                              // K.mix(100, 200, 0.5) = 150
K.part = (t, from, to) => K.clamp((t - from) / (to - from));       // how far are we between two frames, 0 to 1
K.fall = k => { k = K.clamp(k); return k * k; };                   // starts slow, is fastest at the end: falls INTO the hit
K.out = k => 1 - Math.pow(1 - K.clamp(k), 3);                      // starts fast, stops softly
K.inOut = k => { k = K.clamp(k); return k * k * (3 - 2 * k); };    // slow, fast, slow: for travel
K.over = (k, much = 1.4) => { k = K.clamp(k) - 1; return 1 + (much + 1) * k * k * k + much * k * k; };   // goes about 7 % too far, then settles
K.rnd = (i, j = 0) => { const s = Math.sin(i * 127.1 + j * 311.7 + 7.3) * 43758.5453; return s - Math.floor(s); };   // looks random, but is the same in every frame

/* ------------------------------------------------------------------ 2. WORDS
   words.json holds the start of every word in seconds. Change a time there and the picture follows. */
K.words = []; K.hits = []; K.frames = 0;
const plain = s => s.toLowerCase().replace(/[^\p{L}\p{N}']/gu, '');
K.useWords = data => {
  const frame = s => Math.round(s * K.FPS);
  K.words = data.words.map((w, i) => ({ ...w, frame: frame(w.start), end: frame(w.end ?? data.words[i + 1]?.start ?? w.start + .4) }));
  K.hits = [...K.words, ...(data.extra || []).map(e => ({ ...e, frame: frame(e.start) }))].filter(w => w.hit);
  K.frames = frame(data.seconds);
};
// K.at('jar') = first frame of the first "jar".  K.at('jar', 2) = the second one
K.word = (text, nth = 1) => { const w = K.words.filter(w => plain(w.word) === plain(text))[nth - 1]; if (!w) throw new Error(`words.json has no word "${text}" number ${nth}`); return w; };
K.at = (text, nth = 1) => K.word(text, nth).frame;

/* ------------------------------------------------------------------ 3. IMPACT
   What happens in the frames after something lands. "age" = frames since the hit.
   move: pixels the camera is pushed.  turn: degrees.  zoom: 0.02 = 2 % closer.  fade: small number = gone sooner.
   The numbers are the ones in STYLE-GUIDE.md. The shake changes direction about every 1.5 frames and is calm after 6 to 10 frames. That is why it feels like weight. */
K.LEVELS = {
  tap:   { move: 3.9, turn: .05, zoom: .008, fade: 3.0 },          // a click, a small card
  hit:   { move: 6.5, turn: .12, zoom: .022, fade: 3.6 },          // something lands on a stressed word
  heavy: { move: 9.1, turn: .22, zoom: .035, fade: 4.2 }           // the big moments, at most two in a film
};
K.impact = (age, strength = 'hit', from = 'top') => {
  if (age < 0 || age > 20) return { x: 0, y: 0, turn: 0, zoom: 0, squash: 0, ring: age < 0 ? 0 : 1 };
  const L = K.LEVELS[strength], fade = Math.exp(-age / L.fade), main = Math.cos(age * 2.1) * fade, side = Math.cos((age + .7) * 2.1) * fade * .35;
  return {
    x: L.move * (from === 'top' ? side : main), y: L.move * (from === 'top' ? main : side),
    turn: L.turn * main, zoom: L.zoom * fade,
    squash: L.zoom * Math.cos(age * .9) * fade,                    // flatter for a moment, then back
    ring: K.clamp(age / 14)                                        // 0 to 1: how far the ring of light has run
  };
};
// all hits of the film added up = the camera at frame t
K.noShake = new URLSearchParams(location.search).has('noshake');      // check.py opens the page with ?noshake: no shake, no captions, no blur. What still moves is a real landing
K.camera = t => (K.noShake ? [] : K.hits).reduce((s, h) => { const i = K.impact(t - h.frame, h.hit, h.from); return { x: s.x + i.x, y: s.y + i.y, turn: s.turn + i.turn, zoom: s.zoom + i.zoom }; }, { x: 0, y: 0, turn: 0, zoom: 0 });
// a thing that falls and lands exactly on frame "land". Gives its height above the ground in pixels (0 = it stands)
K.drop = (t, land, height, frames = 12, bounce = .03) => t < land ? height * (1 - K.fall(K.part(t, land - frames, land))) : height * bounce * Math.abs(Math.sin((t - land) * .55)) * Math.exp(-(t - land) / 3);

/* ------------------------------------------------------------------ 4. PICTURES
   Pictures are listed by name in the story. The cut-out slot takes a picture with a see-through background
   (PNG or WebP), or a folder of numbered video frames of a person or a product. */
const files = {}, clips = {}, clipFrames = {};
K.pic = name => { const p = files[name] || clipFrames[name]; if (!p) throw new Error(`picture "${name}" is not in the list of the story`); return p; };
const loadPicture = async url => { const i = new Image(); i.src = url; try { await i.decode(); } catch { throw new Error('picture not found: ' + url); } return i; };
K.canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return [c, c.getContext('2d')]; };
// x, y = middle of the lower edge (the point where it stands). h = height in pixels. up = height above the ground
K.cutout = (g, name, { x, y, h, up = 0, turn = 0, flip = false, squash = 0, alpha = 1, shadow = 0 }) => {
  const p = typeof name === 'string' ? K.pic(name) : name, w = h * p.width / p.height;
  if (shadow) K.ground(g, x, y, w, up, shadow);
  g.save(); g.globalAlpha *= alpha; g.translate(x, y - up);
  g.scale((flip ? -1 : 1) * (1 + squash * .6), 1 - squash);
  if (turn) { g.translate(0, -h / 2); g.rotate(turn * Math.PI / 180); g.translate(0, h / 2); }
  g.drawImage(p, -w / 2, -h, w, h); g.restore();
};
// a band of light that runs over the object only. k = 0 to 1
const [glintCanvas, glintPen] = K.canvas(900, 1300);
K.glint = (g, name, { x, y, h }, k, strength = .55) => {
  if (k <= 0 || k >= 1) return;
  const p = K.pic(name), w = h * p.width / p.height, c = glintPen, W = 900, H = 1300;
  c.globalCompositeOperation = 'copy'; c.drawImage(p, 0, 0, W, H); c.globalCompositeOperation = 'source-in';
  const m = K.mix(-300, W + 300, k), band = c.createLinearGradient(m - 170, 0, m + 170, 130);
  band.addColorStop(0, 'rgba(255,255,255,0)'); band.addColorStop(.5, `rgba(255,252,240,${strength})`); band.addColorStop(1, 'rgba(255,255,255,0)');
  c.fillStyle = band; c.fillRect(0, 0, W, H);
  g.save(); g.globalCompositeOperation = 'screen'; g.drawImage(glintCanvas, x - w / 2, y - h, w, h); g.restore();
};
// a photo that fills the whole screen without being stretched. zoom 1.05 = 5 % closer
K.fill = (g, name, zoom = 1) => { const p = K.pic(name), s = Math.max(K.W / p.width, K.H / p.height) * zoom; g.drawImage(p, K.W / 2 - p.width * s / 2, K.H / 2 - p.height * s / 2, p.width * s, p.height * s); };
// a photo of a monitor with a hole for the display (made by tools/green.py). Your own screen is drawn behind it.
// corners = the four numbers green.py prints, in pixels of the photo. draw(g, w, h) paints a screen that is w wide; h follows from the shape of the hole.
// Works for a monitor that faces the camera more or less. Seen strongly from the side, use "corner pin" in an editing program
K.monitor = (g, name, corners, draw, { w = 1200, zoom = 1 } = {}) => {
  const p = K.pic(name), s = Math.max(K.W / p.width, K.H / p.height) * zoom, [a, b, c, d] = corners, half = i => [(b[i] + c[i] - a[i] - d[i]) / 4, (c[i] + d[i] - a[i] - b[i]) / 4, (a[i] + b[i] + c[i] + d[i]) / 4];
  const [ux, vx, mx] = half(0), [uy, vy, my] = half(1), det = ux * vy - vx * uy, h = w * Math.hypot(vx, vy) / Math.hypot(ux, uy);
  const more = Math.max(...corners.map(([x, y]) => Math.max(Math.abs((x - mx) * vy - (y - my) * vx), Math.abs((y - my) * ux - (x - mx) * uy)) / Math.abs(det)));   // large enough to reach every corner
  g.save(); g.translate(K.W / 2 - p.width * s / 2, K.H / 2 - p.height * s / 2); g.scale(s, s);
  g.save(); g.transform(ux * more * 2 / w, uy * more * 2 / w, vx * more * 2 / h, vy * more * 2 / h, mx - (ux + vx) * more, my - (uy + vy) * more); g.beginPath(); g.rect(0, 0, w, h); g.clip(); draw(g, w, h); g.restore();
  g.drawImage(p, 0, 0); g.restore();
};
// a very soft copy of a picture, used as a calm background behind cards. Made once, then remembered
const softCopies = {};
K.soft = (g, name, light = .5) => {
  const id = name + light;
  if (!softCopies[id]) {
    const [c, p] = K.canvas(270, 480); p.filter = 'blur(9px)'; p.drawImage(K.pic(name), -30, -50, 330, 580); p.filter = 'none';
    p.fillStyle = `rgba(255,250,240,${light})`; p.fillRect(0, 0, 270, 480); softCopies[id] = c;
  }
  g.imageSmoothingQuality = 'high'; g.drawImage(softCopies[id], -40, -70, K.W + 80, K.H + 140);
};

/* ------------------------------------------------------------------ 5. LIGHT AND DUST */
// the shadow under a thing. The higher it is, the wider and weaker the shadow: this is what makes a fall readable
K.ground = (g, x, y, w, up = 0, strength = .5) => {
  const far = K.clamp(up / 420), draw = (rx, ry, a) => {
    if (a < .01) return;
    g.save(); g.translate(x, y); g.scale(1, ry / rx);
    const s = g.createRadialGradient(0, 0, 0, 0, 0, rx); s.addColorStop(0, `rgba(48,26,12,${a})`); s.addColorStop(.55, `rgba(48,26,12,${a * .55})`); s.addColorStop(1, 'rgba(48,26,12,0)');
    g.fillStyle = s; g.fillRect(-rx, -rx, 2 * rx, 2 * rx); g.restore();
  };
  draw(w * K.mix(.62, .95, far), w * K.mix(.10, .16, far), strength * (1 - .75 * far));
  draw(w * .46, w * .045, strength * 1.3 * (1 - K.clamp(up / 60)));
};
// the ring that runs out from the landing point. flat .25 = lies on a table, flat 1 = faces you
K.ring = (g, x, y, age, { size = 520, flat = .25, color = '255,252,240' } = {}) => {
  const k = K.impact(age).ring; if (age < 0 || k >= 1) return;
  g.save(); g.translate(x, y); g.scale(1, flat); g.globalCompositeOperation = 'screen';
  for (const [width, a] of [[34, .20], [12, .55]]) { g.strokeStyle = `rgba(${color},${a * (1 - k)})`; g.lineWidth = width * (1 - .5 * k); g.beginPath(); g.arc(0, 0, size * (.25 + .75 * K.out(k)), 0, 7); g.stroke(); }
  g.restore();
};
// small specks thrown up by a landing
K.dust = (g, x, y, age, { n = 26, spread = 330, color = '255,244,214', seed = 1 } = {}) => {
  const s = age / K.FPS; if (age < 0 || s > .75) return;
  g.save(); g.lineCap = 'round';
  for (let i = 0; i < n; i++) {
    const side = K.rnd(i, seed) < .5 ? -1 : 1, vx = side * spread * (1 + 3 * K.rnd(i, seed + 1)), vy = -900 * K.rnd(i, seed + 2) * .7 - 80, life = .35 + .4 * K.rnd(i, seed + 3);
    if (s > life) continue;
    const at = q => [x + side * 90 + vx * q / (1 + 2.2 * q), y + vy * q + 1500 * q * q * .5 + 8 * K.rnd(i, seed + 4)], [x1, y1] = at(s), [x0, y0] = at(Math.max(0, s - .02));
    g.strokeStyle = `rgba(${color},${.9 * (1 - s / life)})`; g.lineWidth = 2 + 4 * K.rnd(i, seed + 5); g.beginPath(); g.moveTo(x0, y0); g.lineTo(x1 + .1, y1); g.stroke();
  }
  g.restore();
};
// X becomes Y: the new world spreads in a circle from the point of the hit. drawNew = a function that paints the new world
K.wave = (g, x, y, age, drawNew, frames = 13) => {
  if (age < 0) return;
  const k = age / frames, r = 2300 * K.out(k * .75) * 1.02;
  if (k >= 1) return drawNew();
  g.save(); g.beginPath(); g.arc(x, y, r, 0, 7); g.clip(); drawNew(); g.restore();
  g.save(); g.globalCompositeOperation = 'screen';
  for (const [width, a] of [[90, .18], [40, .35], [12, .95]]) { g.strokeStyle = `rgba(255,255,255,${a * (1 - k)})`; g.lineWidth = width; g.beginPath(); g.arc(x, y, r, 0, 7); g.stroke(); }
  g.restore();
};
K.flash = (g, age, frames = 7) => { if (age < 0 || age > frames) return; g.save(); g.fillStyle = `rgba(255,255,255,${.85 * Math.pow(1 - age / frames, 1.6)})`; g.fillRect(-60, -60, K.W + 120, K.H + 120); g.restore(); };

/* ------------------------------------------------------------------ 6. CARDS AND BUTTONS */
K.FONT = "Inter, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif";
K.INK = '#2b2118'; K.YELLOW = '#ffd84d'; K.GREEN = '#1c9a58';
K.box = (g, x, y, w, h, r) => { g.beginPath(); g.roundRect(x, y, w, h, r); };
K.text = (g, s, x, y, { size = 48, weight = 700, color = K.INK, align = 'left', alpha = 1 } = {}) => {
  g.save(); g.globalAlpha *= alpha; g.font = `${weight} ${size}px ${K.FONT}`; g.fillStyle = color; g.textAlign = align; g.textBaseline = 'alphabetic'; g.fillText(s, x, y); const w = g.measureText(s).width; g.restore(); return w;
};
// moves the pen into a tilted, zoomed frame. Inside, 0,0 is the upper left corner of the card. x, y = middle of the card
K.place = (g, { x, y, w, h, turn = 0, zoom = 1, alpha = 1 }, inside) => { g.save(); g.globalAlpha *= alpha; g.translate(x, y); g.rotate(turn * Math.PI / 180); g.scale(zoom, zoom); g.translate(-w / 2, -h / 2); inside(w, h); g.restore(); };
K.card = (g, o, inside) => K.place(g, o, (w, h) => {
  g.save(); g.shadowColor = `rgba(70,40,15,${o.shadow ?? .28})`; g.shadowBlur = 46; g.shadowOffsetY = 20; g.fillStyle = o.color || '#fffdf8'; K.box(g, 0, 0, w, h, o.r ?? 36); g.fill(); g.restore();
  if (inside) inside(w, h);
});
K.chip = (g, s, x, y, { size = 34, color = '#2b2118', ink = '#fff', zoom = 1, align = 'left' } = {}) => {
  if (zoom <= 0) return 0;
  g.save(); g.font = `700 ${size}px ${K.FONT}`; const w = g.measureText(s).width + size * 1.3, h = size * 1.75, left = align === 'left' ? x : align === 'right' ? x - w : x - w / 2;
  g.translate(left + w / 2, y); g.scale(zoom, zoom); g.fillStyle = color; K.box(g, -w / 2, -h / 2, w, h, h / 2); g.fill(); g.fillStyle = ink; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, size * .06); g.restore(); return w;
};
// a round check mark. k = 0 to 1 draws it
K.check = (g, x, y, r, k, color = K.GREEN) => {
  if (k <= 0) return;
  g.save(); g.translate(x, y); const z = K.over(k, 2); g.scale(z, z); g.fillStyle = color; g.beginPath(); g.arc(0, 0, r, 0, 7); g.fill();
  g.strokeStyle = '#fff'; g.lineWidth = r * .22; g.lineCap = g.lineJoin = 'round'; g.beginPath(); g.moveTo(-r * .42, r * .04); g.lineTo(-r * .10, r * .36); g.lineTo(r * .46, -r * .32); g.stroke(); g.restore();
};
// a lock that closes. k 0 = open, 1 = closed
K.lock = (g, x, y, s, k, color = K.INK) => {
  g.save(); g.translate(x, y); g.strokeStyle = g.fillStyle = color; g.lineWidth = s * .15; g.lineCap = 'round';
  g.save(); g.translate(-s * .27, -s * .05 - s * .20 * (1 - k)); g.rotate(-.5 * (1 - k)); g.beginPath(); g.moveTo(0, 0); g.lineTo(0, -s * .20); g.arc(s * .27, -s * .20, s * .27, Math.PI, 0); g.lineTo(s * .54, k > .5 ? 0 : -s * .16); g.stroke(); g.restore();
  K.box(g, -s * .46, -s * .10, s * .92, s * .68, s * .15); g.fill(); g.restore();
};
K.sun = (g, x, y, s, k, color = '#e09a12') => {
  g.save(); g.translate(x, y); g.strokeStyle = g.fillStyle = color; g.lineWidth = s * .10; g.lineCap = 'round'; g.beginPath(); g.arc(0, 0, s * .24, 0, 7); g.fill();
  for (let i = 0; i < 8; i++) { g.rotate(Math.PI / 4); g.beginPath(); g.moveTo(s * .38, 0); g.lineTo(s * K.mix(.42, .56, k), 0); g.stroke(); } g.restore();
};
K.button = (g, s, x, y, w, h, { pressed = 0, done = 0, glow = 0 } = {}) => {
  g.save(); g.translate(x, y); const z = 1 - .05 * pressed + .03 * glow; g.scale(z, z);
  g.shadowColor = `rgba(120,70,0,${.32 * (1 - pressed)})`; g.shadowBlur = 26 + 34 * glow; g.shadowOffsetY = 10 * (1 - pressed); g.fillStyle = done > .5 ? K.GREEN : K.YELLOW; K.box(g, -w / 2, -h / 2, w, h, h / 2); g.fill(); g.shadowColor = 'transparent';
  g.font = `800 ${h * .37}px ${K.FONT}`; g.fillStyle = done > .5 ? '#fff' : K.INK; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(s, 0, h * .03); g.restore();
};
// a finger tip on glass: a soft disc that lands on frame 0 and sends one ring
K.touch = (g, x, y, age) => {
  if (age < -9 || age > 12) return;
  const k = age < 0 ? K.out((age + 9) / 9) : 1 - K.part(age, 4, 12), r = K.mix(74, 46, age < 0 ? k : 1); g.save(); g.globalAlpha *= k; g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = K.mix(40, 10, k); g.fillStyle = 'rgba(255,255,255,.80)'; g.beginPath(); g.arc(x, y - (age < 0 ? 60 * (1 - k) : 0), r, 0, 7); g.fill(); g.restore();
  K.ring(g, x, y, age, { size: 260, flat: 1 });
};
K.phone = (g, o, inside) => K.place(g, o, (w, h) => {
  g.save(); g.shadowColor = 'rgba(50,28,10,.42)'; g.shadowBlur = o.blur ?? 80; g.shadowOffsetY = o.lift ?? 44; g.fillStyle = '#17140f'; K.box(g, 0, 0, w, h, 96); g.fill(); g.restore();
  g.save(); K.box(g, 20, 20, w - 40, h - 40, 78); g.fillStyle = '#fffaf0'; g.fill(); g.clip(); g.translate(20, 20); inside(w - 40, h - 40); g.restore();
  g.fillStyle = '#17140f'; K.box(g, w / 2 - 105, 40, 210, 50, 25); g.fill();
  g.strokeStyle = 'rgba(255,240,215,.28)'; g.lineWidth = 3; K.box(g, 3, 3, w - 6, h - 6, 94); g.stroke();
});
// four corners that snap around a thing. k = 0 to 1
K.corners = (g, x, y, w, h, k, color = K.YELLOW) => {
  if (k <= 0) return;
  const grow = 60 * (1 - K.over(k, 2)), L = 74; g.save(); g.globalAlpha *= K.clamp(k * 2); g.strokeStyle = color; g.lineWidth = 11; g.lineCap = g.lineJoin = 'round'; g.shadowColor = 'rgba(60,30,0,.35)'; g.shadowBlur = 12;
  for (const [sx, sy] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const cx = x + sx * (w / 2 + grow), cy = y + sy * (h / 2 + grow); g.beginPath(); g.moveTo(cx - sx * L, cy); g.lineTo(cx, cy); g.lineTo(cx, cy - sy * L); g.stroke(); } g.restore();
};

/* ------------------------------------------------------------------ 7. SPLIT SCREEN
   Two pictures, one above the other, with a bright line between them. The line shoots out from the middle in 6 frames. */
K.line = (g, y, age, { x0 = 0, x1 = K.W } = {}) => {
  if (age < 0) return;
  const k = K.out(age / 6), mid = (x0 + x1) / 2, half = (x1 - x0) / 2 * K.mix(.5, 1, k), hot = 1 + .6 * Math.exp(-age / 4);
  g.save();
  for (const [h, a, mode] of [[230, .16 * hot, 'screen'], [90, .38 * hot, 'screen'], [36, .75, 'source-over']]) { const s = g.createLinearGradient(0, y - h / 2, 0, y + h / 2); s.addColorStop(0, 'rgba(255,255,255,0)'); s.addColorStop(.5, `rgba(255,255,255,${K.clamp(a)})`); s.addColorStop(1, 'rgba(255,255,255,0)'); g.globalCompositeOperation = mode; g.fillStyle = s; g.fillRect(mid - half, y - h / 2, half * 2, h); }
  g.fillStyle = '#fff'; g.fillRect(mid - half, y - 5, half * 2, 10); g.restore();
};
K.split = (g, age, drawTop, drawBottom, y = K.H / 2) => {
  g.save(); g.beginPath(); g.rect(-60, -60, K.W + 120, y + 60); g.clip(); drawTop(); g.restore();
  g.save(); g.beginPath(); g.rect(-60, y, K.W + 120, K.H - y + 60); g.clip(); drawBottom(); g.restore();
  K.line(g, y, age, { x0: -60, x1: K.W + 60 });
};

/* ------------------------------------------------------------------ 8. CAPTIONS AND MARKER */
// the yellow marker behind a word on a card. k = 0 to 1, usually K.spoken(...)
K.marker = (g, x, y, w, h, k, color = K.YELLOW) => { if (k <= 0) return; g.save(); g.fillStyle = color; K.box(g, x - 12, y - h * .82, (w + 24) * K.clamp(k), h * 1.08, 10); g.fill(); g.restore(); };
K.spoken = (t, text, nth = 1) => { const w = K.word(text, nth); return K.out(K.part(t, w.frame - 1, Math.max(w.frame + 6, Math.min(w.end, w.frame + 11)))); };   // runs while the word is spoken
// the dark pill with the spoken words. A word with "new": true in words.json starts the next pill
K.caption = (g, t, y) => {
  const now = K.words.filter(w => w.frame <= t + .01); if (!now.length) return;
  let first = now.length - 1; while (first > 0 && !K.words[first].new) first--;
  let last = first; while (last + 1 < K.words.length && !K.words[last + 1].new) last++;
  const start = K.words[first].frame, stop = K.words[last].end + 14, size = 60; if (t > stop) return;
  const text = K.words.slice(first, last + 1).map(w => w.word).join(' '), zoom = K.mix(.90, 1, K.out((t - start + 1) / 3));
  g.save(); g.font = `800 ${size}px ${K.FONT}`; const w = g.measureText(text).width + 64, h = 96;
  g.translate(K.W / 2, y); g.scale(zoom, zoom); g.shadowColor = 'rgba(0,0,0,.35)'; g.shadowBlur = 24; g.shadowOffsetY = 6; g.fillStyle = 'rgba(58,58,58,.90)'; K.box(g, -w / 2, -h / 2, w, h, 18); g.fill(); g.shadowColor = 'transparent';
  g.fillStyle = '#fff'; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(text, 0, 4); g.restore();
};

/* ------------------------------------------------------------------ 9. THE STAGE
   A story hands over: its pictures, its scenes [[first frame, function(g, t)], ...] and the height of the captions. */
let story = null;
K.story = s => { story = s; };
K.load = async folder => {
  for (const [name, path] of Object.entries(story.pictures || {})) files[name] = await loadPicture(folder + path);
  for (const [name, c] of Object.entries(story.clips || {})) clips[name] = { from: 0, loop: false, ...c, path: folder + c.path };
  if (story.ready) story.ready();
};
const [sceneCanvas, scenePen] = K.canvas(K.W, K.H), [sumCanvas, sumPen] = K.canvas(K.W, K.H);
const fresh = g => { g.setTransform(1, 0, 0, 1, 0, 0); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; g.filter = 'none'; g.shadowColor = 'transparent'; g.imageSmoothingEnabled = true; g.imageSmoothingQuality = 'high'; };
function drawMoment(g, t) {                                          // one moment, without captions: scene plus camera shake
  const i = story.scenes.findLastIndex(([from]) => from <= t), scene = story.scenes[Math.max(0, i)], c = K.camera(t);
  const cover = 1 + c.zoom + 2 * Math.max(Math.abs(c.x) / K.W, Math.abs(c.y) / K.H) + Math.abs(c.turn) * .034;   // a little closer, so the shake never shows an edge
  fresh(g); g.translate(K.W / 2 + c.x, K.H / 2 + c.y); g.rotate(c.turn * Math.PI / 180); g.scale(cover, cover); g.translate(-K.W / 2, -K.H / 2); scene[1](g, t);
}
K.isFast = f => K.hits.some(h => f >= h.frame - 9 && f <= h.frame + 4) || (story.fast || []).some(([a, b]) => f >= a && f <= b);
K.render = async (f, out) => {
  for (const [name, c] of Object.entries(clips)) {                   // video frames for the cut-out slot: only the one we need
    let n = Math.floor(f - c.from); n = c.loop ? ((n % c.count) + c.count) % c.count : K.clamp(n, 0, c.count - 1);
    if (clipFrames[name]?.n !== n) { const p = await loadPicture(c.path.replace(/#+/, m => String(n).padStart(m.length, '0'))); p.n = n; clipFrames[name] = p; }
  }
  // MOTION BLUR: a real camera keeps its shutter open while things move. We draw 8 or 16 moments inside one frame and take the average.
  // The landing frame is drawn once, so it is sharp: that is the hit you feel. The frames after it are averaged again, or the shake would flicker
  const n = K.noShake || !K.isFast(f) || K.hits.some(h => f === h.frame) ? 1 : K.hits.some(h => f >= h.frame) && !K.hits.some(h => f < h.frame && f >= h.frame - 9) ? 8 : 16, open = .6;
  fresh(sumPen);
  for (let i = 0; i < n; i++) { drawMoment(scenePen, f + i / n * open); sumPen.globalAlpha = 1 / (i + 1); sumPen.drawImage(sceneCanvas, 0, 0); }
  fresh(out); out.drawImage(sumCanvas, 0, 0);
  if (!K.noShake) K.caption(out, f, typeof story.captionY === 'function' ? story.captionY(f) : story.captionY ?? 1580);   // captions stay still, so they can be read
};
