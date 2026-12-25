/* The desk lamp: an example of a win reel. One lamp carries the story: it goes off at five, it was on at ten,
   and it stays off while dinner is on the table.
   The member, the post, the notes and all pictures are INVENTED for this example.
   The words come from words.json, so a new voice moves the whole film. Read it from the bottom: the list of scenes is at the end. */

// loads the post cards and the post. Both lie next to this file
const near = name => { const x = new XMLHttpRequest(); x.open('GET', '/story/' + name, false); x.send(); if (x.status !== 200) throw new Error(name + ' is missing next to story.js'); return x.responseText; };
(0, eval)(near('cards.js')); Cards.use(JSON.parse(near('post.json')));

// the moments of the story, taken from the words
const at = {
  lamp: K.at('lamp'), off: K.at('off'), five: K.at('five'), somebody: K.at('Somebody'), wrote: K.at('wrote'), architect: K.at('architect'),
  cold: K.at('For'), two: K.at('two'), years: K.at('years'), on: K.at('on'), ten: K.at('ten'),
  every: K.at('Every'), evening: K.at('evening'), typed: K.at('typed'), meetings: K.at('meetings'), day: K.at('day'),
  now: K.at('Now'), records: K.at('records'), ai: K.at('AI'), writes: K.at('writes'), notes: K.at('notes'), checks: K.at('checks'), every2: K.at('every', 2), line: K.at('line'),
  tonight: K.at('Tonight'), home: K.at('home'), dinner: K.at('dinner'), end: K.at('If'), learn: K.at('learn'), did: K.at('did'), willing: K.at('willing'), work: K.at('work'), join: K.at('join')
};

/* ---- the place: the same desk in three states, pictured from exactly the same spot */
const LAMP = { x: 531, y: 760 };                                    // the middle of the lamp shade
const desk = (g, state, zoom = 1.08, down = 58) => { g.save(); g.translate(540, 1100 + down); g.scale(zoom, zoom); g.translate(-540, -1100); g.drawImage(K.pic(state), 0, 0, 1080, 1920); g.restore(); };
const glow = (g, k) => {                                             // the light of the lamp gets stronger for a moment
  if (k <= .01) return; const z = g.createRadialGradient(LAMP.x, LAMP.y + 30, 40, LAMP.x, LAMP.y + 30, 760); z.addColorStop(0, `rgba(255,206,120,${.55 * k})`); z.addColorStop(1, 'rgba(255,206,120,0)');
  g.save(); g.globalCompositeOperation = 'screen'; g.fillStyle = z; g.fillRect(-60, 0, 1200, 1920); g.restore();
};
// a square photo of a person in the lower half. The head stays below the caption
const below = (g, name, t, from, kick = 0) => { const z = 1.01 + .0005 * (t - from) + kick; g.save(); g.translate(540, 1470); g.scale(z, z); g.drawImage(K.pic(name), -540, -540, 1080, 1080); g.restore(); };

/* ---- 1. "I switched my desk lamp off at five today." */
function opening(g, t) {
  const zoom = K.mix(1.20, 1.08, K.out(t / 30)) + .0004 * t, age = t - at.off;
  desk(g, 'lamp-on', zoom); glow(g, .35 + .10 * Math.sin(t * .25));
  K.corners(g, LAMP.x, 1040, 700, 1010, K.part(t, at.lamp, at.lamp + 6) * (1 - K.part(t, at.off + 6, at.off + 12)));
  K.wave(g, LAMP.x, LAMP.y, age, () => desk(g, 'lamp-off', zoom), 11);                    // the light goes out from the shade over the whole room
  Cards.time(g, t, { text: '5:00', small: 'PM', land: at.five, x: 540, y: 470, side: true });
  Cards.quote(g, t, { text: 'I switched my desk lamp off at five today.', y: 116, pop: ['desk', 'lamp', 'off', 'five'] });
}

/* ---- 2. "Somebody in our community wrote that. She's an architect."  The post above, her face below: a face by second 3 */
function post(g, t) {
  const age = t - at.somebody, up = K.drop(t, at.somebody + 3, 900, 9);
  K.split(g, age, () => {
    K.soft(g, 'lamp-off', .30);
    Cards.card(g, t, { x: 540, y: 478 - up, w: 980, size: 43, turn: -.8, zoom: 1 + K.impact(t - at.somebody - 3).zoom + 2 * K.impact(t - at.wrote).zoom, marks: [{ text: 'lamp off at five', word: 'wrote' }, { text: "I'm an architect.", word: 'architect' }] });
  }, () => below(g, 'architect', t, at.somebody, K.impact(t - at.architect, 'heavy').zoom * 1.2));
}

