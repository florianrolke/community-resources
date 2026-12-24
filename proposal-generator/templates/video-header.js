/* Scrolling moves the video. Adapted from ../story-telling-header (same author, MIT).
   The file is loaded completely first, because some hosts cannot jump inside a video.
   Never call video.load() here: it resets the length and freezes the picture. */
(function () {
  var hero = document.querySelector('.video');
  if (!hero || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  var video = hero.querySelector('video'), scenes = [].slice.call(hero.querySelectorAll('.scene')),
      beats = [].slice.call(hero.querySelectorAll('.beat')), n = beats.length, now = 0;
  function limit(v) { return Math.max(0, Math.min(1, v)); }
  function ready() { if (isFinite(video.duration) && video.duration > 0) { video.pause(); hero.classList.add('on'); } }
  ['loadedmetadata', 'loadeddata', 'canplaythrough'].forEach(function (e) { video.addEventListener(e, ready); });
  fetch(video.dataset.src).then(function (r) { if (!r.ok) throw 0; return r.blob(); })
    .then(function (b) { video.src = URL.createObjectURL(b); })
    .catch(function () { video.src = video.dataset.src; });
  function draw() {
    requestAnimationFrame(draw);
    var box = hero.getBoundingClientRect(), way = hero.offsetHeight - innerHeight;
    if (box.bottom < 0) return;
    var p = way > 0 ? limit(-box.top / way) : 0, at = p * n;
    if (hero.classList.contains('on')) {
      var goal = p * Math.max(0, video.duration - 0.05);
      if (!isFinite(now)) now = 0;
      now += (goal - now) * 0.16;
      if (Math.abs(goal - now) > 0.005) { try { video.currentTime = now; } catch (e) {} }
    } else {
      scenes.forEach(function (s, i) { s.style.opacity = i === 0 ? 1 : limit((at - i + 0.2) / 0.2); });
    }
    beats.forEach(function (b, i) {
      var t = at - i, show = (i === 0 ? 1 : limit((t - 0.15) / 0.2)) * (i === n - 1 ? 1 : limit((0.95 - t) / 0.2));
      b.style.opacity = show; b.style.pointerEvents = show > 0.5 ? 'auto' : 'none'; b.style.visibility = show ? 'visible' : 'hidden';
    });
  }
  draw();
})();
