/* Three flavors: the example film. One jar becomes three products and then a shop.
   Every number below is a frame or a pixel. The words come from words.json, so a new voice moves the whole film.
   Read it from the bottom: the list of scenes is at the end. */

const FLAVORS = ['apricot', 'raspberry', 'blueberry'];
const NAME = { apricot: 'Apricot', raspberry: 'Raspberry', blueberry: 'Blueberry' };
const COLOR = { apricot: '#f0a01e', raspberry: '#c0173c', blueberry: '#3a3277' };

// the moments of the story, taken from the words
const at = {
  jar: K.at('jar'), one2: K.at('One', 2), photo: K.at('photo'), but: K.at('But'), sell: K.at('sell'), three: K.at('three'), flavors: K.at('flavors'),
  apricot: K.at('Apricot'), raspberry: K.at('Raspberry'), blueberry: K.at('Blueberry'),
  split: K.at('The'), jar2: K.at('jar', 2), stays: K.at('stays'), light: K.at('light'), stays2: K.at('stays', 2), flavor: K.at('flavor'), changes: K.at('changes'),
  now: K.at('Now'), shop: K.at('shop'), has: K.at('has'), all: K.at('all'), three2: K.at('three', 2), ready: K.at('ready'), order: K.at('order')
};

/* ---- the place: a room with a table, and the jar on it. The three rooms were pictured from the same spot, so they match */
const JAR = { x: 540, y: 1475, h: 1045 };                            // where the jar stands
const room = (g, flavor) => g.drawImage(K.pic('room-' + flavor), -81, -144, 1242, 2208);
function jar(g, flavor, up = 0, squash = 0) {
  g.save(); g.globalAlpha *= 1 - K.clamp(up / 90); g.drawImage(K.pic('jar-shadow'), -81, 1177, 1242, 887); g.restore();   // the real shadow, once the jar is close to the table
  if (up > 4) K.ground(g, JAR.x, JAR.y - 30, 720, up, .5);           // the soft one while it is in the air
  K.cutout(g, 'jar-' + flavor, { ...JAR, up, squash });
}
const world = (g, flavor) => { room(g, flavor); jar(g, flavor); };

/* ---- the photo: the same world, seen through a window that can be any size. This is how the scene turns into a card */
function photo(g, flavor, { x, y, w, h, turn = 0, border = 0, r = 0, zoom = 1, focus = 960 }, shadow = 0) {
  g.save(); g.translate(x, y); g.rotate(turn * Math.PI / 180);
  if (shadow > 0) { g.shadowColor = `rgba(70,40,15,${.35 * shadow})`; g.shadowBlur = 60; g.shadowOffsetY = 26; }
  if (border > 0) { g.fillStyle = '#fffdf8'; K.box(g, -w / 2 - border, -h / 2 - border, w + 2 * border, h + 2 * border, r + border * .6); g.fill(); g.shadowColor = 'transparent'; }
  K.box(g, -w / 2, -h / 2, w, h, r); g.clip();
  const s = Math.max(w / K.W, h / K.H) * zoom; g.scale(s, s); g.translate(-540, -K.mix(960, focus, K.clamp((zoom - 1) * 4))); world(g, flavor); g.restore();
}
const between = (a, b, k) => { const o = {}; for (const n in b) o[n] = K.mix(a[n] ?? (n === 'zoom' ? 1 : 0), b[n], k); return o; };
const FULL = { x: 540, y: 960, w: 1080, h: 1920, turn: 0, border: 0, r: 0, zoom: 1, focus: 960 };
const PRINT = { x: 540, y: 790, w: 690, h: 940, turn: -4, border: 28, r: 6, zoom: 1.08, focus: 960 };

