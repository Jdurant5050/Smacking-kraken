import sys
src, blockf, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
block = open(blockf, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:80], s.count(a))
    s = s.replace(a, b)
# css + html
rep("#pz-heat{", "#royal{white-space:pre-line}\n#puz{max-height:calc(100% - 12px);overflow:auto}\n"
    "#pz-pad{flex:1 1 100%;height:170px;border:3px dashed var(--ink);border-radius:12px;background:#E9F3E4;display:flex;align-items:center;justify-content:center;text-align:center;padding:10px;font-size:15px;touch-action:none;-webkit-user-select:none;user-select:none}\n"
    "#score{position:relative}\n#score.kinged::after{content:'KING APPROVED';position:absolute;right:6px;bottom:-9px;transform:rotate(-7deg);background:var(--butter);border:2px solid var(--ink);border-radius:6px;font-size:11px;font-weight:700;padding:1px 5px;letter-spacing:.04em}\n#pz-heat{")
rep('<button id="o-close" type="button">Close and keep smacking</button>', '<button id="o-reset" type="button">Start a new game</button>\n      <button id="o-close" type="button">Close and keep smacking</button>')
rep('<button id="b-buzz" type="button" aria-pressed="true">Buzz: ON</button>', '<button id="b-buzz" type="button" aria-pressed="true">Buzz: FULL</button>')
rep('Build 4.2, by royal appointment. The King insisted.', 'Build 4.3, by royal appointment. The King insisted.')
# state
rep("safeAt: 0, buzz: true};", "safeAt: 0, buzz: true, buzzLv: 2, ktro: 0, finale: false};")
rep("  if (typeof d.buzz === 'boolean') S.buzz = d.buzz;",
    "  if (typeof d.buzz === 'boolean') S.buzz = d.buzz;\n"
    "  { const bl = int(d.buzzLv, 0, 2); S.buzzLv = bl !== null ? bl : S.buzz ? 2 : 0; S.buzz = S.buzzLv > 0; }\n"
    "  { const kt = int(d.ktro, 0, 9999); if (kt !== null) S.ktro = kt; }\n"
    "  if (d.finale === true) S.finale = true;")
rep("function buzz(p) { if (!S.buzz) return; try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) {} }",
    "/* Buzz dial: 0 off, 1 light (short, and only the important buzzes), 2 full. Contests pass must=true so their clues always come through. */\n"
    "function buzz(p, must) {\n  const lv = S.buzzLv;\n  if (!lv) return;\n"
    "  if (lv === 1 && !must) { if (!Array.isArray(p) && p < 20) return; p = Array.isArray(p) ? p.map((v, i) => i % 2 ? v : Math.max(8, Math.round(v * 0.5))) : Math.round(p * 0.5); }\n"
    "  try { if (navigator.vibrate) navigator.vibrate(p); } catch (e) {}\n}")
# hud
rep("  $('b-buzz').textContent = 'Buzz: ' + (S.buzz ? 'ON' : 'OFF');\n  $('b-buzz').setAttribute('aria-pressed', String(S.buzz));",
    "  $('b-buzz').textContent = 'Buzz: ' + BUZZNAME[S.buzzLv];\n  $('b-buzz').setAttribute('aria-pressed', String(S.buzzLv > 0));")
rep("  $('count').lastChild.textContent = pointsLabel();",
    "  $('count').lastChild.textContent = pointsLabel();\n  $('b-menu').lastChild.nodeValue = S.story && decree === 'menu' ? 'Royal Menu' : 'Menu';\n  $('score').classList.toggle('kinged', S.story && S.level >= 5);")
