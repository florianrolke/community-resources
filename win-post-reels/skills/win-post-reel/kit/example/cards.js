/* cards.js: post cards for win reels. It is an addition to kinetic.js from the folder kinetic-impact-reels.
   It lies next to story.js and post.json. For your own reel, copy it into your folder. The first lines of story.js load it.

   What it gives you:
     Cards.use(post)          the post of the member, read from post.json
     Cards.card(g, t, {...})  the post as a card: picture and name covered, date, category, title, text
     Cards.quote(g, t, {...}) one sentence of the post, large, with a marker that follows the voice
     Cards.time(g, {...})     a small card with a time of day

   One rule is built in: a quote that is not word for word in post.json stops the film with an error.
   Left something out? Write " ... " in that place. The parts have to come in the same order as in the post. */

window.Cards = { post: null };
Cards.bare = s => s.toLowerCase().replace(/[\u2018\u2019]/g, "'").replace(/[^\p{L}\p{N}' ]/gu, ' ').replace(/\s+/g, ' ').trim();
Cards.use = post => { for (const f of ['date', 'category', 'title', 'text']) if (!post[f]) throw new Error(`post.json has no "${f}"`); Cards.post = post; };
Cards.mustBeInPost = quote => {
  let rest = ` ${Cards.bare(Cards.post.title)} ${Cards.bare(Cards.post.text)} `;
  for (const part of quote.split('...').map(Cards.bare).filter(Boolean)) {
    const i = rest.indexOf(` ${part} `); if (i < 0) throw new Error(`This is not word for word in post.json: "${part}"`);
    rest = rest.slice(i + part.length + 1);
  }
};

/* breaks a text into lines and remembers where every word stands. A line break in the text stays a line break */
Cards.lines = (g, text, width, size, weight) => {
  g.save(); g.font = `${weight} ${size}px ${K.FONT}`; const space = g.measureText(' ').width, out = [];
  for (const block of text.split('\n')) {
    let line = [], x = 0;
    for (const s of block.split(' ').filter(Boolean)) { const w = g.measureText(s).width; if (line.length && x + w > width) { out.push(line); line = []; x = 0; } line.push({ s, x, w }); x += w + space; }
    out.push(line);
  }
  g.restore(); return out;
};

/* which spoken word belongs to which word of the quote? They have to follow each other in words.json */
Cards.spokenFor = (quote, nth = 1) => {
  const want = quote.split(/\s+/).map(Cards.bare).filter(Boolean), said = K.words.map(w => Cards.bare(w.word)); let seen = 0;
  for (let i = 0; i + want.length <= said.length; i++) if (want.every((w, j) => said[i + j] === w) && ++seen === nth) return K.words.slice(i, i + want.length);
  throw new Error(`The voice does not say this in one piece: "${quote}" (time ${nth})`);
};
const running = (t, w) => K.out(K.part(t, w.frame - 1, w.frame + 5));

/* the marked words of a block of text. marks = [{ text: 'a piece of the text', word: 'spoken word that starts it', nth: 1 }] */
function markers(g, lines, marks, t, x, y, size, step) {
  const all = lines.flatMap((l, row) => l.map(w => ({ ...w, row })));
  for (const m of marks) {
    const want = m.text.split(/\s+/).map(Cards.bare).filter(Boolean), start = all.findIndex((_, i) => want.every((w, j) => all[i + j] && Cards.bare(all[i + j].s) === w));
    if (start < 0) throw new Error(`cards.js cannot find this on the card: "${m.text}"`);
    const from = K.at(m.word, m.nth || 1);
    want.forEach((_, j) => { const w = all[start + j], k = K.out(K.part(t, from - 1 + j * 2, from + 5 + j * 2)); if (k > 0) { g.save(); g.fillStyle = K.YELLOW; K.box(g, x + w.x - 8, y + w.row * step - size * .86, (w.w + 16) * k, size * 1.18, 8); g.fill(); g.restore(); } });
  }
}

/* the post as a card. x, y = middle of the card, w = its width. The height follows from the text.
   covered: the picture and the name are drawn as gray shapes. They are never in the file, so nobody can uncover them */
Cards.card = (g, t, { x, y, w = 940, zoom = 1, turn = 0, alpha = 1, marks = [], size = 40 }) => {
  const p = Cards.post, pad = 48, inner = w - 2 * pad, title = Cards.lines(g, p.title, inner, size * 1.18, 800), text = Cards.lines(g, p.text, inner, size, 500);
  const step1 = size * 1.5, step2 = size * 1.42, top = 176, h = top + title.length * step1 + text.length * step2 + 36;
  K.card(g, { x, y, w, h, zoom, turn, alpha, r: 40 }, () => {
    const face = g.createRadialGradient(pad + 40, 82, 4, pad + 44, 88, 46); face.addColorStop(0, '#b9b2a8'); face.addColorStop(.6, '#cfc9c0'); face.addColorStop(1, '#ddd8d1');
    g.fillStyle = face; g.beginPath(); g.arc(pad + 44, 88, 44, 0, 7); g.fill();
    g.save(); g.filter = 'blur(6px)'; g.fillStyle = '#c4bdb3'; K.box(g, pad + 112, 50, 250, 30, 15); g.fill(); g.restore();
    K.text(g, `${p.date} \u2022 ${p.category}`, pad + 112, 126, { size: 32, weight: 500, color: '#7a7268' });
    if (p.example) K.chip(g, 'Example', w - pad, 76, { size: 26, color: '#efe8dc', ink: '#6d6253', align: 'right' });
    const y1 = top + size * 1.1, y2 = top + title.length * step1 + size * 1.02 + 10;
    const inTitle = m => ` ${Cards.bare(p.title)} `.includes(` ${Cards.bare(m.text)} `);
    markers(g, title, marks.filter(inTitle), t, pad, y1, size * 1.18, step1); markers(g, text, marks.filter(m => !inTitle(m)), t, pad, y2, size, step2);
    title.forEach((l, i) => l.forEach(o => K.text(g, o.s, pad + o.x, y1 + i * step1, { size: size * 1.18, weight: 800 })));
    text.forEach((l, i) => l.forEach(o => K.text(g, o.s, pad + o.x, y2 + i * step2, { size, weight: 500 })));
  });
  return h;
};

/* one sentence of the post, large. The marker runs over every word at the moment it is spoken.
   y = upper edge. pop = the words that grow a little when they are spoken, usually the stressed ones */
Cards.quote = (g, t, { text, nth = 1, y = 130, w = 980, size = 66, pop = [], enter = 0 }) => {
  Cards.mustBeInPost(text);
  const said = Cards.spokenFor(text.replaceAll('...', ' '), nth), pad = 40, lines = Cards.lines(g, text, w - 2 * pad, size, 800), step = size * 1.32, h = lines.length * step + pad * 1.5;
  const k = enter ? K.over(K.part(t, enter - 7, enter), 1) : 1; if (k <= 0) return h; let i = 0;
  K.card(g, { x: K.W / 2, y: y + h / 2 - 260 * (1 - k), w, h, r: 34, alpha: K.clamp(k * 2), shadow: .24 }, () => {
    lines.forEach((l, row) => l.forEach(o => {
      if (o.s === '...') return K.text(g, o.s, pad + o.x, pad * .7 + size + row * step, { size, weight: 800, color: '#9a9085' });
      const v = said[i++], on = running(t, v), age = t - v.frame, z = pop.includes(Cards.bare(o.s)) ? 1 + .16 * Math.exp(-Math.max(0, age) / 5) * (age >= 0 ? 1 : 0) : 1, base = pad * .7 + size + row * step;
      if (on > 0) { g.save(); g.fillStyle = K.YELLOW; K.box(g, pad + o.x - 9, base - size * .86, (o.w + 18) * on, size * 1.16, 10); g.fill(); g.restore(); }
      g.save(); g.translate(pad + o.x + o.w / 2, base - size * .3); g.scale(z, z); K.text(g, o.s, -o.w / 2, size * .3, { size, weight: 800 }); g.restore();
    }));
  });
  return h;
};

/* a time of day on a small card. It falls onto its word, or comes in from the side with side: true */
Cards.time = (g, t, { text, small, land, x, y, turn = -3, height = 520, side = false, cold = false }) => {
  if (t < land - 9) return; const age = t - land, away = K.drop(t, land, side ? 900 : height, 9);
  K.card(g, { x: x + (side ? away : 0), y: y - (side ? 0 : away), w: 440, h: 178, turn, r: 30, color: cold ? '#eef3fa' : '#fffdf8', zoom: 1 + K.impact(age).zoom * 2 }, (w, h) => {
    const ink = cold ? '#22344f' : K.INK, a = K.text(g, text, 0, 0, { size: 104, weight: 800, alpha: 0 }), b = K.text(g, small, 0, 0, { size: 46, weight: 700, alpha: 0 }), left = (w - a - b - 14) / 2;
    K.text(g, text, left, 126, { size: 104, weight: 800, color: ink }); K.text(g, small, left + a + 14, 126, { size: 46, weight: 700, color: ink });
  });
};