/* ---- 1. "One jar. One photo."  The jar falls into the first frame and lands on its word */
function opening(g, t) {
  const age = t - at.jar, up = K.drop(t, at.jar, 430, at.jar + 1, .025), push = 1 + .0011 * t;
  g.save(); g.translate(540, 1100); g.scale(push, push); g.translate(-540, -1100);
  room(g, 'apricot'); K.ring(g, 540, 1440, age, { size: 760, flat: .16 });
  jar(g, 'apricot', up, K.impact(age, 'heavy').squash * .55);
  K.dust(g, 540, 1470, age, { n: 34, spread: 420 });
  K.glint(g, 'jar-apricot', JAR, K.part(t, at.jar + 5, at.one2 + 2), .4);
  K.corners(g, 540, 955, 800, 1150, K.part(t, at.one2, at.one2 + 6)); g.restore();
}

/* ---- 2. "One photo. But you sell three flavors."  The scene becomes a print, the print becomes row 1 of a list */
const ROW = i => ({ x: 540, y: 380 + 410 * i, w: 964, h: 372 });
const TILE = { x: 540 - 482 + 28 + 158, y: 380, w: 316, h: 316, turn: 0, border: 0, r: 26, zoom: 1.45, focus: 985 };
function row(g, i, t) {
  const flavor = FLAVORS[i], land = i === 0 ? at.sell : at.three + 3 * (i - 1), k = K.part(t, land - 7, land), side = i % 2 ? 1 : -1; if (k <= 0) return;
  const p = ROW(i), x = i === 0 ? p.x : p.x + side * 1050 * (1 - K.fall(k)), age = t - land, named = at.flavors + 3 * i, kick = K.impact(t - named, 'heavy').zoom * 1.3;
  K.card(g, { ...p, x, zoom: (i === 0 ? K.mix(.9, 1, K.fall(k)) : 1) + kick, alpha: i === 0 ? K.clamp(k * 2) : 1, turn: i === 0 ? 0 : side * 1.6 * Math.exp(-Math.max(0, age) / 4) * Math.cos(Math.max(0, age) * .9), r: 46 }, (w, h) => {
    if (i > 0) {                                                     // no photo yet: an empty place
      g.save(); g.strokeStyle = '#c9b79c'; g.fillStyle = '#f6eddc'; g.lineWidth = 6; g.setLineDash([22, 16]); K.box(g, 31, 31, 310, 310, 24); g.fill(); g.stroke(); g.restore();
      K.text(g, 'No photo', 186, 201, { size: 44, color: '#a08c6e', align: 'center' });
    }
    const word = 84, width = K.text(g, NAME[flavor], 390, 172, { size: word, weight: 800, alpha: 0 });
    K.marker(g, 390, 172, width, word, K.out(K.part(t, named, named + 7)));
    K.text(g, NAME[flavor], 390, 172, { size: word, weight: 800 });
    const c = i === 0 ? ['Photo ready', '#dff3e6', '#13713f'] : ['Photo missing', '#fbe3dc', '#b23a1c'];
    K.chip(g, c[0], 386, 262, { size: 40, color: c[1], ink: c[2] });
  });
}
function list(g, t) {
  K.soft(g, 'room-apricot', .42);
  row(g, 0, t); row(g, 1, t); row(g, 2, t);
  const toCard = K.over(K.part(t, at.photo, at.photo + 8), .9), toTile = K.fall(K.part(t, at.sell - 8, at.sell)), toFull = K.fall(K.part(t, at.apricot - 9, at.apricot));
  let p = between(FULL, PRINT, toCard); p = between(p, TILE, toTile); p.turn += .06 * Math.max(0, t - at.photo - 8) * (1 - toTile); if (toFull > 0) p = between(TILE, FULL, toFull);
  const kick = t >= at.sell && t < at.apricot - 9 ? 1 + K.impact(t - at.flavors, 'heavy').zoom * 1.3 : 1;   // the photo lies on row 1 and moves with it
  g.save(); g.translate(540, 380); g.scale(kick, kick); g.translate(-540, -380);
  photo(g, 'apricot', p, toCard * (1 - toTile) + (toFull > 0 && toFull < 1 ? 1 : 0)); g.restore();
  K.flash(g, t - at.photo);
}

