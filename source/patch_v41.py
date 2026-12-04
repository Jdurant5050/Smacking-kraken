import sys
src, blockf, out = sys.argv[1:4]
s = open(src, encoding='utf-8').read()
block = open(blockf, encoding='utf-8').read()
def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (a[:70], s.count(a))
    s = s.replace(a, b)
# css + html
rep("#puz{top:50%;transform:translate(-50%,-50%)}",
    "#puz{top:50%;transform:translate(-50%,-50%)}\n"
    "#scene{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:min(380px,calc(100% - 32px));display:flex;flex-direction:column;gap:8px;padding:12px;z-index:3}\n"
    "#scene h2{font-family:var(--display);font-weight:400;font-size:20px;margin:0}\n"
    "#sc-who{margin:0;font-weight:700;font-size:14px;letter-spacing:.06em}\n"
    "#sc-line{margin:0;font-size:18px;line-height:1.3;min-height:4.4em}\n"
    "#sc-btns{display:flex;gap:8px}\n#sc-btns button{flex:1;min-height:52px}\n#sc-next{background:var(--butter)}\n"
    "#rooms{flex-wrap:wrap}\n#hud.open{z-index:4}")
rep('      <button id="b-sound" type="button" aria-pressed="true">Sound: ON</button>',
    '      <button id="b-sound" type="button" aria-pressed="true">Sound: ON</button>\n      <button id="b-story" type="button" aria-pressed="true">Story: ON</button>')
rep('  <div class="card" id="puz" hidden>',
    '  <div class="card" id="scene" hidden>\n    <h2 id="sc-title"></h2>\n    <p id="sc-who"></p>\n    <p id="sc-line" aria-live="polite"></p>\n'
    '    <div id="sc-btns"><button id="sc-next" type="button">Next</button><button id="sc-skip" type="button">Skip story</button></div>\n  </div>\n'
    '  <div class="card" id="puz" hidden>')
rep('<button id="r-medal" type="button">Medals</button>', '<button id="r-medal" type="button">Medals</button><button id="r-story" type="button">Story</button>')
rep('Build 4.0, Loot Swim.', 'Build 4.1, Story.')
# state
rep("medals: {}};", "medals: {}, story: true, sceneAt: 0};")
rep("  if (d.st && typeof d.st === 'object')",
    "  if (typeof d.story === 'boolean') S.story = d.story;\n  { const sa = int(d.sceneAt, 0, 9999); if (sa !== null) S.sceneAt = sa; }\n  if (d.st && typeof d.st === 'object')")
# hud
rep("  $('b-sound').setAttribute('aria-pressed', String(S.sound));",
    "  $('b-sound').setAttribute('aria-pressed', String(S.sound));\n  $('b-story').textContent = 'Story: ' + (S.story ? 'ON' : 'OFF');\n  $('b-story').setAttribute('aria-pressed', String(S.story));")
# a scene plays before the lock of its level, once
rep("function setupLock() {\n  phase = 'locked'; released = false; boss = null; lvlPts = 0;",
    "function setupLock() {\n  phase = 'locked'; released = false; boss = null; lvlPts = 0;\n"
    "  if (S.story && STORY.scenes[S.level] && S.sceneAt < S.level) {\n"
    "    lock.type = 'scene'; lock.token++; $('puz').hidden = true;\n"
    "    playScene(STORY.scenes[S.level], () => { S.sceneAt = S.level; save(); setupLock(); hud(); });\n"
    "    return;\n  }")
rep("  if (paused || rocket) return;\n  initAudio();\n  if (phase === 'swim')", "  if (scene) { nextLine(); return; }\n  if (paused || rocket) return;\n  initAudio();\n  if (phase === 'swim')")
rep("  rl += ((ride > 0 ? 1 : 0) - rl) * Math.min(1, dt * 4);", "  tickStory(dt, active);\n  rl += ((ride > 0 ? 1 : 0) - rl) * Math.min(1, dt * 4);")
rep("  drawHome();\n", "  drawHome();\n  if (S.story) drawCast();\n")
rep("  drawPower();\n  drawRocket();", "  drawPower();\n  drawRocket();\n  if (S.story && chat) drawChat();")
rep("say('Space was fine. I left soup on.', 3.5);", "say(S.story ? 'Space was fine. But my friends are down here. Also I left soup on.' : 'Space was fine. I left soup on.', 3.5);")
# cage room
rep("for (const id of ['craft', 'tank', 'farm', 'medal'])", "for (const id of ['craft', 'tank', 'farm', 'medal', 'story'])", 2)
rep("room === 'medal' ? 'Medals' : 'Seafarm'", "room === 'medal' ? 'Medals' : room === 'story' ? 'Story' : 'Seafarm'")
rep("  if (room === 'medal') { medalPanel(); return; }", "  if (room === 'medal') { medalPanel(); return; }\n  if (room === 'story') { storyPanel(); return; }")
# input
rep("$('o-close').addEventListener('click', closePanel);",
    "$('o-close').addEventListener('click', closePanel);\n$('b-story').addEventListener('click', () => setStory(!S.story));\n$('sc-next').addEventListener('click', nextLine);\n$('sc-skip').addEventListener('click', endScene);")
rep("/* ---------- input ---------- */", block + "/* ---------- input ---------- */")
open(out, 'w', encoding='utf-8').write(s)
print('patched', len(s))
