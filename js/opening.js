/* 首頁開場：線條畫的毛線球 + 外圈手繞的線。
   毛線球右下方拉出的線頭（#yarnAnchor）就是背景毛線（js/yarn.js）的起點，往下捲就把線一路拉下去。 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const op = document.getElementById('opening'); if (!op) return;
  const ring = document.getElementById('opRing'), ball = document.getElementById('opBall');
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const mk = (tag, attrs, parent) => { const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); parent.appendChild(e); return e; };

  // 外圈：三圈略微歪斜、首尾重疊的線，像手繞上去的
  const rings = [[262, .4, 0], [254, 2.1, .6], [270, 4.2, 1.2]];
  rings.forEach(([R, ph, delay], i) => {
    let d = '';
    for (let a = 0; a <= Math.PI * 2 * 1.06; a += .03) {
      const r = R * (1 + .014 * Math.sin(3 * a + ph) + .008 * Math.sin(5 * a + ph * 2));
      const x = r * Math.cos(a - Math.PI / 2 + ph), y = r * Math.sin(a - Math.PI / 2 + ph);
      d += (d ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1);
    }
    mk('path', { d, class: 'op-line', style: `--d:${delay}s;stroke-opacity:${[.55, .35, .25][i]}` }, ring);
  });

  // 毛線球：外框 + 三組不同角度的纏繞線（用圓形裁切）
  const R = 64;
  const defs = mk('defs', {}, ball), cp = mk('clipPath', { id: 'opClip' }, defs);
  mk('circle', { r: R - .5 }, cp);
  const g = mk('g', { 'clip-path': 'url(#opClip)' }, ball);
  [[-28, 9, .2], [52, 7, .5], [118, 6, .8]].forEach(([rot, n, delay]) => {
    for (let k = 0; k < n; k++) {
      const ry = R * (.12 + .88 * (k + .5) / n);
      mk('ellipse', { rx: R * 1.02, ry: ry.toFixed(1), transform: `rotate(${rot})`, class: 'op-line', style: `--d:${(delay + k * .06).toFixed(2)}s`, pathLength: 1 }, g);
    }
  });
  mk('circle', { r: R, class: 'op-line op-outline', pathLength: 1, style: '--d:0s' }, ball);

  op.querySelectorAll('.op-line').forEach(p => {
    if (!p.getAttribute('pathLength')) p.setAttribute('pathLength', 1);
  });
  requestAnimationFrame(() => requestAnimationFrame(() => op.classList.add('go')));
  if (still) op.classList.add('still');

  // 往下捲：毛線球轉動（線被拉出去），外圈慢慢反方向轉，文字淡出
  const spin = document.getElementById('opSpin'), wheel = ring;
  let raf = 0;
  function upd() {
    raf = 0; const y = Math.min(scrollY, innerHeight * 1.2);
    if (!still) { spin.style.transform = `rotate(${y * .25}deg)`; wheel.style.transform = `rotate(${-y * .03}deg)`; }
    op.style.setProperty('--fade', Math.max(0, 1 - y / (innerHeight * .45)).toFixed(3));
  }
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(upd); }, { passive: true });
  upd();
})();
