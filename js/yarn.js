/* 背景毛線：兩股細線從頁面頂端一路蜿蜒到底，偶爾繞一個圈。
   線在白色區域可見，經過有底色的區塊與照片時會「穿到後面」。
   捲動時線會跟著被「拉出來」（減少動態效果的使用者則直接整條顯示）。 */
(function () {
  const NS = 'http://www.w3.org/2000/svg';
  const svg = document.createElementNS(NS, 'svg');
  svg.id = 'yarn'; svg.setAttribute('aria-hidden', 'true');
  const strands = [
    { color: '#6584a7', op: .55, w: 1.3, dx: 0,  rs: 1,   ph: 0 },   // 品牌藍
    { color: '#3d4655', op: .22, w: 1,   dx: 7,  rs: .86, ph: .5 }   // 淡灰，跟藍線交纏
  ].map(s => { const p = document.createElementNS(NS, 'path'); Object.assign(s, { el: p });
    p.setAttribute('fill', 'none'); p.setAttribute('stroke', s.color); p.setAttribute('stroke-opacity', s.op);
    p.setAttribute('stroke-width', s.w); p.setAttribute('stroke-linecap', 'round'); svg.appendChild(p); return s; });
  document.body.prepend(svg);

  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let H = 0, W = 0, lens = [], rt = 0, AX = null, AY = -40;
  // 有開場畫面時：先等毛線球畫好，線頭才開始拉出來
  let ready = still || !document.getElementById('yarnAnchor');

  function build() {
    W = document.documentElement.clientWidth;
    svg.style.height = '0px';
    H = document.documentElement.scrollHeight;
    svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
    svg.style.height = H + 'px';
    const mob = W < 700, amp = W * (mob ? .36 : .4), loopR = mob ? 70 : 150;
    const loops = Math.max(3, Math.round(H / 1300));           // 大約每 1300px 繞一個圈
    strands.forEach(s => s.el.setAttribute('stroke-opacity', s.op * (mob ? .7 : 1)));   // 手機版字比較擠，線再淡一點
    // 起點：開場毛線球拉出的線頭（沒有開場畫面的頁面就從頂端開始）
    const anc = document.getElementById('yarnAnchor');
    if (anc) { const r = anc.getBoundingClientRect(); AX = r.left + scrollX; AY = r.top + scrollY; } else { AX = null; AY = -40; }
    const ease = innerHeight * .9;                                // 線頭離開毛線球後，用這段距離慢慢接上主要路線
    const L0 = AY + ease, span0 = H - L0;                          // 繞圈只出現在開場畫面之後
    strands.forEach(s => {
      let d = '', step = 5;
      for (let y = AY; y <= H + 40; y += step) {
        const t = y / H, tl = (y - L0) / span0;
        // 主要的左右擺動：兩個不同頻率的正弦疊加，看起來比較自然
        let x = W / 2 + amp * (.72 * Math.sin(t * Math.PI * 2 * (H / 2600) + 1.1 + s.ph * .3)
                               + .28 * Math.sin(t * Math.PI * 2 * (H / 900) + s.ph));
        let yy = y;
        // 繞圈：在固定幾個位置疊一個圓
        const k = tl * loops - .5, n = Math.round(k), f = k - n;     // f 在每個圈的中心附近為 0
        const span = .13;
        if (Math.abs(f) < span && n >= 0 && n < loops) {
          const u = (f + span) / (2 * span);                          // 0 → 1
          const a = u * Math.PI * 2, r = loopR * s.rs * Math.sin(u * Math.PI);
          const dir = n % 2 ? 1 : -1;
          x += dir * r * Math.sin(a); yy += -r * (1 - Math.cos(a)) * .9;
        }
        if (AX !== null && y < AY + ease) {                          // 從線頭平順地接到主要路線
          const e = (y - AY) / ease, sm = e * e * (3 - 2 * e);
          x = AX + (x - AX) * sm; x += s.dx * sm;
        } else x += s.dx;
        d += (d ? 'L' : 'M') + x.toFixed(1) + ' ' + yy.toFixed(1);
      }
      s.el.setAttribute('d', d);
    });
    lens = strands.map(s => s.el.getTotalLength());
    strands.forEach((s, i) => { s.el.style.strokeDasharray = lens[i]; });
    draw();
  }

  function draw() {
    // 頁面高度變了（圖片、資料載入後）就重畫，確保線一路延伸到底
    if (Math.abs(document.documentElement.scrollHeight - H) > 40 && !rt) { rt = setTimeout(() => { rt = 0; build(); }, 150); }
    const p = !ready ? 0 : still ? 1 : Math.max(0, Math.min(1, (scrollY + innerHeight * 1.02 - AY) / (H - AY)));
    strands.forEach((s, i) => { s.el.style.strokeDashoffset = lens[i] * (1 - p); });
  }

  let raf = 0;
  addEventListener('scroll', () => { if (!raf) raf = requestAnimationFrame(() => { raf = 0; draw(); }); }, { passive: true });
  const rebuild = () => { clearTimeout(rt); rt = setTimeout(() => { rt = 0; build(); }, 150); };
  addEventListener('resize', rebuild);
  new ResizeObserver(() => { if (Math.abs(document.documentElement.scrollHeight - H) > 40) rebuild(); }).observe(document.body);
  addEventListener('load', build);
  build();
  if (!ready) setTimeout(() => {
    ready = true;
    strands.forEach(s => s.el.style.transition = 'stroke-dashoffset 1.8s cubic-bezier(.5,0,.3,1)');
    draw();
    setTimeout(() => strands.forEach(s => s.el.style.transition = ''), 1900);
  }, 1500);
})();
