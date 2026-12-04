import sys
src, blockf, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
block = open(blockf, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)
# css + html
rep("#rooms{flex-wrap:wrap}",
    "#rooms{flex-wrap:wrap}\n"
    "#royal{position:absolute;right:10px;bottom:10px;max-width:min(72%,310px);background:var(--butter);border-style:dashed;font-size:15px;font-weight:700;line-height:1.25;pointer-events:none;z-index:2}\n"
    "#pz-heat{flex:1 1 100%;font-weight:700;font-size:18px;text-align:center;padding:4px 0;font-variant-numeric:tabular-nums}")
rep('      <button id="b-story" type="button" aria-pressed="true">Story: ON</button>',
    '      <button id="b-story" type="button" aria-pressed="true">Story: ON</button>\n      <button id="b-buzz" type="button" aria-pressed="true">Buzz: ON</button>')
rep('  <div class="card" id="scene" hidden>', '  <div class="card" id="royal" role="status" hidden></div>\n  <div class="card" id="scene" hidden>')
rep('Build 4.1, Story.', 'Build 4.2, by royal appointment. The King insisted.')
# state
rep("haul: 0, rides: 0}, medals: {}, story: true, sceneAt: 0};", "haul: 0, rides: 0, contests: 0, blind: 0, safes: 0, kings: 0}, medals: {}, story: true, sceneAt: 0, safeAt: 0, buzz: true};")
rep("  if (typeof d.story === 'boolean') S.story = d.story;",
    "  if (typeof d.story === 'boolean') S.story = d.story;\n  if (typeof d.buzz === 'boolean') S.buzz = d.buzz;\n  { const sf = int(d.safeAt, 0, 9999); if (sf !== null) S.safeAt = sf; }")
rep("function buzz(p) { try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) {} }", "function buzz(p) { if (!S.buzz) return; try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) {} }")
# hud + sign
rep("  if (phase === 'chain') return [lv + ' CLEAR', 'The guards chained it up again.'];", "  if (phase === 'chain') return [lv + ' CLEAR', S.story ? CREDIT[L % CREDIT.length] : 'The guards chained it up again.'];")
rep("  $('count').firstChild.nodeValue = String(S.score);", "  $('count').firstChild.nodeValue = String(S.score);\n  $('count').lastChild.textContent = pointsLabel();")
rep("  $('b-story').setAttribute('aria-pressed', String(S.story));", "  $('b-story').setAttribute('aria-pressed', String(S.story));\n  $('b-buzz').textContent = 'Buzz: ' + (S.buzz ? 'ON' : 'OFF');\n  $('b-buzz').setAttribute('aria-pressed', String(S.buzz));")
# the contest comes before a tap-release level
rep("    watch(token);\n  }\n}", "    watch(token);\n  } else if (S.story && (L === 4 || L % 6 === 2) && S.safeAt < L) {\n    safeGame(token);\n  }\n}")
rep("  twist = twistFor(S.level); ride = 0; rideDone = false; setZone();", "  twist = twistFor(S.level); ride = 0; rideDone = false; setZone(); setDecree();")
rep("(twist === 'storm' ? 1.15 : 1);", "(twist === 'storm' ? 1.15 : 1) * (decree === 'faster' ? 1.12 : 1);")
rep("""else if (isLandLevel()) t.name = "The Mayor's Parade Duck"; }""", """else if (isLandLevel()) t.name = "The Mayor's Parade Duck"; else if (isKingBoss()) { t.king = true; t.name = 'The King, in the Royal Swan'; } }""")
rep("  hits++; S.st.smacks++;", "  hits++; S.st.smacks++; kingHit(t);")
rep("    if (t.ship) { const s = spawn('sailor');", "    if (t.king) { pops.push({x: t.x, y: sy - 190 * u, text: cycle(KINGSAY, 'ouch', 'k'), life: 1.8}); if (t.hp <= 0) S.st.kings++; }\n    if (t.ship) { const s = spawn('sailor');")
rep("  for (const t of targets) drawTarget(t);", "  for (const t of targets) drawTarget(t);\n  if (decree === 'crown') drawCrowns();")
rep("  const wheel = x => { disc(x, -6, 8, '#5B5670'); disc(x, -6, 3, '#C9D2DA'); };", "  const wheel = x => { disc(x, -6, 8, '#5B5670'); disc(x, -6, 3, '#C9D2DA'); };\n  if (t.type === 'boss' && t.king) { drawKing(t); return true; }")
rep("  if (lock.type === 'timing') $('pz-arrow').style.left = (arrowPos() * 100).toFixed(1) + '%';", "  if (lock.type === 'timing') $('pz-arrow').style.left = (arrowPos() * 100).toFixed(1) + '%';\n  if (lock.type === 'safe') safeFrame();")
# story ticks, haptic signatures, swim warning
rep("  tickStory(dt, active);", "  tickStory(dt, active); tickRoyal(dt, active);")
rep("  if (sw.say && (sw.say.t -= dt) <= 0) sw.say = null;", "  if (sw.say && (sw.say.t -= dt) <= 0) sw.say = null;\n  tickRoyal(dt, false);")
rep("  if (sw.inv <= 0) for (const h of sw.haz) {", "  for (const h of sw.haz) if (!h.warned && h.x - sw.x - KX < 170 * u && Math.abs(y0 + hazY(h) * Hb - ky) < 110 * u) { h.warned = true; buzz([10, 40, 10]); }\n  if (sw.inv <= 0) for (const h of sw.haz) {")
rep("function voice(id) {\n", "function voice(id) {\n  buzz(SIG[id] || 12);\n")
rep("$('b-story').addEventListener('click', () => setStory(!S.story));", "$('b-story').addEventListener('click', () => setStory(!S.story));\n$('b-buzz').addEventListener('click', () => { S.buzz = !S.buzz; if (S.buzz) buzz([20, 40, 20]); save(); hud(); });")
rep("/* ---------- input ---------- */", block + "/* ---------- input ---------- */")
open(out, 'w', encoding='utf-8').write(s)
print('patched', len(s))