/* ---- 3. "Apricot. Raspberry. Blueberry."  Fruit lands, and from the landing point the new color runs over the whole picture */
// [x, y of the lower edge, height, lands how many frames after the word, turn, mirrored]
const FRUIT = {
  apricot: [[208, 1590, 330, 0, 0, false], [905, 1560, 270, 3, 12, true]],
  raspberry: [[880, 1590, 300, 0, 0, false], [150, 1545, 230, 3, 40, true], [270, 1640, 250, 6, -24, false]],
  blueberry: [[200, 1600, 260, 0, 0, false], [905, 1545, 215, 3, 14, true], [800, 1640, 235, 6, -10, false], [70, 1530, 180, 8, -20, true]]
};
function fruit(g, flavor, t, gone) {
  FRUIT[flavor].slice().sort((a, b) => a[1] - b[1]).forEach(([x, y, h, late, turn, flip], i) => {
    const land = at[flavor] + late, age = t - land, up = K.drop(t, land, 1500, 11, .018), out = Math.max(0, t - gone), side = x < 540 ? -1 : 1; if (t < land - 11) return;
    const away = side * 95 * out, hop = out > 0 ? 34 * out - 3.4 * out * out : 0; if (Math.abs(away) > 1100) return;
    K.cutout(g, flavor, { x: x + away, y, h, up: up + hop, flip, turn: turn + away * .25 + (age < 0 ? -age * 5 : 7 * Math.exp(-age / 4) * Math.sin(age * .8)), squash: age >= 0 ? K.impact(age).squash * 2 : 0, shadow: .55 });
    K.ring(g, x, y - 20, age, { size: h * 1.1, flat: .2 }); K.dust(g, x, y - 14, age, { n: 12, spread: 170, seed: i + 5 });
  });
}
function flavors(g, t) {
  const push = 1 + .0008 * (t - at.apricot), place = flavor => { world(g, flavor); K.glint(g, 'jar-' + flavor, JAR, K.part(t, at[flavor] + 2, at[flavor] + 17), .35); };
  g.save(); g.translate(540, 1100); g.scale(push, push); g.translate(-540, -1100);
  place('apricot'); K.wave(g, 880, 1500, t - at.raspberry, () => place('raspberry')); K.wave(g, 200, 1500, t - at.blueberry, () => place('blueberry'));
  fruit(g, 'apricot', t, at.raspberry); fruit(g, 'raspberry', t, at.blueberry); fruit(g, 'blueberry', t, 1e9);   // the next fruit knocks the last one off the table
  g.restore();
}

