// Punchline Reels engine. Draws the whole reel from window.EV, which scripts/events.py builds from reel.json, the timing
// of the voice and the word times. Four worlds, joined by gold diagonal wipes:
//   1. the skit, shot like a phone video (stills with a hand-held camera move, REC dot, clock, captions, answer tags,
//      a freeze with PAUSE before the first wipe)
//   2. the card world (paper and gold): statement cards, objection cards (the objection is struck through as the answer
//      lands), numbered step cards and a "what you get" list, with whip pans between cards
//   3. the payoff, back in the phone video
//   4. the end card
// Every frame is drawn from t alone, so renders are exact and seekable. Do not put times in here: change reel.json.
(function () {
  const S = STUDIO, EV = window.EV, $ = (id) => document.getElementById(id);

  // ---------- safety: events.js comes from reel.json, which may have come from someone else. Every value that reaches
  // markup or a style is a number, an escaped string, a checked picture name or a checked color.
  const num = (v, d) => { const n = Number(v); return Number.isFinite(n) ? n : d; };
  const COLOR = /^(#[0-9a-fA-F]{3,8}|rgba?\(\s*[0-9.%]+\s*(,\s*[0-9.%]+\s*){2,3}\)|var\(--[a-z][a-z0-9-]{0,30}\))$/;
  const col = (v) => (v != null && COLOR.test(String(v).trim()) ? String(v).trim() : '');
  const PIC = /^[A-Za-z0-9][A-Za-z0-9_-]{0,63}\.jpg$/;
  const NUMK = new Set(['top', 'size', 'left', 'w', 'h', 'x', 'ls', 'rise', 'n', 'whip', 'timecode_start', 'ring_index',
    't', 't0', 'at', 'strike', 'on', 'light', 'pulse', 'ring_at', 'dur', 'freeze', 'end', 'plate_at', 'underline_at',
    'a', 'b', 'D', 'end_hold', 'cam', 'to', 'rect', 'tilt', 'screen', 'wipes', 'gold']);
  (function clean(x) {
    if (Array.isArray(x)) { x.forEach(clean); return; }
    if (!x || typeof x !== 'object') return;
    Object.keys(x).forEach((k) => {
      const v = x[k];
      if (v == null) return;                     // null means "none" (no freeze, no ring): keep it
      if (k === 'still') x[k] = PIC.test(String(v)) ? String(v) : '';
      else if (k === 'color') x[k] = col(v);
      else if (NUMK.has(k) && k !== 'gold' && !(k === 'end' && typeof v === 'object')) {
        x[k] = Array.isArray(v) ? v.map((e) => (Array.isArray(e) ? e.map((y) => num(y, 0)) : num(e, 0))) : (typeof v === 'object' && v ? v : num(v, 0));
      } else if (k === 'gold' && Array.isArray(v)) x[k] = v.map((g) => [num(g[0], 0), num(g[1], 0)]);
      else clean(v);
    });
  })(EV);
  const F = 1 / 30, mix = S.mix, V = [1152, 2048];
  const E = (t, a, d, e) => S.seg(t, a, d, e || 'expo.out');
  const dE = (t, a, d, e) => E(t, a, d, e) - E(t - F, a, d, e);
  const show = (el, on) => { el.style.display = on ? 'block' : 'none'; return on; };
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const f1 = (n) => (+n).toFixed(1);
  const hsh = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
  const esc = (s) => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#39;');
  const ROOT = $('root');
  const el = (tag, cls, parent, html) => {
    const n = document.createElement(tag); if (cls) n.className = cls; if (html != null) n.innerHTML = html;
    (parent || ROOT).appendChild(n); return n;
  };
  const CK = '<svg viewBox="0 0 32 28"><path d="M3 15 L12 24 L29 4" fill="none" stroke="currentColor" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  Object.entries(EV.colors || {}).forEach(([k, v]) => { if (/^[a-z][a-z0-9-]{0,30}$/.test(k) && col(v) && !/^var/.test(col(v))) document.documentElement.style.setProperty('--' + k, col(v)); });

  // ---------- directional motion blur
  const NS = 'http://www.w3.org/2000/svg';
  const fsvg = document.createElementNS(NS, 'svg');
  fsvg.setAttribute('width', '0'); fsvg.setAttribute('height', '0'); fsvg.style.position = 'absolute';
  document.body.appendChild(fsvg);
  const FM = new Map(); let fid = 0;
  function mbF(n, sx, sy, region) {
    sx = Math.min(30, Math.abs(sx) * 0.3); sy = Math.min(30, Math.abs(sy) * 0.3);
    if (sx < 0.7 && sy < 0.7) return '';
    let f = FM.get(n);
    if (!f) {
      const fl = document.createElementNS(NS, 'filter'); fl.id = 'mb' + (fid++);
      const r = region || ['-40%', '-70%', '180%', '240%'];
      if (region) fl.setAttribute('filterUnits', 'userSpaceOnUse');
      ['x', 'y', 'width', 'height'].forEach((k, i) => fl.setAttribute(k, r[i]));
      fl.setAttribute('color-interpolation-filters', 'sRGB');
      const g = document.createElementNS(NS, 'feGaussianBlur'); fl.appendChild(g); fsvg.appendChild(fl);
      f = { id: fl.id, g }; FM.set(n, f);
    }
    f.g.setAttribute('stdDeviation', sx.toFixed(1) + ' ' + sy.toFixed(1));
    return `url(#${f.id})`;
  }
  const mb = (n, sx, sy, region) => { n.style.filter = mbF(n, sx, sy, region) || 'none'; };

  // ---------- small motion helpers
  function wordsIn(spans, t, times, rise) {
    spans.forEach((sp, i) => {
      const a = times[Math.min(i, times.length - 1)], p = E(t, a, 0.3);
      sp.style.opacity = E(t, a, 0.08, 'none');
      sp.style.transform = `translateY(${((1 - p) * (rise == null ? 46 : rise)).toFixed(1)}px)`;
      sp.style.filter = p < 0.98 && t >= a ? `blur(${((1 - p) * 12).toFixed(1)}px)` : 'none';
    });
  }
  function fadeUp(n, t, a, rise) {
    const p = E(t, a, 0.34);
    n.style.opacity = E(t, a, 0.08, 'none');
    n.style.transform = `translateY(${f1(mix(rise == null ? 40 : rise, 0, p))}px)`;
    n.style.filter = p < 0.98 && t >= a ? `blur(${((1 - p) * 9).toFixed(1)}px)` : 'none';
  }
  const gsl = (sp, t, a) => { const em = sp.querySelector('em'); if (em) em.style.transform = `scaleX(${E(t, a, 0.3, 'power4.inOut').toFixed(4)})`; };
  function chain(t, base, keys) {
    let v = base.slice();
    keys.forEach((k) => { const p = S.seg(t, k[0], k[1], k[2]); v = v.map((x, i) => mix(x, k[3][i], p)); });
    return v;
  }
  // cover-fit an element of size sz into a box bw x bh, holding image point (cx, cy) at the box center, zoom z (1 = cover)
  function fit(n, sz, bw, bh, c) {
    const [iw, ih] = sz, sc = Math.max(bw / iw, bh / ih) * c[2];
    let tx = bw / 2 - c[0] * iw * sc, ty = bh / 2 - c[1] * ih * sc;
    tx = clamp(tx, bw - iw * sc, 0); ty = clamp(ty, bh - ih * sc, 0);
    n.style.transform = `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) scale(${sc.toFixed(5)})`;
  }
  const camAB = (t, a, b, t0, t1) => { const k = S.ease('sine.inOut')(clamp((t - t0) / Math.max(t1 - t0, 0.01), 0, 1)); return a.map((v, i) => mix(v, b[i], k)); };
  function panelGeom(n, r, c) {
    n.style.left = f1(r[0]) + 'px'; n.style.top = f1(r[1]) + 'px'; n.style.width = f1(r[2]) + 'px'; n.style.height = f1(r[3]) + 'px';
    fit(n.querySelector('.wr'), V, r[2] - 16, r[3] - 16, c);
  }
  function drop(n, t, T, from, r0, r1, x) {
    const p = E(t, T, 0.36), set = t > T + 0.36 ? S.seg(t, T + 0.36, 0.5, 'elastic.out(1,0.5)') : 0;
    n.style.opacity = E(t, T, 0.06, 'none');
    n.style.transform = `translate(${f1(x || 0)}px, ${f1(mix(from, 0, p))}px) rotate(${f1(mix(r0, r1, p) + (t > T + 0.36 ? 1.2 * (1 - set) * Math.sign(r0 - r1 || 1) : 0))}deg)`;
    mb(n, 0, Math.abs(from) * dE(t, T, 0.36));
  }
  function popIn(n, t, T) {
    const p = E(t, T, 0.32, 'back.out(1.7)');
    n.style.opacity = E(t, T, 0.06, 'none');
    n.style.transform = `translateX(${f1(mix(-60, 0, E(t, T, 0.3)))}px) scale(${mix(0.6, 1, p).toFixed(3)})`;
  }
  function question(q, t, T) {
    const p = E(t, T, 0.34, 'back.out(1.6)');
    q.style.opacity = E(t, T, 0.06, 'none');
    q.style.transform = `translateY(${f1(mix(-40, 0, E(t, T, 0.3)))}px) scale(${mix(0.85, 1, p).toFixed(3)})`;
  }
  function strike(q, t, T) {
    const b = q.querySelector('b'), bar = b.querySelector('i');
    bar.style.transform = `scaleX(${E(t, T, 0.26, 'power3.out').toFixed(4)})`;
    b.style.opacity = (1 - 0.55 * E(t, T + 0.15, 0.4, 'power2.out')).toFixed(3);
  }

  // ---------- a row of big words: {words, at, top, size, font, color, gold: [[index, time]], rise}
  function makeRow(parent, row) {
    const d = el('div', 'hl' + (row.font === 'inter' ? ' inter' : ''), parent);
    d.style.top = num(row.top, 300) + 'px'; d.style.fontSize = num(row.size, 104) + 'px';
    if (col(row.color)) d.style.color = col(row.color);
    const gold = new Map((row.gold || []).map((g) => [g[0], g[1]]));
    row.words.forEach((w, i) => {
      if (i) d.appendChild(document.createTextNode(' '));
      const sp = el('span', gold.has(i) ? 'gs' : '', d);
      if (gold.has(i)) el('em', '', sp);
      sp.appendChild(document.createTextNode(w));
    });
    return { el: d, spans: [...d.children].filter((c) => c.tagName === 'SPAN'), row };
  }
  function drawRow(r, t) {
    wordsIn(r.spans, t, r.row.at, r.row.rise);
    (r.row.gold || []).forEach(([i, a]) => gsl(r.spans[i], t, a));
  }
  function makeSmall(parent, s) {
    const d = el('div', 'sub', parent, s.pill ? `<span class="pill">${esc(s.text)}</span>` : (s.addr ? `<span class="addr">${esc(s.text)}</span>` : esc(s.text)));
    d.style.top = num(s.top, 700) + 'px'; d.style.fontSize = num(s.size, 38) + 'px';
    d.style.color = col(s.color) || (s.pill || s.addr ? '' : 'var(--muted)');
    if (s.ls != null) d.style.letterSpacing = num(s.ls, 0) + 'px';
    return { d, s };
  }
  function makePanel(parent, still) {
    const p = el('div', 'ph', parent);
    const wr = el('div', 'wr', p); const img = el('img', '', wr); img.src = 'assets/' + still; img.alt = '';
    return p;
  }
  function makePola(parent, p) {
    const d = el('div', 'pola', parent, `<i><div class="wr"><img src="assets/${esc(p.still)}" alt=""></div></i><b>${esc(p.label || '')}</b>`);
    d.style.width = num(p.w, 400) + 'px'; d.style.height = num(p.h, 470) + 'px';
    return d;
  }

  // =====================================================================================================
  // the wipes and the four worlds
  // =====================================================================================================
  const WD = 0.42, WB = 460, KS = 0.42;
  const wL = (t, T) => mix(-WB - KS * 960 - 90, 1080 + KS * 960 + 90, S.seg(t, T, WD, 'power2.inOut'));
  function halfClip(Lx) {
    const f = (p) => Lx + KS * (960 - p[1]) - p[0];
    const rc = [[0, 0], [1080, 0], [1080, 1920], [0, 1920]], outp = [];
    for (let i = 0; i < 4; i++) {
      const a = rc[i], b = rc[(i + 1) % 4], fa = f(a), fb = f(b);
      if (fa >= 0) outp.push(a);
      if ((fa >= 0) !== (fb >= 0)) { const k = fa / (fa - fb); outp.push([mix(a[0], b[0], k), mix(a[1], b[1], k)]); }
    }
    return outp.length < 3 ? 'polygon(0px 0px, 0px 0px, 0px 0px)' : 'polygon(' + outp.map((p) => f1(p[0]) + 'px ' + f1(p[1]) + 'px').join(', ') + ')';
  }
  const WIPES = EV.wipes;                      // wipe i leads from world i to world i + 1
  const bands = WIPES.map(() => {
    const s = document.createElementNS(NS, 'svg'); s.setAttribute('class', 'wp');
    const pg = document.createElementNS(NS, 'polygon'); pg.setAttribute('points', '0,0 0,0 0,0 0,0'); pg.setAttribute('fill', 'url(#wg)');
    s.appendChild(pg); return s;
  });
  function band(s, t, T) {
    if (!show(s, t >= T && t < T + WD)) return;
    const Lx = wL(t, T), Lp = wL(t - F, T), y0 = -300, y1 = 2220;
    s.querySelector('polygon').setAttribute('points', [[Lx + KS * (960 - y0), y0], [Lx + WB + KS * (960 - y0), y0], [Lx + WB + KS * (960 - y1), y1], [Lx + KS * (960 - y1), y1]].map((p) => f1(p[0]) + ',' + f1(p[1])).join(' '));
    mb(s, (Lx - Lp) * 1.2, 0, ['-2000', '-600', '5200', '3200']);
  }
  function layer(n, t, T0, T1) {
    if (!show(n, t >= T0 && t < T1)) return false;
    n.style.clipPath = T0 > 0 && t < T0 + WD ? halfClip(wL(t, T0)) : 'none';
    return true;
  }

  // ---------- world: phone video (the skit and the payoff)
  function phoneWorld(cfg) {
    const st = el('div', 'stage hv', ROOT);
    const host = el('div', 'stage', st);
    const flash = el('div', 'flash', st);
    const grain = el('div', 'grain', st); grain.setAttribute('data-layout-allow-overflow', '');
    el('div', 'vig', st);
    const rec = el('div', 'rec', st, '<i></i><u></u><b>REC</b>');
    el('div', 'clk', st, esc(cfg.clock || ''));
    const tc = el('div', 'tc', st, '00:00:00');
    const shots = cfg.shots.map((s, i) => {
      const div = el('div', 'shot', host), img = el('img', '', div);
      img.src = 'assets/' + s.still; img.style.width = V[0] + 'px'; img.style.height = V[1] + 'px';
      return { s, div, img, t1: i + 1 < cfg.shots.length ? cfg.shots[i + 1].t : 1e9 };
    });
    const tags = (cfg.tags || []).map((g) => {
      const d = el('div', 'tag', st, `<span class="ck">${CK}</span><b>${esc(g.text)}</b>${g.note ? `<s>${esc(g.note)}</s>` : ''}`);
      d.style.top = num(g.top, 1292) + 'px'; return { g, d };
    });
    const caps = (cfg.captions || []).map((c) => {
      const d = el('div', 'cc', st); d.style.top = num(c.top, 1300) + 'px';
      const lines = c.rows.map((r, j) => {
        const rd = el('div', '', d);
        r.forEach((w, i) => { if (i) rd.appendChild(document.createTextNode(' ')); const sp = el('span', w.gold ? 'k' : '', rd); sp.textContent = w.text; });
        if (j + 1 < c.rows.length) el('br', '', d);
        return rd;
      });
      return { c, d, lines };
    });
    return { cfg, st, host, flash, grain, rec, tc, shots, tags, caps };
  }
  const tcode = (v) => { v = Math.max(0, v); const m = Math.floor(v / 60), s = Math.floor(v % 60); return `00:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`; };
  function drawPhone(P, t, fi) {
    const cfg = P.cfg, frozen = cfg.freeze != null && t >= cfg.freeze, tc = frozen ? cfg.freeze : t;
    P.shots.forEach((sh) => {
      if (!show(sh.div, t >= sh.s.t && t < sh.t1)) return;
      const keys = sh.s.move ? [[sh.s.move.t, sh.s.move.dur, sh.s.move.ease, sh.s.move.to]] : [];
      const c = chain(tc, sh.s.cam, keys), cp = chain(tc - F, sh.s.cam, keys);
      const dr = [0.0035 * Math.sin(tc * 1.3 + sh.s.t), 0.0028 * Math.sin(tc * 0.9 + 1.7), 0];   // a hand-held phone, calm
      fit(sh.img, V, 1080, 1920, [c[0] + dr[0], c[1] + dr[1], c[2]]);
      mb(sh.div, (c[0] - cp[0]) * 1080 * c[2] * 0.45, (c[1] - cp[1]) * 1920 * c[2] * 0.45, ['-100', '-100', '1280', '2120']);
    });
    if (cfg.freeze != null) {
      const fl = E(t, cfg.freeze, 0.04, 'none') - E(t, cfg.freeze + 0.05, 0.22, 'power2.out');
      P.flash.style.opacity = (0.42 * fl).toFixed(3);
      P.host.style.filter = frozen ? `saturate(${(1 - 0.3 * E(t, cfg.freeze, 0.2)).toFixed(3)}) contrast(1.04)` : 'none';
    }
    if (cfg.roll_in) P.host.style.transform = `translateY(${f1(-60 * (1 - S.seg(t, cfg.t0, 0.18, 'power2.out')))}px)`;
    P.grain.style.backgroundImage = `url(assets/grain-${fi % 6}.png)`;
    P.grain.style.transform = `translate(${Math.round(hsh(fi) * 280)}px, ${Math.round(hsh(fi + 77) * 280)}px)`;
    const dot = P.rec.querySelector('i'), pz = P.rec.querySelector('u');
    pz.style.display = frozen ? 'inline-block' : 'none';
    dot.style.display = frozen ? 'none' : 'inline-block';
    dot.style.opacity = Math.floor(t * 1.6) % 2 === 0 ? 1 : 0.25;
    P.rec.querySelector('b').textContent = frozen ? 'PAUSE' : 'REC';
    P.tc.textContent = tcode(cfg.timecode_start + (tc - cfg.t0));
    P.tags.forEach(({ g, d }) => { if (show(d, t >= g.t)) popIn(d, t, g.t); });
    P.caps.forEach(({ c, d, lines }) => {
      if (!show(d, t >= c.a && t < c.b)) return;
      let k = 0;
      lines.forEach((ln) => {
        const sp = [...ln.querySelectorAll('span')];
        ln.style.visibility = t >= c.t[Math.min(k, c.t.length - 1)] - 0.03 ? 'visible' : 'hidden';
        sp.forEach((s) => { const a = c.t[Math.min(k, c.t.length - 1)]; s.style.display = t >= a - 0.03 ? 'inline-block' : 'none'; k++; });
      });
    });
  }

  // ---------- world: the cards
  function cardWorld(cfg) {
    const st = el('div', 'stage paper', ROOT);
    el('div', 'bg2', st);
    const X = cfg.scenes.map((s) => s.x);
    const sEnd = (i) => (i + 1 < X.length ? X[i + 1] + cfg.whip : cfg.end + 0.5);
    const scenes = cfg.scenes.map((sc, i) => {
      const host = el('div', 'scn', st);
      const draw = (Object.prototype.hasOwnProperty.call(BUILD, sc.type) ? BUILD[sc.type] : BUILD.statement)(sc, host, i, sEnd);
      return { sc, host, draw };
    });
    const pcOf = (t) => chain(t, [0], X.slice(1).map((x, i) => [x, cfg.whip, 'power4.inOut', [i + 1]]))[0];
    return { cfg, st, scenes, pcOf };
  }
  function drawCards(C, t) {
    const pc = C.pcOf(t), pcp = C.pcOf(t - F);
    C.scenes.forEach((s, i) => {
      if (!show(s.host, Math.abs(i - pc) < 0.999)) return;
      s.host.style.transform = `translateX(${f1((i - pc) * 1080)}px)`;
      mb(s.host, (pc - pcp) * 1080 * 1.1, 0, ['-200', '-100', '1480', '2120']);
      s.draw(t);
    });
  }
  function risePanel(p, t, v, sEnd, i) {      // a picture panel that rises in, with a slow camera move inside it
    const q = E(t, v.at, 0.5), rise = v.rise == null ? 900 : v.rise, tilt = v.tilt || [4, 1.2];
    panelGeom(p, v.rect, camAB(t, v.cam, v.to || v.cam, v.at, sEnd(i)));
    p.style.opacity = E(t, v.at, 0.06, 'none');
    p.style.transform = `translateY(${f1((1 - q) * rise)}px) rotate(${f1(mix(tilt[0], tilt[1], q))}deg)`;
    mb(p, 0, rise * dE(t, v.at, 0.5));
  }
  function photo(host, v, sEnd, i) {           // a still in an ink-bordered panel
    const p = makePanel(host, v.still);
    return (t) => risePanel(p, t, v, sEnd, i);
  }
  const VISUAL = {
    photo,
    grid(host, v) {                          // a 10 x 10 grid of tiles that light up (for "100 winners" and the like)
      const g = el('div', 'grid', host); g.style.left = num(v.left, 230) + 'px'; g.style.top = num(v.top, 860) + 'px';
      const n = Math.max(1, Math.min(20, Math.round(num(v.n, 10)))), tiles = [];
      for (let r = 0; r < n; r++) for (let c = 0; c < n; c++) {
        const u = el('u', '', g); u.style.left = (c * 63) + 'px'; u.style.top = (r * 63) + 'px';
        tiles.push({ u, k: (r + c) / (2 * (n - 1)) + hsh(r * n + c) * 0.12 });
      }
      return (t) => {
        const g0 = E(t, v.on, 0.4);
        g.style.opacity = g0; g.style.transform = `translateY(${f1(mix(60, 0, g0))}px)`;
        const pulse = E(t, v.pulse, 0.12, 'power2.out') - E(t, v.pulse + 0.12, 0.3, 'power2.out');
        tiles.forEach((o) => {
          const k = E(t, v.light + o.k * 0.9, 0.22, 'power2.out');
          o.u.style.background = k > 0.5 ? 'var(--gold)' : '#EFE6CF';
          o.u.style.borderColor = k > 0.5 ? 'var(--ink)' : 'rgba(27,23,18,.22)';
          o.u.style.transform = `scale(${(mix(0.82, 1, k) + 0.08 * pulse).toFixed(3)})`;
        });
      };
    },
    phone(host, v, sEnd, i) {                // a photo of a phone with a blank screen; a simple profile is drawn on the screen
      const p = makePanel(host, v.still), wr = p.querySelector('.wr');
      const pr = el('div', 'prof', wr);
      const sc4 = (v.screen || [0, 0, 0, 0]).map((y) => num(y, 0));
      Object.assign(pr.style, { left: sc4[0] + 'px', top: sc4[1] + 'px', width: sc4[2] + 'px', height: sc4[3] + 'px' });
      el('div', 'av', pr); el('div', 'nm', pr, esc(v.handle || '@your.name'));
      (v.stats || []).forEach((s, k) => { const d = el('div', 'st', pr, `<b>${esc(s[0])}</b><s>${esc(s[1])}</s>`); d.style.left = (k * 170) + 'px'; });
      const ring = el('div', 'ring', pr); ring.style.left = (37 + 170 * num(v.ring_index, 1)) + 'px';
      el('div', 'bt', pr);
      for (let k = 0; k < 9; k++) { const d = el('div', 'tl', pr); d.style.left = (10 + (k % 3) * 166) + 'px'; d.style.top = (690 + Math.floor(k / 3) * 166) + 'px'; }
      return (t) => {
        risePanel(p, t, v, sEnd, i);
        if (v.ring_at != null) { const rp = E(t, v.ring_at, 0.3, 'back.out(2)'); ring.style.opacity = E(t, v.ring_at, 0.08, 'none'); ring.style.transform = `scale(${mix(1.6, 1, rp).toFixed(3)})`; }
      };
    },
  };
  function polaroidDrop(host, p, sEnd, i) {
    const d = makePola(host, p);
    return (t) => {
      drop(d, t, p.at, 1100, 8, -3, p.x);
      d.style.top = num(p.top, 820) + 'px';
      fit(d.querySelector('.wr'), V, p.w - 32, p.h - 78, camAB(t, p.cam, p.to || p.cam, p.at, sEnd(i)));
    };
  }
  const BUILD = {
    statement(sc, host, i, sEnd) {
      const rows = (sc.rows || []).map((r) => makeRow(host, r));
      const smalls = (sc.small || []).map((s) => makeSmall(host, s));
      const pola = sc.polaroid ? polaroidDrop(host, sc.polaroid, sEnd, i) : null;
      const vis = sc.visual && Object.prototype.hasOwnProperty.call(VISUAL, sc.visual.kind) ? VISUAL[sc.visual.kind](host, sc.visual, sEnd, i) : null;
      return (t) => { rows.forEach((r) => drawRow(r, t)); smalls.forEach(({ d, s }) => fadeUp(d, t, s.at, 24)); if (pola) pola(t); if (vis) vis(t); };
    },
    objection(sc, host, i, sEnd) {
      const q = el('div', 'obj', host, `<b style="font-size:${num(sc.question.size, 170)}px">${esc(sc.question.text)}<i></i></b>`);
      if (sc.question.top != null) q.style.top = num(sc.question.top, 200) + 'px';
      const draw = BUILD.statement(sc, host, i, sEnd);
      return (t) => { question(q, t, sc.question.at); strike(q, t, sc.question.strike); draw(t); };
    },
    list(sc, host, i, sEnd) {
      const title = sc.title ? makeRow(host, sc.title) : null;
      const head = sc.header ? el('div', 'lh', host, esc(sc.header.text)) : null;
      if (head) head.style.top = num(sc.header.top, 432) + 'px';
      const items = sc.items.map((it) => {
        const d = el('div', 'it', host, `<span class="ck">${CK}</span><b>${esc(it.title)}</b>${it.sub ? `<s>${esc(it.sub)}</s>` : ''}`);
        d.style.top = num(it.top, 494) + 'px'; return { d, it };
      });
      const vis = sc.visual && Object.prototype.hasOwnProperty.call(VISUAL, sc.visual.kind) ? VISUAL[sc.visual.kind](host, sc.visual, sEnd, i) : null;
      const pill = sc.pill ? el('div', 'pillF', host, `<div>${esc(sc.pill.text)}</div>`) : null;
      if (pill) pill.style.top = num(sc.pill.top, 1450) + 'px';
      return (t) => {
        if (title) drawRow(title, t);
        if (head) fadeUp(head, t, sc.header.at, 20);
        items.forEach(({ d, it }) => {
          const p = E(t, it.at, 0.3);
          d.style.opacity = E(t, it.at, 0.08, 'none');
          d.style.transform = `translateX(${f1(mix(-50, 0, p))}px)`;
          d.querySelector('.ck').style.transform = `scale(${mix(0.3, 1, E(t, it.at + 0.08, 0.3, 'back.out(2.2)')).toFixed(3)})`;
        });
        if (vis) vis(t);
        if (pill) {
          const pp = E(t, sc.pill.at, 0.32, 'back.out(1.6)');
          pill.style.opacity = E(t, sc.pill.at, 0.06, 'none');
          pill.style.transform = `translateY(${f1(mix(30, 0, pp))}px) scale(${mix(0.8, 1, pp).toFixed(3)})`;
        }
      };
    },
    steps(sc, host, i, sEnd) {                 // numbered steps in one fixed layout: dots, title, sub line, picture
      const intro = sc.intro ? { q: sc.intro.question ? el('div', 'obj', host, `<b style="font-size:${num(sc.intro.question.size, 170)}px">${esc(sc.intro.question.text)}<i></i></b>`) : null,
        rows: (sc.intro.rows || []).map((r) => makeRow(host, r)) } : null;
      const dots = sc.steps.map((s, k) => el('div', 'dot', host, String(k + 1)));
      const steps = sc.steps.map((s, k) => {
        const title = makeRow(host, s.title);
        const sub = s.sub ? makeSmall(host, s.sub) : null;
        const pic = s.still ? makePanel(host, s.still) : null;
        return { s, title, sub, pic, t1: k + 1 < sc.steps.length ? sc.steps[k + 1].at : null };
      });
      const foot = (sc.footer || []).map((r) => (r.words ? { row: makeRow(host, r) } : { small: makeSmall(host, r) }));
      const n = dots.length;
      return (t) => {
        let k = -1; steps.forEach((s, j) => { if (t >= s.s.at) k = j; });
        const t0 = steps[0].s.at, outI = S.seg(t, t0 - 0.05, 0.3, 'power3.in');
        if (intro) {
          if (intro.q && show(intro.q, t < t0 + 0.34)) {
            question(intro.q, t, sc.intro.question.at); strike(intro.q, t, sc.intro.question.strike);
            intro.q.style.transform += ` translateY(${f1(-700 * outI)}px)`;
          }
          intro.rows.forEach((r) => { if (show(r.el, t < t0 + 0.34)) { drawRow(r, t); r.el.style.transform = `translateY(${f1(-900 * outI)}px)`; } });
        }
        const mv = E(t, t0 - 0.05, 0.45, 'power3.inOut');
        dots.forEach((d, j) => {
          const a = (sc.dots_at == null ? t0 - 0.6 : sc.dots_at) + 0.08 * j, p = E(t, a, 0.34, 'back.out(1.8)');
          const sp = mix(150, 128, mv), scl = mix(1.15, 0.78, mv);
          d.style.opacity = E(t, a, 0.06, 'none');
          d.style.background = k === j ? 'var(--gold)' : (k > j ? 'var(--goldl)' : '#fff');
          const pulse = k === j ? (E(t, steps[j].s.at, 0.15, 'power2.out') - E(t, steps[j].s.at + 0.15, 0.3, 'power2.out')) : 0;
          d.style.transform = `translate(${f1(540 + (j - (n - 1) / 2) * sp - 50)}px, ${f1(mix(700, 236, mv))}px) scale(${(mix(0.4, 1, p) * scl * (1 + 0.18 * pulse)).toFixed(3)})`;
        });
        steps.forEach((s, j) => {
          if (show(s.title.el, k === j)) drawRow(s.title, t);
          if (s.sub && show(s.sub.d, k === j)) fadeUp(s.sub.d, t, s.s.sub.at, 24);
          if (!s.pic) return;
          const T = s.s.at + 0.06, T2 = s.t1;
          if (!show(s.pic, t >= T && (T2 == null || t < T2 + 0.34))) return;
          const xo = (tt) => mix(1100, 0, E(tt, T, 0.42, 'power3.out')) - 1150 * (T2 == null ? 0 : S.seg(tt, T2, 0.32, 'power3.in'));
          const x = xo(t), xp = xo(t - F);
          panelGeom(s.pic, s.s.rect || [150, 600, 780, 900], camAB(t, s.s.cam || [0.5, 0.4, 1], s.s.to || s.s.cam || [0.5, 0.4, 1], T, T + 2));
          s.pic.style.transform = `translateX(${f1(x)}px) rotate(${f1(mix(3, 0.8, E(t, T, 0.42)))}deg)`;
          mb(s.pic, x - xp, 0);
        });
        foot.forEach((f) => { if (f.row) drawRow(f.row, t); else fadeUp(f.small.d, t, f.small.s.at, 20); });
      };
    },
  };

  // ---------- world: the end card
  function endWorld(cfg) {
    const st = el('div', 'stage paper', ROOT);
    el('div', 'bg2', st);
    let bandEl = null;
    if (cfg.band) { bandEl = el('div', '', st, `<div class="wr"><img src="assets/${esc(cfg.band.still)}" alt=""></div><i></i>`); bandEl.id = 'band'; }
    const plate = el('div', '', st); plate.id = 'plate';
    const pl = el('div', '', plate); pl.style.fontSize = num(cfg.title.size, 168) + 'px';
    cfg.title.words.forEach((w, i) => { if (i) pl.appendChild(document.createTextNode(' ')); el('span', '', pl).textContent = w; });
    const plU = el('div', '', plate); plU.id = 'plU';
    const lines = (cfg.lines || []).map((s) => makeSmall(st, s));
    const pola = cfg.polaroid ? makePola(st, cfg.polaroid) : null;
    return { cfg, st, bandEl, plate, plSpans: [...pl.children], plU, lines, pola };
  }
  function drawEnd(P, t) {
    const c = P.cfg;
    if (P.bandEl) fit(P.bandEl.querySelector('.wr'), V, 1080, 540, camAB(t, c.band.cam, c.band.to || c.band.cam, c.at, EV.D));
    drop(P.plate, t, c.plate_at, 700, -6, -1.5, 0);
    wordsIn(P.plSpans, t, c.title.at, 30);
    P.plU.style.width = (600 * E(t, c.underline_at, 0.46, 'power4.inOut')) + 'px';
    P.lines.forEach(({ d, s }) => fadeUp(d, t, s.at, 30));
    if (P.pola) {
      const p = c.polaroid, pa = E(t, p.at, 0.36, 'power3.out');
      P.pola.style.opacity = E(t, p.at, 0.05, 'none');
      P.pola.style.transform = `translate(${f1(mix(-480, p.x, pa))}px, ${f1(mix(p.top + 100, p.top, pa))}px) rotate(${f1(mix(-28, -7, pa) + 1.0 * Math.sin((t - p.at) * 1.6))}deg)`;
      mb(P.pola, 540 * dE(t, p.at, 0.36, 'power3.out'), 0);
      fit(P.pola.querySelector('.wr'), V, p.w - 32, p.h - 78, p.cam);
    }
  }

  // ---------- build the worlds in order, then the wipe bands on top
  const worlds = EV.worlds.map((w) => {
    if (w.kind === 'phone') return { kind: w.kind, P: phoneWorld(w) };
    if (w.kind === 'cards') return { kind: w.kind, P: cardWorld(w) };
    return { kind: w.kind, P: endWorld(w) };
  });
  bands.forEach((s) => ROOT.appendChild(s));

  function render(t) {
    const fi = Math.floor(t * 30 + 1e-6);
    worlds.forEach((w, i) => {
      const T0 = i === 0 ? 0 : WIPES[i - 1], T1 = i < WIPES.length ? WIPES[i] + WD + 0.02 : 1e9;
      if (!layer(w.P.st, t, T0, T1)) return;
      if (w.kind === 'phone') drawPhone(w.P, t, fi);
      else if (w.kind === 'cards') drawCards(w.P, t);
      else drawEnd(w.P, t);
    });
    bands.forEach((s, i) => band(s, t, WIPES[i]));
  }

  STUDIO.play(render, { loop: false });
})();
