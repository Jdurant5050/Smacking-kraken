import sys
src, blockf, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
block = open(blockf, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)

# --- html
rep('<button id="r-farm" type="button">Seafarm</button>', '<button id="r-farm" type="button">Seafarm</button><button id="r-medal" type="button">Medals</button>')
rep('New ones hide in the garbage.</p>', 'New ones hide in the garbage. <small>Build 4.0, Loot Swim.</small></p>')

# --- content
rep("  sailor:  {w: 60,  cross: 9,   pts: 3, mat: 'boing'},",
    "  sailor:  {w: 60,  cross: 9,   pts: 3, mat: 'boing'},\n"
    "  car:     {w: 90,  cross: 5.5, pts: 2, mat: 'metal'},\n"
    "  bus:     {w: 150, cross: 7.5, pts: 3, mat: 'metal'},\n"
    "  icecream:{w: 110, cross: 6.5, pts: 4, mat: 'rubber'},\n"
    "  house:   {w: 130, cross: 10,  pts: 6, mat: 'wood'},\n"
    "  sub:     {w: 110, cross: 7,   pts: 6, mat: 'metal'},\n"
    "  jetski:  {w: 76,  cross: 5.2, pts: 5, mat: 'rubber'},\n"
    "  duckling:{w: 50,  cross: 8,   pts: 2, mat: 'rubber'},")
rep("const BOSSES = ['Sir Quacks-a-Lot', 'King Quack the Damp', 'Party Quack', 'Admiral Quack'];",
    "const BOSSES = ['Sir Quacks-a-Lot', 'King Quack the Damp', 'Party Quack', 'Admiral Quack', 'Count Quackula', 'Professor Quackers', 'Dame Quack of the Deep', 'Quackzilla Junior'];")

# --- state, save, merge
rep("pets: {}, farm: {crop: '', grow: 0}};",
    "pets: {}, farm: {crop: '', grow: 0},\n  st: {smacks: 0, doubles: 0, inks: 0, bosses: 0, swims: 0, perfect: 0, haul: 0, rides: 0}, medals: {}};")
rep("let rocket = 0, mate = null;", "let rocket = 0, mate = null, sw = null, ride = 0, rideDone = false, rl = 0, twist = 'none', hudBot = 0;")
rep("function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1); }", "function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1) * (ride > 0 ? 1.5 : 1); }")
rep("function save() { try {", "function save() { award(); try {")
rep("  if (!hasOutfit(S.outfit)) S.outfit = 'plain';\n}",
    "  if (d.st && typeof d.st === 'object') for (const k of Object.keys(S.st)) { const v = int(d.st[k], 0, 1e9); if (v !== null) S.st[k] = v; }\n"
    "  if (d.medals && typeof d.medals === 'object') for (const m of MEDALS) if (d.medals[m.id] === true) S.medals[m.id] = true;\n"
    "  if (!hasOutfit(S.outfit)) S.outfit = 'plain';\n}")

# --- waves, layout
rep("  const t = reduced ? 0 : time;\n  return surfY + Math.sin(x * 0.012 + t * 0.9) * 9 * u + Math.sin(x * 0.03 - t * 1.3) * 4 * u + Math.sin(x * 0.07 + t * 2) * 1.5 * u;",
    "  if (isLandLevel()) return surfY;\n  const t = reduced ? 0 : time, a = twist === 'storm' ? 1.9 : 1;\n  return surfY + (Math.sin(x * 0.012 + t * 0.9) * 9 * u + Math.sin(x * 0.03 - t * 1.3) * 4 * u + Math.sin(x * 0.07 + t * 2) * 1.5 * u) * a;")
rep("  const hudB = $('hud').getBoundingClientRect().bottom - box.top;", "  const hudB = $('hud').getBoundingClientRect().bottom - box.top;\n  hudBot = hudB;")

# --- hud
rep("  const L = S.level, lv = 'LEVEL ' + L;\n  if (phase === 'boss')",
    "  const L = S.level, lv = 'LEVEL ' + L;\n  if (phase === 'swim' || phase === 'swimwait') return [lv + ' LOOT SWIM', 'Tap to paddle up. Grab materials. Dodge the grumps.'];\n  if (phase === 'boss')")
rep("(phase === 'locked' && lock.type === 'riddle')", "(phase === 'locked' && lock.type !== 'none')")
rep("  return [lv + ': THEY RELEASED THE ' + who().toUpperCase() + ' BECAUSE', REASONS[(L - 4) % REASONS.length]];",
    "  return [lv + ': THEY RELEASED THE ' + who().toUpperCase() + ' BECAUSE', isLandLevel() ? 'Someone released it at the beach. Next to a road.' : REASONS[(L - 4) % REASONS.length]];")