/* ---- 3. "For two years, it was still on at ten."  The only cold part: from the first frame of "For" to the last word before "Now" */
const year = (g, t, text, land, x) => { if (t < land - 7) return; K.card(g, { x, y: 470 - K.drop(t, land, 420, 7), w: 210, h: 128, turn: x < 540 ? -3 : 3, r: 24, color: '#eef3fa', zoom: 1 + K.impact(t - land).zoom * 2 }, (w, h) => K.text(g, text, w / 2, 88, { size: 66, weight: 800, color: '#22344f', align: 'center' })); };
function night(g, t) {
  desk(g, 'night', 1.08 + .0006 * (t - at.cold)); glow(g, .9 * K.out(K.part(t, at.on - 4, at.on)) * Math.exp(-Math.max(0, t - at.on) / 7));
  year(g, t, '2025', at.two, 176); year(g, t, '2026', at.years, 904);
  Cards.time(g, t, { text: '10:00', small: 'PM', land: at.ten, x: 540, y: 500, turn: 2, cold: true });
  Cards.quote(g, t, { text: 'For two years it was still on at ten.', y: 116, pop: ['two', 'on', 'ten'] });
}

/* ---- 4. "Every evening, she typed up the meetings of the day."  Three meetings land as paper, then the count */
const SHEETS = [['9:00', 'Site visit'], ['11:30', 'Client call'], ['3:00', 'City office']];
function typing(g, t) {
  K.fill(g, 'typing', 1.02 + .0006 * (t - at.every));
  [at.evening, at.typed, at.meetings].forEach((land, i) => {
    if (t < land - 8) return; const age = t - land;
    K.card(g, { x: 186 + 316 * i, y: 246 - K.drop(t, land, 700, 8), w: 296, h: 232, turn: [-3, 1.5, 3][i], r: 14, color: '#f6f8fb', shadow: .5, zoom: 1 + K.impact(age).zoom * 2 }, (w, h) => {
      K.text(g, SHEETS[i][0], 28, 84, { size: 60, weight: 800, color: '#22344f' }); K.text(g, SHEETS[i][1], 28, 138, { size: 38, weight: 700, color: '#22344f' });
      K.text(g, 'not typed yet', 28, 196, { size: 32, weight: 600, color: '#b23a1c' });
    });
  });
  if (t >= at.day - 6) K.chip(g, '3 meetings to type up', 502, 428 - K.drop(t, at.day, 260, 6), { size: 44, color: '#b23a1c', align: 'center', zoom: 1 + K.impact(t - at.day).zoom * 2 });
  K.chip(g, 'Example', 948, 74, { size: 26, color: 'rgba(238,243,250,.85)', ink: '#22344f', align: 'right' });
}

/* ---- 5. "Now she records them. The AI writes the notes. And she checks every line."  The same card, three states */
const NOTES = ['South window moves 16 inches', 'Client wants oak, not walnut', 'Next visit: Tuesday at 10:00'];
function notes(g, t) {
  K.split(g, t - at.now, () => {
    K.soft(g, 'lamp-off', .34);
    const land = at.records, k = K.over(K.part(t, at.now, at.now + 8), 1);
    K.card(g, { x: 540, y: 470 + 700 * (1 - k), w: 960, h: 800, r: 44 }, (w, h) => {
      K.text(g, 'Site visit', 50, 104, { size: 68, weight: 800 }); K.chip(g, 'Example', w - 48, 80, { size: 26, color: '#efe8dc', ink: '#6d6253', align: 'right' });
      const r = K.out(K.part(t, land - 6, land)), stop = K.part(t, at.ai - 2, at.ai + 2);                    // the recording
      if (r > 0) {
        g.save(); g.globalAlpha *= r; g.translate(0, 40 * (1 - r)); g.fillStyle = K.mix(0, 1, stop) > .5 ? '#eef6ef' : '#fdeeea'; K.box(g, 44, 146, w - 88, 150, 30); g.fill();
        g.fillStyle = stop > .5 ? K.GREEN : '#d9402a'; g.beginPath(); g.arc(104, 221, 24 + (stop < .5 ? 3 * Math.sin(t * .5) : 0), 0, 7); g.fill();
        for (let i = 0; i < 44; i++) { const a = 12 + 74 * K.rnd(i, 3) * (stop > .5 ? 1 : .55 + .45 * Math.sin(t * .6 + i)), x = 160 + i * 12.4; g.fillStyle = stop > .5 ? '#7fb893' : '#e08a78'; K.box(g, x, 221 - a / 2, 7, Math.abs(a), 3); g.fill(); }
        K.text(g, stop > .5 ? '24:16' : '24:' + String(4 + Math.floor(Math.max(0, t - land) / 3)).padStart(2, '0'), w - 72, 240, { size: 54, weight: 800, align: 'right' }); g.restore();
      }
      const head = K.over(K.part(t, at.ai - 6, at.ai), 1); if (head > 0) K.chip(g, 'Notes by the AI', 48, 354, { size: 34, color: '#2b2118', zoom: head });
      NOTES.forEach((s, i) => {                                                                              // the AI writes, then she checks
        const from = at.writes + i * 8, shown = s.slice(0, Math.round(s.length * K.part(t, from - 2, from + 8))), y = 466 + 122 * i, tick = [at.checks, at.every2, at.line][i], c = K.part(t, tick - 3, tick + 1);
        if (!shown) return; g.fillStyle = c > 0 ? '#e6f4ea' : '#f6f0e4'; K.box(g, 44, y - 58, w - 88, 104, 24); g.fill(); K.text(g, shown, 76, y + 12, { size: 46, weight: 700 }); K.check(g, w - 104, y - 6, 36, c);
      });
    });
  }, () => below(g, 'reading', t, at.now, K.impact(t - at.checks, 'heavy').zoom * .8));
}