rep("  const [head, text] = signText();", "  let [head, text] = signText();\n  if (S.story && decree === 'sign') text += ' Long live the King.';")
rep("$('b-buzz').addEventListener('click', () => { S.buzz = !S.buzz; if (S.buzz) buzz([20, 40, 20]); save(); hud(); });", "$('b-buzz').addEventListener('click', cycleBuzz);\n$('o-reset').addEventListener('click', e => resetGame(e.currentTarget));")
# locks and contests
rep("function setupLock() {\n  phase = 'locked'; released = false; boss = null; lvlPts = 0;", "function setupLock() {\n  phase = 'locked'; released = false; boss = null; lvlPts = 0;\n  if (lock.game) lock.game.dead = true;\n  lock.game = null;")
rep("  } else if (L >= 7 && L % 3 === 1) {\n    lock.type = 'pairs';", "  } else if (L >= 10 && L % 6 === 4) {\n    lock.type = 'pairs';")
rep("  } else if (S.story && (L === 4 || L % 6 === 2) && S.safeAt < L) {\n    safeGame(token);\n  }", "  } else if (S.story && (L === 4 || L % 6 === 2 || (L >= 7 && L % 6 === 1)) && S.safeAt < L) {\n    startContest(token);\n  }")
rep("  if (lock.type === 'safe') safeFrame();", "  if (lock.game) gameFrame();")
rep("    else if (lock.type === 'timing') timingTap();",
    "    else if (lock.type === 'timing') timingTap();\n"
    "    else if (lock.game && !lock.game.done) { const g = lock.game; if (g.kind === 'knock') GAMES.knock.tap(g); else if (g.kind === 'nibble') GAMES.nibble.pull(g); else if (g.kind === 'stamp') GAMES.stamp.tap(g); else if (g.kind === 'safe') GAMES.safe.stop(g); }")
# story: gifts from friends, finale, buzz-only voices
rep("playScene(STORY.scenes[S.level], () => { S.sceneAt = S.level; save(); setupLock(); hud(); });",
    "playScene(STORY.scenes[S.level], () => {\n      const sc = STORY.scenes[S.level];\n      S.sceneAt = S.level;\n"
    "      if (sc.give) { for (const k of SWK) S.parts[k] += sc.give; S.station = true; announce('Your friends chipped in: ' + sc.give + ' of every material.', 5); }\n"
    "      save(); setupLock(); hud();\n    });")
rep("rocket = 0; say(S.story ? 'Space was fine. But my friends are down here. Also I left soup on.' : 'Space was fine. I left soup on.', 3.5);",
    "rocket = 0;\n    if (S.story && !S.finale) { S.finale = true; save(); playScene(STORY.finale, () => { say('Space was fine. I left soup on. We all did.', 3.5); }, true); }\n"
    "    else say(S.story ? 'Space was fine. I left soup on. We all did.' : 'Space was fine. I left soup on.', 3.5);")
rep("  announce('The ' + who() + ' built a space ship and released ITSELF. Into space.', 6);",
    "  announce(S.story ? 'Everyone piles into the space ship. Dave brings the bucket. Nobody invited the King.' : 'The ' + who() + ' built a space ship and released ITSELF. Into space.', 6);")
rep("function voice(id) {\n  buzz(SIG[id] || 12);\n", "function voice(id) {\n  buzz(SIG[id] || 12);\n  return; /* build 4.3: characters speak by buzz only. The tones below are kept in case that changes. */\n")
# tougher tuning
rep("function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1) * (ride > 0 ? 1.5 : 1); }", "function setZone() { zone = 30 * u * (S.gear === 'pan' ? 1.3 : 1) * (ride > 0 ? 1.5 : 1) * tuneZone(); }")
rep("(1 + 0.07 * Math.min(10, S.level - 1))", "tuneSpeed()")
rep("Math.min(0.85, 0.3 + L * 0.07)", "Math.min(0.92, 0.36 + L * 0.08)")
rep("speed: (105 + Math.min(8, L) * 8) * u", "speed: (110 + Math.min(10, L) * 10) * u")
# cage
rep("  if (room === 'medal') { medalPanel(); return; }", "  if (room === 'medal') { medalPanel(); kingShelf(); return; }")
rep("/* ---------- input ---------- */", block + "/* ---------- input ---------- */")
open(out, 'w', encoding='utf-8').write(s)
print('patched', len(s))
