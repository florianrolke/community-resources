// Local service video ad: every frame is drawn from the time t alone (STUDIO.play). All times come from events.js
// (window.EV, written by scripts/events.py from ad.json); the sound is built from the same events.json, so picture
// and sound cannot drift apart. Text on the cards is taken from the spoken lines (timing.js, window.TIMING) through
// the data-line / data-words / data-gold attributes in index.html.
//
// What is drawn:
//   shots      full-frame photos with a slow camera move inside each (ad.json shots: cam a -> b = [x, y, zoom]),
//              cuts, whip pans (kind "whip") and fades (kind "fade"), a color grade per shot ("night", "day", "eve", "end")
//   brand bug  the logo and name, top left, from the first frame to the last (static, in index.html)
//   chip       a counter, top right, that steps through its labels (CHIP: one time per label, CHIPOUT)
//   dyk        the gold "Did you know?" title, word by word, with a rule drawn from the center (DYK, DYKOUT)
//   tag        a label with a gold stripe that steps through its labels (TAG, TAGOUT)
//   ring       a gold ring drawn around the problem, then a slow clock hand (RING, RINGOUT)
//   call       the phone call card: calling, then connected with a running timer (CALL, CALLOK, CALLOUT)
//   doc        the job documentation card whose rows check off on spoken words (DOC, DOCROW, DOCOUT)
//   closing    the closing pair in big type (TW1, TW2, TW1OUT, TW2OUT); the call to action in big type (BIG, BIGOUT)
//   captions   word by word with gold key words (ad.json captions)
//   end card   the logo, the spoken name, the phone, your facts, and a Call Now button pressed by a cursor
// Any element whose events are missing from ad.json simply never shows, so you can drop what a story does not need.
(function () {
  const S = STUDIO, EV = window.EV, TM = window.TIMING, $ = (id) => document.getElementById(id);
  const F = 1 / 30;
  const E = (t, a, d, e) => S.seg(t, a, d, e || 'expo.out');
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const has = (...k) => k.every((x) => EV[x] != null);
  const list = (v) => (v == null ? [] : Array.isArray(v) ? v : [v]);

  // ---------- directional motion blur (one SVG filter per element), used by whip pans
  const NS = 'http://www.w3.org/2000/svg';
  const fsvg = document.createElementNS(NS, 'svg');
  fsvg.setAttribute('width', '0'); fsvg.setAttribute('height', '0'); fsvg.style.position = 'absolute';
  document.body.appendChild(fsvg);
  const FM = new Map(); let fid = 0;
  function mb(el, sx, sy) {
    sx = Math.min(40, Math.abs(sx)); sy = Math.min(40, Math.abs(sy));
    if (sx < 0.6 && sy < 0.6) { el.style.filter = 'none'; return; }
    let f = FM.get(el);
    if (!f) {
      const fl = document.createElementNS(NS, 'filter'); fl.id = 'mb' + (fid++);
      fl.setAttribute('x', '-5%'); fl.setAttribute('y', '-5%'); fl.setAttribute('width', '110%'); fl.setAttribute('height', '110%');
      fl.setAttribute('color-interpolation-filters', 'sRGB');
      const g = document.createElementNS(NS, 'feGaussianBlur'); g.setAttribute('edgeMode', 'duplicate');
      fl.appendChild(g); fsvg.appendChild(fl);
      f = { id: fl.id, g }; FM.set(el, f);
    }
    f.g.setAttribute('stdDeviation', sx.toFixed(1) + ' ' + sy.toFixed(1));
    el.style.filter = `url(#${f.id})`;
  }

  // ---------- text from the spoken lines
  function lineWords(n) { const l = TM.lines.find((x) => x.n === n); return l ? l.text.split(/\s+/) : []; }
  document.querySelectorAll('[data-line]').forEach((el) => {
    let ws = lineWords(+el.dataset.line);
    if (el.dataset.words) { const [a, b] = el.dataset.words.split(':').map(Number); ws = ws.slice(a, b); }
    if (el.dataset.strip && ws.length) ws[ws.length - 1] = ws[ws.length - 1].replace(new RegExp('[' + el.dataset.strip + ']+$'), '');
    const gold = (el.dataset.gold || '').split(',').filter((x) => x !== '').map(Number);
    el.innerHTML = ws.map((w, i) => `<span class="${gold.includes(i) ? 'g' : ''}">${w}</span>`).join(' ');
  });
  function spansOf(el) { return [...el.querySelectorAll('span')]; }
  function split(el, gold) {
    const ws = el.textContent.trim().split(/\s+/);
    el.innerHTML = ws.map((w, i) => `<span class="${(gold || []).includes(i) ? 'g' : ''}">${w}</span>`).join(' ');
    return spansOf(el);
  }
  function wordsIn(spans, t, times, rise) {
    rise = rise == null ? 18 : rise;
    spans.forEach((sp, i) => {
      const a = times[Math.min(i, times.length - 1)], p = E(t, a, 0.32);
      sp.style.opacity = clamp((t - a) / 0.1, 0, 1);
      sp.style.transform = `translateY(${((1 - p) * rise).toFixed(1)}px)`;
      sp.style.filter = p < 0.97 && t >= a ? `blur(${((1 - p) * 7).toFixed(1)}px)` : 'none';
    });
  }
  const show = (el, on) => { el.style.display = on ? 'block' : 'none'; return on; };
  function cardIn(el, t, a, out, rise, outd) {
    const p = E(t, a, 0.36), q = E(t, out, outd || 0.14, 'power3.in');
    el.style.opacity = (clamp((t - a) / 0.14, 0, 1) * (1 - q)).toFixed(3);
    el.style.transform = `translateY(${((1 - p) * (rise || 70) + q * 30).toFixed(1)}px) scale(${(0.96 + 0.04 * p).toFixed(4)})`;
    el.style.filter = p < 0.97 ? `blur(${((1 - p) * 8).toFixed(1)}px)` : 'none';
    return p;
  }

  // ================================================================ shots
  const LIST = EV.SHOTS.map((s, i) => ({ id: s[0], t0: s[1], kind: s[2], t1: i + 1 < EV.SHOTS.length ? EV.SHOTS[i + 1][1] : EV.D }));
  const host = $('shots');
  LIST.forEach((sh) => {
    const d = EV.SHOTDATA[sh.id];
    const div = document.createElement('div'); div.className = 'shot'; div.id = 'sh-' + sh.id;
    div.setAttribute('data-layout-allow-overflow', '');      // the camera moves the photo inside its frame on purpose
    const img = document.createElement('img'); img.src = 'assets/' + d.src; img.width = d.sz[0]; img.height = d.sz[1]; img.alt = '';
    img.setAttribute('data-layout-allow-overflow', '');
    img.style.width = d.sz[0] + 'px'; img.style.height = d.sz[1] + 'px';
    div.appendChild(img); host.appendChild(div);
    sh.el = div; sh.img = img; sh.d = d;
  });
  function cam(sh, p) {
    const d = sh.d, [iw, ih] = d.sz;
    const k = S.ease('sine.inOut')(clamp(p, 0, 1));
    const cx = S.mix(d.a[0], d.b[0], k), cy = S.mix(d.a[1], d.b[1], k), z = S.mix(d.a[2], d.b[2], k);
    const sc = Math.max(1080 / iw, 1920 / ih) * z;
    let tx = 540 - cx * iw * sc, ty = 960 - cy * ih * sc;
    tx = clamp(tx, 1080 - iw * sc, 0); ty = clamp(ty, 1920 - ih * sc, 0);
    sh.img.style.transform = `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) scale(${sc.toFixed(5)})`;
  }
  const WH = EV.WHIP, FD = EV.FADE;
  const wk = (t, X) => S.ease('power3.inOut')(clamp((t - (X - WH / 2)) / WH, 0, 1));
  function drawShots(t) {
    LIST.forEach((sh, i) => {
      const nx = LIST[i + 1];
      let vs = sh.t0, ve = sh.t1;
      if (sh.kind === 'fade') vs = sh.t0 - FD / 2;
      if (sh.kind === 'whip') vs = sh.t0 - WH / 2;
      if (nx && nx.kind === 'fade') ve = sh.t1 + FD / 2;
      if (nx && nx.kind === 'whip') ve = sh.t1 + WH / 2;
      if (!show(sh.el, t >= vs && t < ve)) return;
      cam(sh, (t - sh.t0) / Math.max(0.5, sh.t1 - sh.t0));
      let dx = 0, vx = 0, op = 1;
      if (sh.kind === 'whip' && t < sh.t0 + WH / 2) { dx = 1080 * (1 - wk(t, sh.t0)); vx = 1080 * (wk(t, sh.t0) - wk(t - F, sh.t0)); }
      if (nx && nx.kind === 'whip' && t >= nx.t0 - WH / 2) { dx = -1080 * wk(t, nx.t0); vx = 1080 * (wk(t, nx.t0) - wk(t - F, nx.t0)); }
      if (sh.kind === 'fade') op = clamp((t - vs) / FD, 0, 1);
      sh.el.style.transform = dx ? `translateX(${dx.toFixed(1)}px)` : 'none';
      sh.el.style.opacity = op;
      sh.el.style.zIndex = i;
      mb(sh.el, vx * 0.35, 0);
    });
  }
  const shotAt = (t) => { let c = LIST[0]; LIST.forEach((s) => { if (t >= s.t0) c = s; }); return c; };

  // ================================================================ captions (events CAPS: text, word times, window, gold words)
  const CAPS = (EV.CAPS || []).map((c) => ({ ...c }));
  const capHost = $('caps');
  CAPS.forEach((c) => {
    const el = document.createElement('div'); el.className = 'cap'; el.style.bottom = '430px'; el.textContent = c.tx;
    capHost.appendChild(el); c.el = el; c.sp = split(el, c.g);
  });
  function drawCaps(t) {
    CAPS.forEach((c) => {
      if (!show(c.el, t >= c.a - 0.05 && t < c.b)) return;
      wordsIn(c.sp, t, c.t);
      c.el.style.opacity = 1 - E(t, c.b - 0.16, 0.16, 'power2.in');
    });
  }

  // ================================================================ stepping labels: the chip (top right) and the tag (gold stripe)
  function stepper(el, times, out, t, rise) {
    times = list(times);
    if (!show(el, times.length > 0 && out != null && t >= times[0] && t < out + 0.16)) return;
    let k = 0; times.forEach((x, i) => { if (t >= x) k = i; });
    const steps = el.dataset.steps.split('|');
    const label = steps[Math.min(k, steps.length - 1)];
    if (el.textContent !== label) el.textContent = label;
    const p = E(t, times[0], 0.36), q = E(t, out, 0.16, 'power2.in');
    const pk = k ? E(t, times[k], 0.3, 'back.out(2.2)') : 1;
    el.style.opacity = (clamp((t - times[0]) / 0.12, 0, 1) * (1 - q)).toFixed(3);
    el.style.transform = `translateY(${((1 - p) * (rise || 18)).toFixed(1)}px) scale(${(0.93 + 0.07 * pk).toFixed(4)})`;
  }
  const chip = $('chip'), tag = $('tag');

  // ================================================================ Did you know?
  const dyk = $('dyk'), dykr = $('dykr'), dykbg = $('dykbg'), dykS = spansOf(dyk);
  function drawDyk(t) {
    const T = list(EV.DYK);
    const on = T.length > 0 && has('DYKOUT') && t >= T[0] - 0.05 && t < EV.DYKOUT + 0.18;
    show(dykr, on);
    if (!show(dyk, on)) { dykbg.style.display = 'none'; return; }
    wordsIn(dykS, t, T, 34);
    const q = E(t, EV.DYKOUT, 0.18, 'power2.in');
    dyk.style.opacity = 1 - q;
    dykbg.style.display = 'block';
    dykbg.style.opacity = (E(t, T[0] - 0.1, 0.45, 'power2.out') * (1 - q)).toFixed(3);
    const a = dykS[0], b = dykS[dykS.length - 1];
    const x0 = dyk.offsetLeft + a.offsetLeft, x1 = dyk.offsetLeft + b.offsetLeft + b.offsetWidth;
    const p = E(t, T[T.length - 1] + 0.08, 0.5, 'power3.out'), half = ((x1 - x0) / 2) * p;
    dykr.style.left = ((x0 + x1) / 2 - half).toFixed(1) + 'px';
    dykr.style.width = (2 * half).toFixed(1) + 'px';
    dykr.style.top = (dyk.offsetTop + dyk.offsetHeight + 22) + 'px';
    dykr.style.opacity = 1 - q;
  }

  // ================================================================ the countdown ring
  const ring = $('ring');
  const RC = { cx: +ring.dataset.cx || 540, cy: +ring.dataset.cy || 780, rx: +ring.dataset.rx || 260, ry: +ring.dataset.ry || 140 };
  ring.innerHTML = `<path d="M ${RC.cx} ${RC.cy - RC.ry} A ${RC.rx} ${RC.ry} 0 1 1 ${RC.cx} ${RC.cy + RC.ry} A ${RC.rx} ${RC.ry} 0 1 1 ${RC.cx} ${RC.cy - RC.ry}"/>` +
    `<line x1="${RC.cx}" y1="${RC.cy}" x2="${RC.cx}" y2="${RC.cy - RC.ry}"/><circle class="tip" r="9"/><circle cx="${RC.cx}" cy="${RC.cy}" r="9"/>`;
  const rp = ring.querySelector('path'), rl = ring.querySelector('line'), rtip = ring.querySelector('.tip');
  const RLEN = rp.getTotalLength();
  rp.style.strokeDasharray = RLEN.toFixed(1);
  function drawRing(t) {
    if (!show(ring, has('RING', 'RINGOUT') && t >= EV.RING && t < EV.RINGOUT + 0.16)) return;
    const p = E(t, EV.RING, 0.8, 'power2.inOut'), q = E(t, EV.RINGOUT, 0.16, 'power2.in');
    ring.style.opacity = (clamp((t - EV.RING) / 0.1, 0, 1) * (1 - q)).toFixed(3);
    rp.style.strokeDashoffset = (RLEN * (1 - p)).toFixed(1);
    // the tip follows the drawing; afterwards the hand keeps turning slowly, like a clock running down
    const turn = p < 1 ? p : 1 + (t - EV.RING - 0.8) / 9;
    const th = 2 * Math.PI * turn;
    const x = RC.cx + RC.rx * Math.sin(th), y = RC.cy - RC.ry * Math.cos(th);
    rl.setAttribute('x2', (RC.cx + (x - RC.cx) * 0.82).toFixed(1));
    rl.setAttribute('y2', (RC.cy + (y - RC.cy) * 0.82).toFixed(1));
    rtip.setAttribute('cx', x.toFixed(1)); rtip.setAttribute('cy', y.toFixed(1));
    rtip.style.opacity = p < 1 ? 1 : 0;
  }

  // ================================================================ the call card
  const call = $('call'), cst = $('cst'), cstx = cst.querySelector('span'), ctm = $('ctm');
  function drawCall(t) {
    if (!show(call, has('CALL', 'CALLOUT') && t >= EV.CALL && t < EV.CALLOUT + 0.14)) return;
    cardIn(call, t, EV.CALL, EV.CALLOUT, 60);
    const ok = has('CALLOK') && t >= EV.CALLOK;
    cst.className = ok ? 'st ok' : 'st';
    const label = ok ? 'Connected' : 'Calling...';
    if (cstx.textContent !== label) cstx.textContent = label;
    const s = ok ? Math.floor(t - EV.CALLOK) : -1;
    ctm.textContent = s < 0 ? '' : `0:${String(s).padStart(2, '0')}`;
  }

  // ================================================================ the job documentation card
  const doc = $('doc'), rows = [...doc.querySelectorAll('.row')];
  function drawDoc(t) {
    if (!show(doc, has('DOC', 'DOCOUT') && t >= EV.DOC && t < EV.DOCOUT + 0.14)) return;
    cardIn(doc, t, EV.DOC, EV.DOCOUT, 70);
    const RT = list(EV.DOCROW);
    rows.forEach((rw, i) => {
      const a = RT[i] != null ? RT[i] : EV.DOC + 0.3 + 0.3 * i, p = E(t, a, 0.34);
      rw.style.opacity = clamp((t - a) / 0.1, 0, 1);
      rw.style.transform = `translateX(${((1 - p) * 26).toFixed(1)}px)`;
      const ck = rw.querySelector('.ck');
      ck.style.transform = `scale(${(t >= a + 0.08 ? E(t, a + 0.08, 0.34, 'back.out(2.4)') : 0).toFixed(3)})`;
    });
  }

  // ================================================================ the closing pair, the call to action
  const tb1 = $('tb1'), tb2 = $('tb2'), twbg = $('twbg');
  const B1 = spansOf(tb1), B2 = spansOf(tb2);
  function drawTwist(t) {
    if (!has('TW1', 'TW2', 'TW1OUT', 'TW2OUT')) { show(tb1, false); show(tb2, false); show(twbg, false); return; }
    const a1 = EV.TW1[0], a2 = EV.TW2[0];
    const on1 = t >= a1 - 0.05 && t < EV.TW1OUT + 0.18, on2 = t >= a2 - 0.05 && t < EV.TW2OUT + 0.18;
    if (show(twbg, t >= a1 - 0.1 && t < EV.TW2OUT + 0.2)) twbg.style.opacity = (E(t, a1 - 0.1, 0.4, 'power2.out') * (1 - E(t, EV.TW2OUT, 0.18, 'power2.in'))).toFixed(3);
    [[on1, tb1, B1, EV.TW1, EV.TW1OUT, 30], [on2, tb2, B2, EV.TW2, EV.TW2OUT, 34]].forEach(([on, el, sp, times, out, rise]) => {
      if (!show(el, on)) return;
      wordsIn(sp, t, times, rise);
      el.style.opacity = (1 - E(t, out, 0.18, 'power2.in')).toFixed(3);
    });
  }
  const big = $('big'), bigS = spansOf(big);
  function drawBig(t) {
    const T = list(EV.BIG);
    if (!show(big, T.length > 0 && has('BIGOUT') && t >= T[0] - 0.05 && t < EV.BIGOUT + 0.16)) return;
    wordsIn(bigS, t, T, 40);
    big.style.opacity = (1 - E(t, EV.BIGOUT, 0.16, 'power2.in')).toFixed(3);
  }

  // ================================================================ end card
  const endg = $('endg'), emark = $('emark'), ew = $('ew'), ewa = ew.querySelector('.a'), ewb = ew.querySelector('.b');
  const etag = $('etag'), erule = $('erule'), ephone = $('ephone'), efacts = $('efacts'), eline = $('eline');
  const btn = $('btn'), cur = $('cur'), ewS = spansOf(ewa);
  function rise(el, t, a, on, dy) {
    if (!show(el, on && a != null && t >= a)) return;
    const p = E(t, a, 0.36);
    el.style.opacity = clamp((t - a) / 0.12, 0, 1);
    el.style.transform = `translateY(${((1 - p) * (dy || 20)).toFixed(1)}px)`;
  }
  function drawEnd(t) {
    const on = has('ENDIN') && t >= EV.ENDIN;
    endg.style.opacity = on ? E(t, EV.ENDIN, 0.6, 'power2.out') : 0;
    if (show(emark, on && t >= EV.ENDIN + 0.12)) {
      const p = E(t, EV.ENDIN + 0.12, 0.42, 'back.out(1.6)');
      emark.style.opacity = clamp((t - EV.ENDIN - 0.12) / 0.12, 0, 1);
      emark.style.transform = `scale(${(0.82 + 0.18 * p).toFixed(4)})`;
    }
    const PW = list(EV.PW).length ? list(EV.PW) : [EV.ENDIN + 0.3], last = PW[PW.length - 1];
    if (show(ew, on)) { wordsIn(ewS, t, PW, 24); ewb.style.opacity = clamp((t - last - 0.12) / 0.14, 0, 1); }
    rise(etag, t, last + 0.3, on, 16);
    if (show(erule, on && t >= last + 0.4)) erule.style.transform = `scaleX(${E(t, last + 0.4, 0.6, 'power3.out').toFixed(4)})`;
    rise(ephone, t, has('PHONE') ? EV.PHONE : last + 0.5, on, 24);
    rise(efacts, t, EV.FACTS, on && has('FACTS'));
    rise(eline, t, has('FACTS') ? EV.FACTS + 0.16 : null, on);
    const press = has('PRESS') ? E(t, EV.PRESS, 0.08, 'power2.out') * (1 - E(t, EV.PRESS + 0.14, 0.2, 'power2.out')) : 0;
    if (show(btn, on && has('BTN') && t >= EV.BTN)) {
      const p = E(t, EV.BTN, 0.36);
      btn.style.opacity = clamp((t - EV.BTN) / 0.12, 0, 1);
      btn.style.transform = `translateY(${((1 - p) * 26).toFixed(1)}px) scale(${(1 - 0.05 * press).toFixed(4)})`;
      btn.style.filter = press > 0.01 ? `brightness(${(1 - 0.12 * press).toFixed(3)})` : 'none';
    }
    if (show(cur, on && has('CUR') && t >= EV.CUR)) {
      const p = E(t, EV.CUR, 0.44, 'power3.inOut');
      const x = S.mix(980, 620, p), y = S.mix(1700, 1360, p) - 30 * Math.sin(Math.PI * p);
      cur.style.opacity = clamp((t - EV.CUR) / 0.1, 0, 1);
      cur.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) scale(${(1 - 0.12 * press).toFixed(3)})`;
    }
  }

  // ================================================================ grade, grain
  const cool = $('cool'), warm = $('warm'), grain = $('grain'), scrim = $('scrim');
  const GRADE = { night: [0.30, 0], day: [0, 0.16], eve: [0, 0.12], end: [0, 0.20] };
  function drawGrade(t) {
    const g = (shotAt(t).d.grade) || 'day', [c, w] = GRADE[g] || GRADE.day;
    cool.style.opacity = c;
    warm.style.opacity = w;
    scrim.style.opacity = g === 'end' ? 0 : 1;
    const fi = Math.floor(t * 30), r = S.rng(fi * 7919 + 13);
    grain.style.transform = `translate(${Math.floor(r() * 540)}px,${Math.floor(r() * 960)}px)`;
  }

  function render(t) {
    drawShots(t);
    drawGrade(t);
    stepper(chip, EV.CHIP, EV.CHIPOUT, t, 14);
    drawDyk(t);
    stepper(tag, EV.TAG, EV.TAGOUT, t, 20);
    drawRing(t);
    drawCall(t);
    drawDoc(t);
    drawTwist(t);
    drawBig(t);
    drawCaps(t);
    drawEnd(t);
  }
  S.play(render, { loop: false });
})();