/* ---- 6. "Tonight I was home for dinner."  The dinner table spreads from the pot, then the camera lands on the whole table */
const POT = { x: 524, y: 940 };
function dinner(g, t) {
  desk(g, 'lamp-off', 1.08 + .0006 * (t - at.tonight));
  const zoom = K.mix(1.55, 1.02, K.fall(K.part(t, at.home + 2, at.dinner))) + .0005 * Math.max(0, t - at.dinner);
  K.wave(g, 540, 980, t - at.home, () => { g.save(); g.translate(POT.x, POT.y); g.scale(zoom, zoom); g.translate(-POT.x, -POT.y); g.drawImage(K.pic('dinner'), 0, 0, 1080, 1920); g.restore(); }, 11);
  Cards.quote(g, t, { text: 'Tonight I was home for dinner.', y: 116, pop: ['home', 'dinner'], enter: at.tonight });
}

/* ---- 7. the soft ending: what she did, in three steps, and an invitation without a promise */
const STEPS = ['Record the meeting', 'Let the AI write the notes', 'Check every line yourself'];
function ending(g, t) {
  K.split(g, t - at.end, () => {
    K.soft(g, 'lamp-off', .28); if (t < at.learn - 9) { g.save(); g.translate(0, -330); desk(g, 'lamp-off', 1.02, 0); g.restore(); }
    const up = K.drop(t, at.learn, 940, 9); if (t < at.learn - 9) return;
    K.card(g, { x: 540, y: 470 - up, w: 960, h: 800, r: 44, zoom: 1 + K.impact(t - at.learn).zoom }, (w, h) => {
      K.text(g, 'How she did it', 50, 116, { size: 76, weight: 800 }); K.chip(g, 'Example', w - 48, 84, { size: 26, color: '#efe8dc', ink: '#6d6253', align: 'right' });
      STEPS.forEach((s, i) => { const land = [at.did, at.willing, at.work][i], k = K.part(t, land - 6, land), y = 172 + 140 * i; g.fillStyle = '#f6f0e4'; K.box(g, 44, y, w - 88, 120, 28); g.fill(); if (k <= 0) return;
        const x = 900 * (1 - K.fall(k)); g.save(); K.box(g, 44, y, w - 88, 120, 28); g.clip(); g.fillStyle = K.YELLOW; g.beginPath(); g.arc(114 + x, y + 60, 38, 0, 7); g.fill(); K.text(g, String(i + 1), 114 + x, y + 78, { size: 50, weight: 800, align: 'center' }); K.text(g, s, 182 + x, y + 77, { size: 48, weight: 700 }); g.restore(); });
      const press = t < at.join ? K.part(t, at.join - 2, at.join) : 1 - K.part(t, at.join + 2, at.join + 6);
      const rise = K.over(K.part(t, at.join - 10, at.join - 2), 1); if (rise > 0) { g.save(); g.globalAlpha *= K.clamp(rise); K.button(g, 'Come join us', w / 2, 690 + 90 * (1 - rise), w - 88, 132, { pressed: press, glow: K.impact(t - at.join).zoom * 20 }); g.restore(); }
      K.touch(g, w / 2 + 170, 700, t - at.join);
    });
  }, () => below(g, 'architect', t, at.end, K.impact(t - at.join, 'heavy').zoom * .8));
}

/* ---- the list of scenes: [first frame, function] */
K.story({
  pictures: { 'lamp-on': 'pictures/desk-lamp-on.jpg', 'lamp-off': 'pictures/desk-lamp-off.jpg', night: 'pictures/desk-at-night.jpg', typing: 'pictures/typing-at-night.jpg', dinner: 'pictures/dinner.jpg', architect: 'pictures/architect.jpg', reading: 'pictures/architect-reading.jpg' },
  // the caption sits on the bright line while the screen is split. Where the quote already shows the words large, it is parked above the picture
  captionY: f => (f >= at.somebody && f < at.cold) || (f >= at.now && f < at.tonight) || f >= at.end ? 960 : f >= at.every && f < at.now ? 1580 : -200,
  fast: [[at.now, at.now + 8], [at.home, at.dinner], [at.years - 7, at.years]],
  scenes: [[0, opening], [at.somebody, post], [at.cold, night], [at.every, typing], [at.now, notes], [at.tonight, dinner], [at.end, ending]]
});