/* ---- 4. "The jar stays. The light stays. Only the flavor changes."  Split screen: the jar above, the controls below */
const slide = t => 2 - K.inOut(K.part(t, at.changes - 2, at.changes + 6)) - K.inOut(K.part(t, at.changes + 10, at.changes + 18));   // 2 = blueberry, 1 = raspberry, 0 = apricot
function controls(g, t) {
  const s = slide(t), near = FLAVORS[Math.round(s)]; K.soft(g, 'room-' + near, .35);
  const line = (i, word, nth, title, done, draw) => {
    const start = K.at(word, nth), on = K.part(t, start - 1, start + 5), y = 1118 + 194 * i, in_ = K.over(K.part(t, at.split - 1 + 2 * i, at.split + 6 + 2 * i), 1), hit = K.impact(t - start, 'hit').zoom * 1.6;
    K.card(g, { x: 540, y: y + 500 * (1 - in_), w: 964, h: 176, zoom: 1 + hit, r: 42, shadow: K.mix(.16, .32, on) }, (w, h) => {
      g.translate(0, -14); const width = K.text(g, title, 186, 128, { size: 76, weight: 800, alpha: 0 }); K.marker(g, 186, 128, width, 76, K.spoken(t, word, nth)); K.text(g, title, 186, 128, { size: 76, weight: 800, alpha: K.mix(.45, 1, on) }); draw(g, on, done === null ? 0 : K.part(t, done, done + 5));
    });
  };
  const same = (g, k) => { K.chip(g, 'Same', 800, 102, { size: 46, color: '#dff3e6', ink: '#13713f', zoom: K.over(k, 1.6), align: 'center' }); };
  line(0, 'jar', 2, 'Jar', at.stays, (g, on, k) => { K.lock(g, 102, 108, 92, K.out(k), '#2b2118'); same(g, k); });
  line(1, 'light', 1, 'Light', at.stays2, (g, on, k) => { K.sun(g, 102, 102, 108, on); same(g, k); });
  line(2, 'flavor', 1, 'Flavor', null, (g, on) => {
    g.fillStyle = COLOR[near]; g.beginPath(); g.arc(102, 102, 38 + 6 * on, 0, 7); g.fill();
    const x = i => 560 + 160 * i, bar = g.createLinearGradient(x(0), 0, x(2), 0); FLAVORS.forEach((f, i) => bar.addColorStop(i / 2, COLOR[f])); g.fillStyle = bar; K.box(g, x(0) - 16, 88, 352, 28, 14); g.fill();
    g.save(); g.shadowColor = 'rgba(40,20,5,.45)'; g.shadowBlur = 18; g.shadowOffsetY = 6; g.fillStyle = '#fff'; g.beginPath(); g.arc(x(s), 102, 34 + 14 * on, 0, 7); g.fill(); g.restore(); g.fillStyle = COLOR[near]; g.beginPath(); g.arc(x(s), 102, 15 + 8 * on, 0, 7); g.fill();
  });
}
function closeUp(g, t) {
  const s = slide(t), low = Math.floor(s), k = s - low, push = 1.02 + .0006 * (t - at.split);
  g.save(); g.translate(540, 480); g.scale(push, push); g.translate(-540, -875);                  // the camera is close: lid and label fill the upper half
  const right = Math.min(2, low + 1); world(g, FLAVORS[k > 0 ? right : low]);
  if (k > 0 && k < 1) {                                              // the new flavor pushes the old one out, along a line of light
    const edge = K.mix(-90, 1170, k); g.save(); g.beginPath(); g.rect(edge, 200, 1400, 1500); g.clip(); world(g, FLAVORS[low]); g.restore();
    const z = g.createLinearGradient(edge - 60, 0, edge + 60, 0); z.addColorStop(0, 'rgba(255,255,255,0)'); z.addColorStop(.5, 'rgba(255,255,255,.95)'); z.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = z; g.fillRect(edge - 60, 200, 120, 1500);
  }
  const here = FLAVORS[Math.round(s)]; K.glint(g, 'jar-' + here, JAR, K.part(t, at.light - 3, at.light + 16), .85);
  const sun = K.impact(t - at.light, 'hit').zoom * 9; if (sun > .01) { const z = g.createRadialGradient(330, 560, 0, 330, 560, 900); z.addColorStop(0, `rgba(255,244,205,${sun * 3})`); z.addColorStop(1, 'rgba(255,244,205,0)'); g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = z; g.fillRect(-200, 200, 1500, 1500); g.restore(); }
  K.corners(g, 540, 875, 770, 850, K.part(t, at.jar2 - 2, at.jar2 + 5)); g.restore();
}
const split = (g, t) => K.split(g, t - at.split, () => closeUp(g, t), () => controls(g, t));

