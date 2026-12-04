/* ---------- build 4.0: loot swim, land level, level twists, new locks, medals ---------- */
const isLandLevel = () => S.level >= 6 && S.level % 4 === 2;
const twistFor = L => (L < 5 || isShipLevel() || isLandLevel()) ? 'none' : ['storm', 'fog', 'rush'][L % 3];
const TWISTTXT = {storm: 'Twist: STORM. Big waves, faster boats.', fog: 'Twist: FOG. Things appear late. Watch the middle.', rush: 'Twist: RUSH HOUR. The sea is packed.'};
const mod = (a, n) => ((a % n) + n) % n;

/* extra lock mini games */
const ODD = [
  {q: 'Three of these float. One sinks. Tap the sinker.', a: ['Rubber duck', 'Beach ball', 'Anchor', 'Pool noodle'], ok: 2, hint: 'Which one is heavy on purpose?', yes: 'Anchors sink. That is their whole job.', line: 'Sunk it.'},
  {q: 'Three are famous monsters. One is just Dave. Tap Dave.', a: ['Nessie', 'Bigfoot', 'Dave', 'Mothman'], ok: 2, hint: 'One of them leans on levers.', yes: 'That is Dave. Hi, Dave.', line: 'Classic Dave.'},
  {q: 'Three are loud. One is quiet. Tap the quiet one.', a: ['Tuba', 'Foghorn', 'Slippers', 'Seagull'], ok: 2, hint: 'Which one is soft and furry?', yes: 'Slippers. Silent and cozy.', line: 'Shhh.'},
  {q: 'Three belong in the sea. One is a mistake. Tap the mistake.', a: ['Kelp', 'Crab', 'Shopping cart', 'Clam'], ok: 2, hint: 'Which one has wheels?', yes: 'A shopping cart. Somebody is in trouble.', line: 'I am keeping the cart.'}
];
const PAIRSETS = [['Boot', 'Tuba', 'Sock'], ['Crab', 'Clam', 'Kelp'], ['Duck', 'Spoon', 'Lamp']];
function pairsGame(token) {
  const names = PAIRSETS[Math.floor(S.level / 3) % PAIRSETS.length], cards = names.concat(names).sort(() => Math.random() - 0.5);
  let open = [], found = 0, busy = false;
  puzShow('Level ' + S.level + ': Match the pairs', 'Tap two cards. Find the three matching pairs. No rush.');
  const btns = cards.map((name, i) => puzBtn('?', b => {
    if (busy || b.disabled || open.includes(i)) return;
    b.textContent = name; b.classList.add('now'); open.push(i); tone([400 + i * 40], 0.12, 0.08);
    if (open.length < 2) return;
    const a = open[0], c = open[1];
    if (cards[a] === cards[c]) {
      btns[a].disabled = btns[c].disabled = true; open = []; found++;
      msg('A pair! ' + found + ' of 3.'); chime(2);
      if (found >= 3) later(token, 900, () => unlock('I matched things. On purpose.'));
    } else {
      busy = true; msg('Not a pair. Remember where they were.');
      later(token, S.slow ? 1700 : 1000, () => { for (const k of open) { btns[k].textContent = '?'; btns[k].classList.remove('now'); } open = []; busy = false; });
    }
  }));
}