rep("    : phase === 'boss' ? 'Boss: ' + (boss ? boss.hp : 0) + ' hits left' : 'Level clear!';",
    "    : phase === 'boss' ? 'Boss: ' + (boss ? boss.hp : 0) + ' hits left'\n    : phase === 'swim' && sw ? 'Loot: ' + sw.n + (ride > 0 ? '' : '') : 'Level clear!';")
rep("  $('ink').hidden = phase === 'locked';", "  $('ink').hidden = phase === 'locked' || phase === 'swim';")

# --- locks
rep("  } else if (L === 3) {\n    lock.type = 'order'; lock.pos = 0;",
    "  } else if (L >= 5 && L % 6 === 5) {\n"
    "    lock.type = 'odd';\n"
    "    const R = ODD[Math.floor(L / 6) % ODD.length];\n"
    "    puzShow('Level ' + L + ': Odd one out', R.q);\n"
    "    R.a.map((text, i) => ({text, i})).sort(() => Math.random() - 0.5).forEach(o => puzBtn(o.text, b => {\n"
    "      if (o.i === R.ok) { msg(R.yes); chime(2); for (const x of $('pz-btns').children) x.disabled = true; later(token, 1100, () => unlock(R.line)); }\n"
    "      else { b.disabled = true; msg('Not that one. ' + R.hint); tone([200, 150], 0.15, 0.1); }\n"
    "    }));\n"
    "  } else if (L >= 7 && L % 3 === 1) {\n"
    "    lock.type = 'pairs';\n"
    "    pairsGame(token);\n"
    "  } else if (L === 3) {\n    lock.type = 'order'; lock.pos = 0;")
rep("  if (isShipLevel()) announce('Battleship level! Sailors first, then the big ship.', 4);",
    "  twist = twistFor(S.level); ride = 0; rideDone = false; setZone();\n"
    "  if (isShipLevel()) announce('Battleship level! Sailors first, then the big ship.', 4);\n"
    "  else if (isLandLevel()) announce('Land level! Smack the traffic. A big friend may give you a lift.', 4.5);\n"
    "  else if (twist !== 'none') announce(TWISTTXT[twist], 4.5);")

# --- spawn / hit / gain
rep("let speed = W / T.cross * (1 + 0.07 * Math.min(8, S.level - 1));", "let speed = W / T.cross * (1 + 0.07 * Math.min(10, S.level - 1)) * (twist === 'storm' ? 1.15 : 1);")
rep("t.hp = t.max = Math.min(9, 3 + S.level);", "t.hp = t.max = Math.min(12, 3 + S.level);")
rep("t.name = 'The S.S. Unsmackable'; } }", "t.name = 'The S.S. Unsmackable'; } else if (isLandLevel()) t.name = \"The Mayor's Parade Duck\"; }")
rep("function inZone(t) { return !t.fly && ringGap(t)", "function inZone(t) { return !t.fly && !t.down && ringGap(t)")
rep("  const sy = wave(t.x);\n  hits++;", "  const sy = wave(t.x);\n  hits++; S.st.smacks++;")
rep("t.boost = t.inked ? 0 : 1.2;",
    "t.boost = t.inked ? 0 : 1.2;\n    if (!t.ship && S.level >= 5 && t.hp > 0 && t.hp % 3 === 0) for (const sd of [-1, 1]) { const dk = spawn('duckling'); dk.dir = sd; dk.x = t.x + sd * 80 * u; }")
rep("    launch(t); boss = null; phase = 'chain'; chainT = 0;\n    announce('Level ' + S.level + ' clear! Uh oh. Here come the guards.', 4.5);",
    "    launch(t); boss = null; phase = 'swimwait'; chainT = 0; S.st.bosses++;\n    announce('Level ' + S.level + ' clear! Quick, grab the loot before the guards come.', 4);")
rep("  S.score += n;\n  if (phase === 'play') lvlPts += n;", "  if (ride > 0) n *= 2;\n  S.score += n;\n  if (phase === 'play') lvlPts += n;")
rep("  inkT = S.pets.puff ? 8 : 6; inkBurst = 0.001;", "  inkT = S.pets.puff ? 8 : 6; inkBurst = 0.001; S.st.inks++;")
rep("'DOUBLE! +' + dbl); chime(2); }", "'DOUBLE! +' + dbl); S.st.doubles++; chime(2); }")

# --- tap
rep("  if (paused || rocket) return;\n  initAudio();\n  if (phase === 'locked') {", "  if (paused || rocket) return;\n  initAudio();\n  if (phase === 'swim') { swimTap(); return; }\n  if (phase === 'locked') {")
rep("  if (phase === 'chain' || (tent.on && tent.t < 0.8)) return;", "  if (phase === 'chain' || phase === 'swimwait' || (tent.on && tent.t < 0.8)) return;")

# --- update
rep("  time += dt;\n  const sp = S.slow ? 0.5 : 1, active = phase === 'play' || phase === 'boss';",
    "  if (phase === 'swim' && sw) { updateSwim(dt); return; }\n  time += dt;\n  const sp = S.slow ? 0.5 : 1, active = phase === 'play' || phase === 'boss';")