/* ---- 5. "Now your shop has all three, ready to order."  The picture shrinks into a phone, which lands on the word "shop" */
const PRICE = '$9';
function page(g, w, h, t) {                                          // what the phone shows
  g.fillStyle = '#fff8ea'; g.fillRect(0, 0, w, h); K.text(g, 'Your jam shop', 44, 168, { size: 58, weight: 800 }); K.chip(g, 'Example', w - 40, 150, { size: 28, color: '#efe2c8', ink: '#6d5a3c', align: 'right' });
  const lands = [at.has, at.all, at.three2], bought = at.order + 6;
  FLAVORS.forEach((f, i) => {
    const age = t - lands[i], k = K.part(t, lands[i] - 7, lands[i]);
    g.save(); g.fillStyle = '#f3e7d0'; g.strokeStyle = '#d5c3a4'; g.lineWidth = 5; g.setLineDash([20, 15]); K.box(g, 36, 214 + 324 * i, w - 72, 288, 36); g.fill(); g.stroke(); g.restore();   // the empty place
    if (k <= 0) return;
    K.card(g, { x: w / 2, y: 358 + 324 * i, w: w - 64, h: 300, zoom: K.mix(1.5, 1, K.fall(k)) + K.impact(age).zoom, alpha: K.clamp(k * 2.5), r: 38, shadow: .20 }, (cw, ch) => {
      photo(g, f, { x: 146, y: ch / 2, w: 244, h: 244, r: 26, zoom: 1.5, focus: 985 });
      K.text(g, NAME[f], 300, 124, { size: 56, weight: 800 }); K.text(g, PRICE, 300, 206, { size: 52, color: '#7d6848' });
      K.check(g, cw - 66, 204, 38, K.part(t, bought + 2 * i, bought + 5 + 2 * i));
    });
  });
  const glow = K.part(t, at.ready - 1, at.ready + 5), press = t < at.order ? K.part(t, at.order - 2, at.order) : 1 - K.part(t, at.order + 2, at.order + 6), done = t >= at.order + 2 ? 1 : 0;
  K.button(g, done ? 'Ordered' : 'Order all three', w / 2, h - 122, w - 72, 138, { pressed: press, done, glow: glow * (1 - done) * (.7 + .3 * Math.sin(t * .5)) + K.impact(t - at.ready, 'hit').zoom * 20 });
  K.touch(g, w / 2 + 120, h - 112, t - at.order);
}
function shop(g, t) {
  const k = K.fall(K.part(t, at.now - 5, at.shop)), zoom = K.mix(1.62, 1, k) + .00025 * Math.max(0, t - at.shop), age = t - at.shop;
  K.soft(g, 'room-apricot', .28); K.ring(g, 540, 800, age, { size: 1000, flat: 1 });
  K.phone(g, { x: 540, y: K.mix(960, 772, k), w: 780, h: 1420, zoom, turn: K.mix(0, -1.2, k) + .012 * Math.max(0, age), blur: K.mix(150, 80, k), lift: K.mix(120, 40, k) }, (w, h) => {
    const up = K.inOut(K.part(t, at.now - 5, at.now + 5));            // inside the glass, the shop page pushes the split screen out at the top
    if (up < 1) { g.save(); const s = K.mix(1 / 1.62, h / K.H, up); g.translate(w / 2, h / 2 - h * up); g.scale(s, s); g.translate(-540, -960); split(g, t); g.restore(); }
    g.save(); g.translate(0, h * (1 - up)); page(g, w, h, t); g.restore();
  });
}

/* ---- the list of scenes: [first frame, function] */
K.story({
  pictures: {
    'room-apricot': 'pictures/room-apricot.jpg', 'room-raspberry': 'pictures/room-raspberry.jpg', 'room-blueberry': 'pictures/room-blueberry.jpg',
    'jar-apricot': 'pictures/jar-apricot.webp', 'jar-raspberry': 'pictures/jar-raspberry.webp', 'jar-blueberry': 'pictures/jar-blueberry.webp',
    'jar-shadow': 'pictures/jar-shadow.webp', apricot: 'pictures/apricot.webp', raspberry: 'pictures/raspberry.webp', blueberry: 'pictures/blueberry.webp'
  },
  captionY: f => f >= at.split && f < at.now ? 960 : 1580,       // on the bright line while the screen is split
  fast: [[at.photo, at.photo + 9], [at.sell - 8, at.sell], [at.apricot - 9, at.apricot], [at.changes - 2, at.changes + 18], [at.now - 5, at.shop]],
  scenes: [[0, opening], [at.photo, list], [at.apricot, flavors], [at.split, split], [at.now - 5, shop]]
});