/* earned rewards: each medal pays out once */
const MEDALS = [
  {id: 'm100', name: 'Century', how: 'Land 100 smacks.', p: () => S.st.smacks + ' of 100', ok: () => S.st.smacks >= 100, give: {junk: 5}},
  {id: 'm500', name: 'Smack Pro', how: 'Land 500 smacks.', p: () => S.st.smacks + ' of 500', ok: () => S.st.smacks >= 500, give: {metal: 8, goo: 4}},
  {id: 'dbl', name: 'Two-Timer', how: 'Land 10 double smacks.', p: () => S.st.doubles + ' of 10', ok: () => S.st.doubles >= 10, give: {rubber: 4}},
  {id: 'ink', name: 'Ink Artist', how: 'Set off 5 ink blasts.', p: () => S.st.inks + ' of 5', ok: () => S.st.inks >= 5, give: {goo: 4}},
  {id: 'boss', name: 'Boss Bonker', how: 'Beat 5 bosses.', p: () => S.st.bosses + ' of 5', ok: () => S.st.bosses >= 5, give: {quack: 2}},
  {id: 'swim', name: 'Water Level Survivor', how: 'Finish a loot swim.', ok: () => S.st.swims >= 1, give: {wood: 3}},
  {id: 'dry', name: 'Untouchable', how: 'Finish a loot swim with no bonks.', ok: () => S.st.perfect >= 1, gift: 1},
  {id: 'haul', name: 'Big Haul', how: 'Grab 15 materials in one swim.', p: () => 'best ' + S.st.haul, ok: () => S.st.haul >= 15, give: {metal: 5}},
  {id: 'ride', name: 'Piggyback', how: 'Ride on Bigfoot in a land level.', ok: () => S.st.rides >= 1, give: {cloth: 5}},
  {id: 'clean', name: 'Sparkling Sea', how: 'Smack 20 garbage piles.', p: () => Math.min(20, S.cleaned) + ' of 20', ok: () => S.cleaned >= 20, give: {wood: 3, rubber: 3, cloth: 3}},
  {id: 'pets', name: 'Full Tank', how: 'Rescue all 5 pets.', ok: () => PETS.every(q => S.pets[q.id]), give: {quack: 3}},
  {id: 'lv10', name: 'Regular', how: 'Reach level 10.', p: () => 'level ' + S.level, ok: () => S.level >= 10, give: {goo: 5, metal: 5}}
];
const payText = m => m.gift ? m.gift + ' gift for a hero' : Object.keys(m.give).map(k => m.give[k] + ' ' + PARTS[k].toLowerCase()).join(', ');
function award() {
  for (const m of MEDALS) if (!S.medals[m.id] && m.ok()) {
    S.medals[m.id] = true; S.station = true;
    if (m.give) for (const k of Object.keys(m.give)) S.parts[k] += m.give[k];
    if (m.gift) S.gifts += m.gift;
    announce('MEDAL: ' + m.name + '! Reward: ' + payText(m) + '. See Cage, then Medals.', 5.5);
    chime(4);
  }
}
function medalPanel() {
  const have = MEDALS.filter(m => S.medals[m.id]).length;
  $('c-parts').textContent = 'Medals are earned by playing well. Each one pays out once. ' + have + ' of ' + MEDALS.length + ' earned.';
  $('c-list').textContent = '';
  for (const m of MEDALS) {
    const got = !!S.medals[m.id];
    const b = roomBtn(got ? 'EARNED: ' + m.name + '. ' + m.how + ' Paid: ' + payText(m) + '.' : 'Not yet: ' + m.name + '. ' + m.how + (m.p ? ' (' + m.p() + ')' : '') + ' Pays: ' + payText(m) + '.', got, () => { initAudio(); tone([520, 780], 0.2, 0.08); });
    if (got) b.setAttribute('aria-pressed', 'true');
  }
}