rep("const max = phase === 'boss' ? 1 : tutorial() ? 1 : Math.min(4, 1 + S.level);",
    "const max = phase === 'boss' ? 1 : tutorial() ? 1 : Math.min(4, 1 + S.level) + (twist === 'rush' ? 1 : 0) + (S.level >= 9 ? 1 : 0);")
rep("      if (isShipLevel()) pool = ['sailor', 'sailor', 'sailor', 'gunboat', 'gunboat', 'raft'];",
    "      if (L >= 6) pool = pool.concat(['jetski', 'jetski']);\n"
    "      if (L >= 7) pool = pool.concat(['sub', 'sub']);\n"
    "      if (isShipLevel()) pool = ['sailor', 'sailor', 'sailor', 'gunboat', 'gunboat', 'raft'];\n"
    "      if (isLandLevel()) pool = ['car', 'car', 'bus', 'icecream', 'house'];")
rep("      spawnT = tutorial() ? 0.8 : L < 4 ? rand(1.5, 2.6) : rand(1.0, 1.9);", "      spawnT = (tutorial() ? 0.8 : L < 4 ? rand(1.5, 2.6) : rand(1.0, 1.9)) * (twist === 'rush' ? 0.65 : 1);")
rep("    if (phase === 'play' && lvlPts >= goal()) {\n      boss = spawn('boss'); phase = 'boss';",
    "    if (isLandLevel() && phase === 'play' && !rideDone && lvlPts >= goal() * 0.4) startRide();\n    if (phase === 'play' && lvlPts >= goal()) {\n      boss = spawn('boss'); phase = 'boss';")
rep("    t.age += dt; t.kick = Math.max(0, t.kick - dt * 2); t.boost = Math.max(0, t.boost - dt);",
    "    t.age += dt; t.kick = Math.max(0, t.kick - dt * 2); t.boost = Math.max(0, t.boost - dt);\n"
    "    if (t.type === 'sub') t.down = !t.inked && !t.fly && (t.age % 3.4) > 2.1;\n"
    "    if (t.type === 'jetski' && !t.inked && !t.fly && (t.age % 2.4) < 0.6) t.boost = Math.max(t.boost, 0.1);")
rep("  if (phase === 'chain') {\n    chainT += dt;",
    "  rl += ((ride > 0 ? 1 : 0) - rl) * Math.min(1, dt * 4);\n"
    "  if (ride > 0 && (ride -= dt) <= 0) endRide();\n"
    "  if (phase === 'swimwait') { chainT += dt; if (chainT > 1.8) startSwim(); }\n"
    "  if (phase === 'chain') {\n    chainT += dt;")

# --- drawing
rep("  switch (t.type) {", "  if (!drawExtra(t)) switch (t.type) {")
rep("  const floatY = H - Math.max(r * 2.5, 118 * u) + (reduced ? 0 : Math.sin(time * 1.5) * 5 * u);",
    "  const floatY = lerp(H - Math.max(r * 2.5, 118 * u), surfY + r * 0.9, rl) + (reduced ? 0 : Math.sin(time * 1.5) * 5 * u);")
rep("function draw() {\n  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);", "function draw() {\n  if (phase === 'swim' && sw) { drawSwim(); return; }\n  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);")
rep("  wavePath(140); ctx.fillStyle = 'rgba(160,216,208,.75)'; ctx.fill();", "  wavePath(140); ctx.fillStyle = 'rgba(160,216,208,.75)'; ctx.fill();\n  if (isLandLevel()) drawLand();")
rep("  ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 3.5 * u; ctx.lineJoin = 'round'; ctx.stroke();",
    "  ctx.strokeStyle = 'rgba(255,255,255,.8)'; ctx.lineWidth = 3.5 * u; ctx.lineJoin = 'round'; ctx.stroke();\n  if (twist === 'fog' && released && (phase === 'play' || phase === 'boss')) drawFog();")
rep("  drawChain();\n  const k = drawKraken();", "  drawChain();\n  if (rl > 0.02) drawRide();\n  const k = drawKraken();")

# --- cage rooms
rep("for (const id of ['craft', 'tank', 'farm'])", "for (const id of ['craft', 'tank', 'farm', 'medal'])", 2)
rep("room === 'tank' ? 'Aquarium' : 'Seafarm'", "room === 'tank' ? 'Aquarium' : room === 'medal' ? 'Medals' : 'Seafarm'")
rep("  if (room === 'farm') { farmPanel(); return; }", "  if (room === 'medal') { medalPanel(); return; }\n  if (room === 'farm') { farmPanel(); return; }")

# --- new code block
rep("/* ---------- input ---------- */", block + "/* ---------- input ---------- */")
open(out, 'w', encoding='utf-8').write(s)
print('patched', len(s))