/* land level: a beach road, and a lift from Bigfoot */
function startRide() {
  ride = S.slow ? 20 : 14; rideDone = true; S.st.rides++; setZone();
  announce('Bigfoot: "Hop on, little buddy. I have never driven before."', 5);
  say('I am tall now. Double points!', 3); chime(3); buzz([30, 30, 60]);
}
function endRide() { ride = 0; setZone(); announce('Bigfoot: "This is my stop. Tell no one."', 3.5); }
function drawLand() {
  const y = surfY, r = seeded(5);
  ink(3 * u);
  for (let i = 0; i < 7; i++) {
    const bw = (40 + r() * 50) * u, bh = (50 + r() * 90) * u, bx = i * W / 6.5 - 20 * u + r() * 20 * u;
    box(bx, y - 22 * u - bh, bw, bh, ['#F7C6D0', '#E3D4F5', '#BFE3F0', '#FFE2B8'][i % 4]);
    ctx.fillStyle = '#FFFFFF';
    for (let wy = y - 22 * u - bh + 12 * u; wy < y - 36 * u; wy += 22 * u) for (let wx = bx + 8 * u; wx < bx + bw - 12 * u; wx += 18 * u) ctx.fillRect(wx, wy, 8 * u, 10 * u);
  }
  box(-4, y - 22 * u, W + 8, 26 * u, '#8D99A6');
  ctx.setLineDash([16 * u, 14 * u]); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 3 * u; line(0, y - 9 * u, W, y - 9 * u); ctx.setLineDash([]);
}
function drawRide() {
  const k = krakenBox(), x = kx, top = k.hy + k.r * 1.25 + (1 - rl) * 220 * u, step = reduced ? 0 : Math.sin(time * 6) * 4 * u;
  ink(3 * u);
  oval(x, top + 150 * u, 86 * u, 130 * u, FUR);
  tube(x - 70 * u, top + 80 * u, x - 112 * u, top + 30 * u + step, x - 86 * u, top - 6 * u, 22 * u, FUR);
  tube(x + 70 * u, top + 80 * u, x + 112 * u, top + 30 * u - step, x + 86 * u, top - 6 * u, 22 * u, FUR);
  ink(3 * u); disc(x, top + 34 * u, 44 * u, FUR);
  oval(x, top + 44 * u, 26 * u, 18 * u, '#B07A4A');
  dot(x - 10 * u, top + 38 * u, 3.5 * u); dot(x + 10 * u, top + 38 * u, 3.5 * u);
  ctx.beginPath(); ctx.arc(x, top + 46 * u, 8 * u, 0.2, Math.PI - 0.2); ctx.stroke();
}
function drawFog() {
  for (const side of [0, 1]) {
    const g = ctx.createLinearGradient(side ? W : 0, 0, side ? W * 0.62 : W * 0.38, 0);
    g.addColorStop(0, 'rgba(255,255,255,.97)'); g.addColorStop(0.7, 'rgba(255,255,255,.82)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.fillRect(side ? W * 0.62 : 0, 0, W * 0.38, surfY + 14 * u);
  }
}
/* new vehicles and sea tricksters, drawn inside drawTarget's local space */
function drawExtra(t) {
  const wheel = x => { disc(x, -6, 8, '#5B5670'); disc(x, -6, 3, '#C9D2DA'); };
  switch (t.type) {
    case 'car':
      poly([-22, -26, -14, -42, 16, -42, 26, -26], '#BFE3F0');
      box(-40, -26, 80, 18, CAPES[t.v].body);
      wheel(-24); wheel(24);
      return true;
    case 'bus':
      box(-72, -48, 144, 40, '#F2C14E');
      for (let i = -60; i < 60; i += 24) box(i, -42, 16, 14, '#BFE3F0');
      wheel(-46); wheel(46);
      return true;
    case 'icecream':
      poly([-10, -44, 10, -44, 0, -62], '#F2C14E'); disc(0, -66, 9, '#F7C6D0');
      box(-52, -44, 104, 36, '#FFFFFF');
      box(-40, -36, 34, 16, '#BFE3F0'); line(4, -26, 44, -26);
      wheel(-32); wheel(32);
      return true;
    case 'house':
      poly([-48, -58, 0, -88, 48, -58], KR);
      box(-40, -58, 80, 44, '#F7C6D0');
      box(-8, -38, 16, 24, '#8C5A3C'); box(16, -48, 14, 14, '#BFE3F0');
      box(-64, -14, 128, 8, '#8D99A6');
      wheel(-44); wheel(44);
      return true;
    case 'sub':
      line(14, -34, 14, -52); line(14, -52, 26, -52);
      if (!t.down) { box(-10, -34, 22, 22, '#8D99A6'); oval(0, -8, 58, 15, '#8D99A6'); disc(-26, -8, 5, '#BFE3F0'); disc(26, -8, 5, '#BFE3F0'); }
      else disc(26, -52, 4, '#BFE3F0');
      return true;
    case 'jetski':
      disc(-4, -28, 8, '#FFF4E0'); box(-10, -20, 12, 14, '#B24C8F'); line(4, -16, 20, -14);
      poly([-34, -6, 36, -6, 26, 10, -28, 10], '#FFFFFF');
      line(-40, -2, -52, -10); line(-40, 2, -54, 0);
      return true;
    case 'duckling':
      oval(0, -8, 20, 13, '#FFD23F'); disc(16, -22, 10, '#FFD23F');
      poly([24, -24, 34, -21, 24, -17], '#F08A24'); dot(18, -24, 2);
      return true;
  }
  return false;
}

/* ---------- loot swim: a short side-scrolling dive after every boss ---------- */
const SWK = ['wood', 'metal', 'rubber', 'cloth', 'goo', 'junk'];
const SWL = {wood: 'W', metal: 'M', rubber: 'R', cloth: 'C', goo: 'G', junk: 'J', quack: 'Q'};
const BIOMES = [
  {name: 'Kelp Forest', tint: 'rgba(40,120,90,.18)', far: '#3E8E7E'},
  {name: 'Shipwreck Alley', tint: 'rgba(90,70,40,.20)', far: '#6E6A8A'},
  {name: 'Glow Trench', tint: 'rgba(20,20,70,.42)', far: '#4A4A9A'}
];
const SWIMSAY = ['In other games, I am the enemy in this part.', 'A water level. Everyone hates these. I LIVE here.', 'Tap, paddle, sink. A classic.', 'No pipes. No plumbers. Just me.'];
const BONK = ['Bonk.', 'Rude.', 'Excuse you.', 'I saw that coming. Mostly.', 'That was my good side.'];
const swTop = () => hudBot + 16 * u, swBot = () => H - 46 * u;
const hazY = h => h.type === 'jelly' ? h.y + (reduced ? 0 : Math.sin(time * 1.6 + h.ph) * 0.1) : h.y;
function startSwim() {
  const L = S.level, b = BIOMES[(L - 1) % BIOMES.length];
  targets = []; power = null; tent.on = false; boss = null; inkT = 0; ride = 0; bubble = null;
  sw = {x: 0, len: (1500 + Math.min(8, L) * 170) * u, speed: (105 + Math.min(8, L) * 8) * u, yp: (swBot() - swTop()) / 2, vy: 0, items: [], haz: [],
    got: {}, n: 0, coins: 0, bonks: 0, inv: 0, next: W * 0.9, idle: 0, t: 0, taps: 0, biome: b, say: {text: SWIMSAY[S.st.swims % SWIMSAY.length], t: 3.6}};
  phase = 'swim';
  announce('LOOT SWIM: ' + b.name + '. Tap to paddle up!', 4);
  tone([262, 330, 392, 523], 0.5, 0.1, 'triangle');
  hud();
}
function swimTap() {
  if (!sw) return;
  sw.vy = -215 * u; sw.idle = 0; sw.taps++;
  tone([300, 430], 0.08, 0.05);
}
function chunk(wx) {
  const L = S.level, base = rand(0.2, 0.8), r = Math.random(), sp = 48 * u, P = () => pick(SWK);
  const put = (dx, y, kind, k) => sw.items.push({x: wx + dx, y: clamp(y, 0.06, 0.95), kind, k});
  if (r < 0.3) { const k = P(); for (let i = 0; i < 5; i++) put(i * sp, base - Math.sin(i / 4 * Math.PI) * 0.16, 'part', k); }
  else if (r < 0.55) for (let i = 0; i < 4; i++) put(i * sp, base, i % 2 ? 'coin' : 'part', P());
  else if (r < 0.75) { const k = P(); for (let i = 0; i < 6; i++) put(i * sp, base + (i % 2 ? 0.13 : -0.13), i === 5 ? 'coin' : 'part', k); }
  else if (r < 0.93) { put(sp, 0.95, 'chest'); put(0, 0.72, 'coin'); put(sp * 2, 0.72, 'coin'); }
  else put(sp, base, 'part', 'quack');
  if (wx > W * 1.3 && Math.random() < Math.min(0.85, 0.3 + L * 0.07)) {
    const type = pick(L >= 4 ? ['jelly', 'grump', 'eel'] : L >= 2 ? ['jelly', 'grump'] : ['jelly']);
    sw.haz.push({x: wx + rand(40, 160) * u, y: type === 'eel' ? 0.93 : base < 0.5 ? rand(0.62, 0.88) : rand(0.12, 0.38), type, ph: Math.random() * 6});
    if (L >= 6 && Math.random() < 0.4) sw.haz.push({x: wx + rand(190, 250) * u, y: base < 0.5 ? rand(0.6, 0.85) : rand(0.15, 0.4), type: 'jelly', ph: Math.random() * 6});
  }
}
function swimGet(it, sx, sy) {
  it.got = true;
  if (it.kind === 'coin') { S.score += 2; sw.coins++; tone([880, 1320], 0.1, 0.06); pops.push({x: sx, y: sy, text: '+2', life: 0.9}); hud(); return; }
  const add = (k, n) => { S.parts[k] += n; sw.got[k] = (sw.got[k] || 0) + n; sw.n += n; };
  if (it.kind === 'chest') { const k = pick(SWK); add(k, 4); chime(2); buzz(25); pops.push({x: sx, y: sy - 30 * u, text: 'Chest! +4 ' + PARTS[k].toLowerCase(), life: 1.8}); }
  else { add(it.k, 1); tone([520 + (sw.n % 8) * 45], 0.09, 0.08); buzz(8); pops.push({x: sx, y: sy - 20 * u, text: '+1 ' + PARTS[it.k].toLowerCase(), life: 1}); }
  S.station = true; save(); hud();
}
function bonk(sy) {
  sw.bonks++; sw.inv = 1.5; sw.vy = (swTop() + sw.yp > sy ? 1 : -1) * 160 * u;
  let lost = 0;
  const ks = Object.keys(sw.got);
  while (lost < 2 && ks.length) {
    const k = pick(ks);
    if (sw.got[k] > 0 && S.parts[k] > 0) { sw.got[k]--; S.parts[k]--; sw.n--; lost++; } else ks.splice(ks.indexOf(k), 1);
  }
  pops.push({x: W * 0.3, y: swTop() + sw.yp - 40 * u, text: lost ? 'Bonk! Dropped ' + lost : 'Bonk!', life: 1.4});
  sw.say = {text: pick(BONK), t: 1.6};
  tone([200, 110], 0.16, 0.13, 'triangle'); buzz(35); hud();
}
function endSwim() {
  const n = sw.n, dry = sw.bonks === 0;
  S.st.swims++; S.st.haul = Math.max(S.st.haul, n);
  let bonus = '';
  if (dry) { S.st.perfect++; const k = pick(SWK); S.parts[k] += 3; bonus = ' No bonks! Bonus: 3 ' + PARTS[k].toLowerCase() + '.'; }
  const text = 'Swim haul: ' + n + ' materials, ' + sw.coins + ' doubloons.' + bonus + ' Uh oh. Guards.';
  sw = null; phase = 'chain'; chainT = 0; kx = cx; kvx = 0;
  save();
  announce(text, 5.5); chime(dry ? 4 : 3);
  hud();
}
function updateSwim(dt) {
  time += dt;
  const slow = S.slow ? 0.6 : 1, y0 = swTop(), Hb = swBot() - y0, rk = 24 * u, KX = W * 0.3;
  sw.t += dt; sw.x += sw.speed * slow * dt; sw.idle += dt; sw.inv = Math.max(0, sw.inv - dt);
  sw.vy = Math.min(sw.vy + 300 * u * slow * dt, 105 * u * slow);
  /* float assist: if nobody taps for a bit, drift to the middle instead of sinking */
  if (sw.idle > 2.2) sw.vy += ((Hb * 0.5 - sw.yp) * 1.4 - sw.vy) * Math.min(1, dt * 3);
  sw.yp = clamp(sw.yp + sw.vy * dt, rk, Hb - rk);
  if (sw.yp <= rk || sw.yp >= Hb - rk) sw.vy = 0;
  while (sw.next < sw.x + W * 1.2 && sw.next < sw.len - W * 0.2) { chunk(sw.next); sw.next += rand(250, 360) * u; }
  const ky = y0 + sw.yp;
  for (const it of sw.items) {
    if (it.got) continue;
    const sx = it.x - sw.x, sy = y0 + it.y * Hb;
    if (Math.hypot(sx - KX, sy - ky) < 46 * u) swimGet(it, sx, sy);
  }
  if (sw.inv <= 0) for (const h of sw.haz) {
    const sy = y0 + hazY(h) * Hb;
    if (Math.hypot(h.x - sw.x - KX, sy - ky) < 36 * u) { bonk(sy); break; }
  }
  sw.items = sw.items.filter(it => !it.got && it.x - sw.x > -80 * u);
  sw.haz = sw.haz.filter(h => h.x - sw.x > -100 * u);
  if (sw.say && (sw.say.t -= dt) <= 0) sw.say = null;
  for (const p of pops) { p.y -= 30 * u * dt; p.life -= dt; }
  pops = pops.filter(p => p.life > 0);
  if (banner && (banner.t -= dt) <= 0) banner = null;
  if (sw.x >= sw.len) endSwim();
}
function drawPops() {
  for (const p of pops) {
    ctx.globalAlpha = Math.min(1, p.life * 2);
    ctx.font = Math.max(22, 26 * u) + 'px ' + DISPLAY;
    ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
    const half = ctx.measureText(p.text).width / 2, px = clamp(p.x, half + 8, Math.max(half + 8, W - half - 8));
    ctx.lineWidth = 5; ctx.strokeStyle = PAPER; ctx.lineJoin = 'round';
    ctx.strokeText(p.text, px, p.y); ctx.fillStyle = INK; ctx.fillText(p.text, px, p.y);
    ctx.globalAlpha = 1;
  }
}
function drawHaz(h, sx, sy, y1) {
  if (sx > W + 80 || sx < -80) return;
  ink(3 * u);
  if (h.type === 'jelly') {
    for (const k of [-1, 0, 1]) { ctx.beginPath(); ctx.moveTo(sx + k * 9 * u, sy); ctx.quadraticCurveTo(sx + k * 9 * u + 6 * u, sy + 14 * u, sx + k * 9 * u, sy + 28 * u); ctx.stroke(); }
    disc(sx, sy, 20 * u, '#F7C6D0', Math.PI, Math.PI * 2);
    dot(sx - 7 * u, sy - 8 * u, 2.4 * u); dot(sx + 7 * u, sy - 8 * u, 2.4 * u); line(sx - 5 * u, sy - 3 * u, sx + 5 * u, sy - 3 * u);
  } else if (h.type === 'grump') {
    for (let a = 0; a < 8; a++) line(sx + Math.cos(a * 0.785) * 14 * u, sy + Math.sin(a * 0.785) * 14 * u, sx + Math.cos(a * 0.785) * 27 * u, sy + Math.sin(a * 0.785) * 27 * u);
    disc(sx, sy, 18 * u, '#5B5670');
    disc(sx - 6 * u, sy - 1 * u, 4.5 * u, '#FFFFFF'); disc(sx + 6 * u, sy - 1 * u, 4.5 * u, '#FFFFFF');
    dot(sx - 6 * u, sy - 1 * u, 1.8 * u); dot(sx + 6 * u, sy - 1 * u, 1.8 * u);
    ink(3 * u); line(sx - 12 * u, sy - 10 * u, sx - 2 * u, sy - 6 * u); line(sx + 12 * u, sy - 10 * u, sx + 2 * u, sy - 6 * u);
  } else {
    const top = sy + (reduced ? 0 : Math.sin(time * 2 + h.ph) * 8 * u);
    tube(sx + 18 * u, y1 + 16 * u, sx + 26 * u, (y1 + top) / 2, sx, top, 16 * u, '#6B8F47');
    ink(3 * u); dot(sx - 2 * u, top - 3 * u, 2.5 * u); line(sx - 9 * u, top + 4 * u, sx + 3 * u, top + 5 * u);
  }
}
function drawSwimmer(x, y) {
  const r = 22 * u, tilt = clamp(sw.vy / (300 * u), -0.5, 0.5), s = reduced ? 0 : 1;
  ctx.save();
  ctx.globalAlpha = sw.inv > 0 ? 0.6 : 1;
  for (const k of [-1.5, -0.5, 0.5, 1.5]) {
    const a = time * 5 + k;
    tube(x - r, y + k * r * 0.35, x - r * 1.9, y + k * r * 0.6 + Math.sin(a) * r * 0.3 * s, x - r * 2.7, y + k * r * 0.45 + Math.cos(a) * r * 0.35 * s - tilt * r, r * 0.3, KR);
  }
  ctx.translate(x, y); ctx.rotate(Math.PI / 2 + tilt);
  ink(3 * u); mantle(0, r, 0); ctx.fillStyle = KR; ctx.fill(); ctx.stroke();
  if (S.outfit !== 'plain') {
    ctx.save(); mantle(0, r, 0); ctx.clip(); ctx.fillStyle = OUT[S.outfit].hood; ctx.fillRect(-r * 1.3, -r * 2, r * 2.6, r * 1.75); ctx.restore();
    ink(3 * u); mantle(0, r, 0); ctx.stroke();
  }
  for (const sx of [-1, 1]) { disc(sx * r * 0.42, r * 0.28, r * 0.3, '#FFFFFF'); dot(sx * r * 0.42, r * 0.16, r * 0.13); }
  ctx.restore();
}
function drawSwim() {
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.setLineDash([]); ctx.globalAlpha = 1;
  ctx.drawImage(seaImg, 0, 0, W, H);
  const b = sw.biome, y0 = swTop(), y1 = swBot(), Hb = y1 - y0, X = sw.x, KX = W * 0.3, ky = y0 + sw.yp;
  ctx.fillStyle = b.tint; ctx.fillRect(0, 0, W, H);
  /* light rays from the surface */
  ctx.fillStyle = 'rgba(255,255,255,.07)';
  for (let i = 0; i < 4; i++) {
    const rx = mod(i * W * 0.37 - X * 0.08, W * 1.4) - W * 0.2;
    ctx.beginPath(); ctx.moveTo(rx, 0); ctx.lineTo(rx + 50 * u, 0); ctx.lineTo(rx - 60 * u, H); ctx.lineTo(rx - 150 * u, H); ctx.closePath(); ctx.fill();
  }
  /* far layer: pale hills that crawl by slowly, for depth */
  ctx.fillStyle = b.far; ctx.globalAlpha = 0.45;
  for (let i = 0; i < 6; i++) {
    const fx = mod(i * 190 * u - X * 0.3, W + 300 * u) - 150 * u, fh = (70 + (i * 53) % 90) * u;
    ctx.beginPath(); ctx.moveTo(fx - 70 * u, y1 + 20 * u); ctx.quadraticCurveTo(fx, y1 - fh * 2, fx + 70 * u, y1 + 20 * u); ctx.fill();
  }
  /* middle layer: kelp stalks */
  ctx.strokeStyle = b.far; ctx.lineWidth = 7 * u; ctx.lineCap = 'round'; ctx.globalAlpha = 0.7;
  for (let i = 0; i < 5; i++) {
    const mx = mod(i * 230 * u - X * 0.6, W + 200 * u) - 100 * u, mh = (120 + (i * 71) % 110) * u, s = reduced ? 0 : Math.sin(time * 1.2 + i) * 14 * u;
    ctx.beginPath(); ctx.moveTo(mx, y1 + 16 * u); ctx.quadraticCurveTo(mx + s, y1 - mh * 0.5, mx - s, y1 - mh); ctx.stroke();
  }
  ctx.globalAlpha = 1;
  /* sea floor */
  ink(3 * u);
  ctx.beginPath(); ctx.moveTo(-4, H + 4); ctx.lineTo(-4, y1 + 14 * u);
  for (let x = 0; x <= W + 30; x += 30) ctx.lineTo(x, y1 + 14 * u + Math.sin((x + X) * 0.02) * 7 * u);
  ctx.lineTo(W + 4, H + 4); ctx.closePath(); ctx.fillStyle = '#EBD9A8'; ctx.fill(); ctx.stroke();
  /* the way out: back to the cage */
  const ex = sw.len - X + KX + 50 * u;
  if (ex < W + 220 * u) {
    box(ex, y1 - 90 * u, 110 * u, 108 * u, '#9A93B5'); box(ex + 30 * u, y1 - 50 * u, 50 * u, 68 * u, '#352E4A');
    label(['CAGE. Guards waiting.'], ex + 55 * u, y1 - 98 * u, Math.max(13, 13 * u), PAPER, false);
  }
  /* loot */
  const fs = Math.max(14, 15 * u);
  for (const it of sw.items) {
    if (it.got) continue;
    const sx = it.x - X, sy = y0 + it.y * Hb;
    if (sx > W + 60 || sx < -60) continue;
    ink(3 * u);
    if (it.kind === 'coin') { disc(sx, sy, 10 * u, BUTTER); ctx.beginPath(); ctx.arc(sx, sy, 5 * u, 0, 7); ctx.stroke(); }
    else if (it.kind === 'chest') { disc(sx, sy - 12 * u, 20 * u, '#8C5A3C', Math.PI, Math.PI * 2); box(sx - 20 * u, sy - 12 * u, 40 * u, 24 * u, '#B07A4A'); box(sx - 5 * u, sy - 8 * u, 10 * u, 10 * u, BUTTER); }
    else {
      disc(sx, sy, 16 * u, PCOL[it.k]);
      ctx.fillStyle = INK; ctx.font = '700 ' + fs + 'px ' + BODY; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
      ctx.fillText(SWL[it.k], sx, sy + 1);
    }
  }
  for (const h of sw.haz) drawHaz(h, h.x - X, y0 + hazY(h) * Hb, y1);
  drawSwimmer(KX, ky);
  /* near layer: big dark fronds sweep past in front */
  ctx.strokeStyle = 'rgba(42,34,56,.26)'; ctx.lineWidth = 22 * u; ctx.lineCap = 'round';
  for (let i = 0; i < 3; i++) {
    const nx = mod(i * 420 * u - X * 1.7, W + 500 * u) - 250 * u, s = reduced ? 0 : Math.sin(time + i * 2) * 20 * u;
    ctx.beginPath(); ctx.moveTo(nx, H + 10); ctx.quadraticCurveTo(nx + 40 * u + s, H - 150 * u, nx - 20 * u - s, H - 290 * u); ctx.stroke();
  }
  /* how far to go: a track with a marker and the cage at the end */
  const pw = W - 48 * u, py = H - 16 * u;
  ink(4 * u); line(24 * u, py, 24 * u + pw, py);
  ink(3 * u); box(24 * u + pw - 6 * u, py - 12 * u, 12 * u, 24 * u, '#9A93B5'); disc(24 * u + pw * clamp(X / sw.len, 0, 1), py, 8 * u, KR);
  drawPops();
  const px = Math.max(16, 17 * u);
  if (banner) pill(banner.text, y0 + 6 * u, BUTTER, px, cx);
  else if (sw.taps < 3 && sw.t > 1) pill('Tap to paddle up. Stop tapping to sink. Grab the bubbles.', y0 + 6 * u, PAPER, px, cx);
  if (sw.say) pill(sw.say.text, Math.max(y0 + 70 * u, ky - 96 * u), '#FFFFFF', px, KX + 60 * u);
}

