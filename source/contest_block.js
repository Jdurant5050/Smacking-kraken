/* ---------- build 4.3: five contests you play by feel, the King's trophy shelf, buzz dial, tougher tuning ---------- */
/* Tuning in one place. To make the game easier again, put these back to: zoneShrink 0, speedStep 0.07, speedCap 10. */
const TUNE = {zoneShrink: 0.03, zoneLevels: 8, speedStep: 0.085, speedCap: 12};
const tuneZone = () => 1 - TUNE.zoneShrink * clamp(S.level - 3, 0, TUNE.zoneLevels);
const tuneSpeed = () => 1 + TUNE.speedStep * Math.min(TUNE.speedCap, S.level - 1);
const BUZZNAME = ['OFF', 'LIGHT', 'FULL'];

const CONTESTS = ['safe', 'knock', 'stamp', 'seek', 'nibble'];
const CNAME = {safe: 'Crack the safe', knock: "Dave's secret knock", stamp: 'Department stamps', seek: 'Bigfoot hide and seek', nibble: "Nessie's nibble"};
const KTROPHY = ['Golden Me (small)', 'Best King, Voted by the King', "World's Okayest Swan Driver", 'Participation Trophy (Solid Gold)', 'Trophy for Having the Most Trophies', 'Golden Me (large)'];
const SAFES = [
  {intro: 'I took your Nessie poster. It is in my safe. A TRUE king of the seas could open it by feel.', win: 'Lucky. The poster is ugly anyway. I am keeping the frame.', lose: 'HA. I win. I am the true king of the seas. Have your silly poster.'},
  {intro: "Dave's bucket is mine now. Everything is. Crack my safe or eat off the floor.", win: 'That safe was already broken. Everyone knows that.', lose: 'Slow. Very slow. I opened it faster in my head.'},
  {intro: 'I locked up the casserole. I do not even like it. That is not the point.', win: 'I was going to open it anyway. As a gift. To me.', lose: 'Another win for the true king of the seas. Me. Write that down.'},
  {intro: 'There is no Form 1A. If there were, it would be in this safe. It is not. Do not look.', win: 'You saw nothing. That is a different form.', lose: 'The safe stays mostly shut. A triumph. For me.'}
];
const CTEXT = {
  knock: {intro: 'DAVE: "The guards have a secret knock. Feel it, then knock it back." THE KING: "I invented knocking."', win: 'I was going to teach it that knock. I just forgot it.', lose: 'HA. It cannot even knock. I knock beautifully.'},
  stamp: {intro: 'THE DEPARTMENT: "Stamp the approved forms only. Approved is two short buzzes. Denied is one long buzz." THE KING: "I approve of me."', win: 'Those were the easy forms. I pre-stamped them. In spirit.', lose: 'Wrong stamps! The paperwork is ruined! I win paperwork!'},
  seek: {intro: 'BIGFOOT: "Hide and seek. Slide a finger around the woods. More buzzing means warmer." THE KING: "I can hide too. Watch."', win: 'I was hiding as well. Nobody looked. So I won mine.', lose: 'I found him first. In my heart.'},
  nibble: {intro: 'NESSIE: "Hold still, dear. Little tugs are me teasing. Pull on the BIG tug." THE KING: "Fishing is a sport of kings. I assume."', win: 'That fish swam here from MY side of the sea.', lose: 'Too soon, too late, too squid.'}
};
const HECKLE = ['THE KING: "Wrong! Delightful."', 'THE KING: "Colder than my heart. Which is very warm, actually."', 'THE KING: "I would have had it by now."', 'THE KING: "Are you even feeling? FEEL harder."'];
const HEAT = ['Cold  ○○○○', 'Cool  ●○○○', 'Warm  ●●○○', 'Warmer  ●●●○', 'HOT!  ●●●●'];
const clock = () => performance.now() / 1000;
const safePos = () => (Math.sin(clock() * (S.slow ? 0.55 : 0.95)) + 1) / 2;
const safeTol = () => S.slow ? 0.12 : 0.09;
function gLater(g, ms, fn) { setTimeout(() => { if (lock.game === g && !g.dead) fn(); }, ms); }
const slowX = () => S.slow ? 1.5 : 1;
function gInfo(text) { const d = document.createElement('div'); d.id = 'pz-heat'; d.textContent = text; $('pz-btns').appendChild(d); return d; }
function heckle(g) { return HECKLE[(g.miss - 1) % HECKLE.length]; }
/* ticks that get faster and longer as you get closer: the shared "hot and cold" feel */
function heatTick(g, d, tol) {
  const now = performance.now(), heat = d < tol ? 4 : d < tol * 2.2 ? 3 : d < tol * 3.7 ? 2 : d < tol * 5.5 ? 1 : 0;
  if (now - g.last >= (heat === 4 ? 85 : 130 + d * 900)) { g.last = now; buzz(heat === 4 ? 30 : 8 + heat * 4, true); tone([heat === 4 ? 900 : 300 + heat * 110], 0.03, 0.04); }
  return heat;
}
function blindBtn(g, onText) {
  puzBtn('Hide the clue. Feel only. Bonus prize.', b => {
    if (g.done) return;
    g.blind = !g.blind; g.heat = -1;
    b.textContent = g.blind ? 'Show the clue again.' : 'Hide the clue. Feel only. Bonus prize.';
    b.setAttribute('aria-pressed', String(g.blind));
    if (onText) onText();
  });
}
const GAMES = {
  safe: {
    start(g) {
      g.C = SAFES[Math.floor(S.st.safes / CONTESTS.length) % SAFES.length];
      g.target = rand(0.12, 0.88); g.last = 0; g.heat = -1;
      puzShow("The King's Contest: crack the safe", 'THE KING: "' + g.C.intro + '"');
      $('pz-track').hidden = false; $('pz-zone').hidden = true;
      g.el = gInfo(HEAT[0]);
      puzBtn('Stop the dial', () => GAMES.safe.stop(g));
      blindBtn(g);
    },
    frame(g) {
      const p = safePos(), d = Math.abs(p - g.target);
      $('pz-arrow').style.left = (p * 100).toFixed(1) + '%';
      const heat = heatTick(g, d, safeTol());
      if (heat !== g.heat) { g.heat = heat; g.el.textContent = g.blind ? 'Clue hidden. Feel for the fastest ticking.' : HEAT[heat] + (heat === 4 ? ' Stop now!' : ''); }
    },
    stop(g) {
      if (g.done) return;
      if (Math.abs(safePos() - g.target) < safeTol()) {
        g.n++; buzz([40, 30, 90], true); tone([200, 120], 0.2, 0.14, 'triangle');
        if (g.n >= 3) { endContest(g, g.miss <= 2, g.C.win, g.C.lose); return; }
        g.target = rand(0.12, 0.88); g.heat = -1;
        msg('CLUNK. Tumbler ' + g.n + ' of 3 is open. Find the next spot.');
      } else { g.miss++; buzz(12, true); tone([180, 150], 0.1, 0.06); msg(heckle(g) + ' Tumblers open: ' + g.n + ' of 3.'); }
    }
  },
  /* feel a rhythm of short and long pauses, then knock it back */
  knock: {
    start(g) {
      puzShow("The King's Contest: Dave's secret knock", CTEXT.knock.intro);
      g.el = gInfo('Feel the knock...');
      puzBtn('Knock', () => GAMES.knock.tap(g));
      puzBtn('Feel it again', () => { if (!g.done && !g.playing) GAMES.knock.play(g); });
      g.round = 0; GAMES.knock.make(g); gLater(g, 900, () => GAMES.knock.play(g));
    },
    make(g) { const n = g.round ? 4 : 3; g.gaps = Array.from({length: n}, () => 0); g.gaps[1 + Math.floor(Math.random() * (n - 1))] = 1; if (g.round && Math.random() < 0.5) g.gaps[0] = 1; },
    play(g) {
      g.listening = false; g.playing = true; g.taps = [];
      let t = 0, shown = '';
      const beat = i => gLater(g, t, () => {
        buzz(35, true); tone([150, 110], 0.06, 0.1, 'triangle');
        shown += (i ? (g.gaps[i - 1] ? '  —  ' : ' ') : '') + '●'; g.el.textContent = shown;
      });
      for (let i = 0; i <= g.gaps.length; i++) { beat(i); if (i < g.gaps.length) t += (g.gaps[i] ? 720 : 300) * slowX(); }
      gLater(g, t + 500, () => { g.playing = false; g.listening = true; msg('Your turn. Knock it back: ' + (g.gaps.length + 1) + ' knocks. The dash is the long pause.'); });
    },
    tap(g) {
      if (g.done || !g.listening) return;
      g.taps.push(performance.now()); buzz(20, true); tone([150, 110], 0.06, 0.08, 'triangle');
      if (g.taps.length <= g.gaps.length) return;
      g.listening = false;
      const thr = 500 * slowX(), ok = g.gaps.every((v, i) => ((g.taps[i + 1] - g.taps[i]) > thr ? 1 : 0) === v);
      if (ok) {
        g.n++; buzz([40, 30, 90], true);
        if (g.n >= 2) { endContest(g, g.miss <= 2, CTEXT.knock.win, CTEXT.knock.lose); return; }
        msg('DAVE: "That is the knock! One more, a bit longer."'); g.round = 1; GAMES.knock.make(g);
      } else {
        g.miss++;
        if (g.miss >= 5) { endContest(g, false, CTEXT.knock.win, CTEXT.knock.lose); return; }
        msg(heckle(g) + ' Feel it again.');
      }
      gLater(g, 1100, () => GAMES.knock.play(g));
    }
  },
  /* forms slide by. Two short buzzes means approved: stamp it. One long buzz means denied: leave it. */
  stamp: {
    start(g) {
      puzShow("The King's Contest: Department stamps", CTEXT.stamp.intro);
      g.el = gInfo('Get ready...');
      puzBtn('STAMP', () => GAMES.stamp.tap(g));
      blindBtn(g, () => GAMES.stamp.show(g));
      g.i = 0; g.total = 8;
      do { g.seq = Array.from({length: g.total}, () => Math.random() < 0.55); } while (g.seq.filter(Boolean).length < 3 || g.seq.filter(v => !v).length < 2);
      gLater(g, 1200, () => GAMES.stamp.next(g));
    },
    show(g) {
      if (!g.cur) return;
      g.el.textContent = 'Form ' + g.i + ' of ' + g.total + ': ' + (g.blind ? '???' : g.cur.ok ? '✔ APPROVED (two short)' : '✖ DENIED (one long)');
    },
    next(g) {
      if (g.cur && g.cur.ok && !g.cur.hit) { g.miss++; msg('THE DEPARTMENT: "You missed an approved form. Tut."'); }
      if (g.i >= g.total) { endContest(g, g.miss <= 2, CTEXT.stamp.win, CTEXT.stamp.lose); return; }
      g.cur = {ok: g.seq[g.i], hit: false}; g.i++;
      GAMES.stamp.show(g);
      buzz(g.cur.ok ? [25, 60, 25] : [120], true); tone(g.cur.ok ? [520, 520] : [200, 190], g.cur.ok ? 0.08 : 0.2, 0.06);
      gLater(g, 1800 * slowX(), () => GAMES.stamp.next(g));
    },
    tap(g) {
      if (g.done || !g.cur || g.cur.hit) return;
      g.cur.hit = true; noise(0.14, 1100, 0.08);
      if (g.cur.ok) { g.n++; buzz(45, true); msg('STAMP. Correct. ' + g.n + ' stamped.'); }
      else { g.miss++; buzz(12, true); msg('THE KING: "It stamped a DENIED form! Scandal!"'); }
    }
  },
  /* slide a finger around the woods. Ticking gets faster near Bigfoot. Hold on him to find him. */
  seek: {
    start(g) {
      puzShow("The King's Contest: Bigfoot hide and seek", CTEXT.seek.intro);
      const pad = document.createElement('div');
      pad.id = 'pz-pad'; pad.textContent = 'The blurry woods. Slide or tap a finger around in here.';
      const at = e => { const r = pad.getBoundingClientRect(); g.pos = {x: clamp((e.clientX - r.left) / r.width, 0, 1), y: clamp((e.clientY - r.top) / r.height, 0, 1)}; };
      pad.addEventListener('pointerdown', e => { e.preventDefault(); initAudio(); at(e); });
      pad.addEventListener('pointermove', e => { if (e.buttons || e.pointerType === 'touch') at(e); });
      $('pz-btns').appendChild(pad); g.pad = pad;
      g.el = gInfo(HEAT[0]);
      g.last = 0; g.heat = -1; g.hot = 0; g.t0 = clock(); g.prev = clock();
      GAMES.seek.hide(g);
    },
    hide(g) { g.spot = {x: rand(0.12, 0.88), y: rand(0.15, 0.85)}; g.hot = 0; },
    frame(g) {
      const now = clock(), dt = Math.min(0.1, now - g.prev); g.prev = now;
      if (!g.pos) return;
      const d = Math.hypot(g.pos.x - g.spot.x, g.pos.y - g.spot.y), tol = S.slow ? 0.17 : 0.13, heat = heatTick(g, d, tol);
      if (heat !== g.heat) { g.heat = heat; g.el.textContent = HEAT[heat] + (heat === 4 ? ' Hold it there!' : ''); }
      g.hot = heat === 4 ? g.hot + dt : 0;
      if (g.hot > 0.7) {
        g.n++; buzz([40, 30, 90], true); tone([110, 100], 0.2, 0.12, 'triangle');
        if (g.n >= 2) { endContest(g, clock() - g.t0 < (S.slow ? 75 : 45), CTEXT.seek.win, CTEXT.seek.lose); return; }
        msg('BIGFOOT: "You found the blurry guy. Again! I am hiding somewhere new."'); g.pos = null; g.heat = -1; g.el.textContent = HEAT[0];
        GAMES.seek.hide(g);
      }
    }
  },
  /* hold still. Small buzzes are teases. Pull on the one big tug. */
  nibble: {
    start(g) {
      puzShow("The King's Contest: Nessie's nibble", CTEXT.nibble.intro);
      g.el = gInfo('Hold still...');
      puzBtn('PULL!', () => GAMES.nibble.pull(g));
      g.state = 'wait'; g.seq = 0;
      GAMES.nibble.cast(g);
    },
    cast(g) {
      const id = ++g.seq, fakes = 1 + Math.floor(Math.random() * 3);
      let t = 0;
      g.state = 'wait'; g.el.textContent = 'Hold still...';
      for (let i = 0; i < fakes; i++) {
        t += rand(900, 2000) * slowX();
        gLater(g, t, () => { if (g.seq !== id || g.done) return; g.el.textContent = 'a little tug...'; buzz(12, true); tone([420], 0.04, 0.03); });
      }
      t += rand(1100, 2300) * slowX();
      gLater(g, t, () => {
        if (g.seq !== id || g.done) return;
        g.state = 'bite'; g.el.textContent = 'BIG TUG! Pull!'; buzz([150], true); tone([160, 90], 0.25, 0.14, 'triangle');
        gLater(g, 1300 * slowX(), () => {
          if (g.seq !== id || g.done || g.state !== 'bite') return;
          g.miss++; msg('NESSIE: "Too slow, dear. I got away."');
          if (g.miss >= 5) endContest(g, false, CTEXT.nibble.win, CTEXT.nibble.lose); else GAMES.nibble.cast(g);
        });
      });
    },
    pull(g) {
      if (g.done) return;
      if (g.state === 'bite') {
        g.n++; g.state = 'wait'; buzz([40, 30, 90], true);
        if (g.n >= 3) { endContest(g, g.miss <= 2, CTEXT.nibble.win, CTEXT.nibble.lose); return; }
        msg('NESSIE: "Good pull, dear. ' + g.n + ' of 3."'); GAMES.nibble.cast(g);
      } else {
        g.miss++; buzz(12, true); tone([180, 150], 0.1, 0.06);
        if (g.miss >= 5) { endContest(g, false, CTEXT.nibble.win, CTEXT.nibble.lose); return; }
        msg('Too soon. That was a tease. ' + heckle(g));
      }
    }
  }
};
function startContest(token, kind, practice) {
  kind = kind || CONTESTS[S.st.safes % CONTESTS.length];
  const g = {kind, token, practice: !!practice, miss: 0, n: 0, done: false, dead: false, blind: false};
  lock.game = g;
  if (practice) paused = true; else lock.type = 'contest';
  GAMES[kind].start(g);
  if (practice) puzBtn('Leave practice', () => quitContest(g));
  buzz(SIG.R, true);
  try { $('pz-btns').querySelector('button').focus({preventScroll: true}); } catch (e) {}
}
function quitContest(g) {
  g.dead = true; lock.game = null;
  $('puz').hidden = true; $('pz-zone').hidden = false; $('pz-track').hidden = true;
  if (g.practice) paused = false;
  hud();
}
function gameFrame() {
  const g = lock.game;
  if (!g || g.done || g.dead || scene || (!g.practice && paused)) return;
  if (GAMES[g.kind].frame) GAMES[g.kind].frame(g);
}
function endContest(g, won, winLine, loseLine) {
  g.done = true;
  for (const b of $('pz-btns').querySelectorAll('button')) b.disabled = true;
  let prize = '';
  if (!g.practice) {
    S.st.safes++; S.safeAt = S.level;
    if (won) {
      S.st.contests++; if (g.blind) S.st.blind++;
      const k = pick(SWK), n = g.blind ? 5 : 3;
      S.parts[k] += n; S.station = true; prize = ' Prize: ' + n + ' ' + PARTS[k].toLowerCase() + '.';
    } else { S.ktro++; S.station = true; }
  }
  msg('THE KING: "' + (won ? winLine : loseLine + ' I award myself a trophy.') + '"');
  chime(won ? 4 : 2); buzz(won ? [30, 40, 30, 40, 120] : SIG.R, true);
  save();
  gLater(g, 2200, () => {
    quitContest(g);
    if (g.practice) say(won ? 'Practice makes smacking.' : 'Good thing that did not count.', 2.6);
    else { lock.type = 'none'; announce(won ? 'You won the contest! The King is sulking.' + prize : 'The King says he won and gave himself a trophy. See Cage, then Medals.', 5.5); hud(); }
  });
}
/* shown under the medals: the King's trophies (one per contest he "won") and practice rounds */
function kingShelf() {
  const list = $('c-list'), head = t => { const h = document.createElement('h3'); h.textContent = t; list.appendChild(h); };
  if (!S.story) return;
  head("THE KING'S TROPHY SHELF (" + S.ktro + ')');
  if (!S.ktro) roomBtn('Empty. He is furious about it. He gets a trophy each time you lose a contest.', false);
  for (let i = 0; i < S.ktro; i++) roomBtn("King's trophy " + (i + 1) + ': ' + KTROPHY[i % KTROPHY.length] + '. Awarded by the King, to the King.', false);
  head('PRACTICE A CONTEST (NO PRIZE, NO TROPHY)');
  const free = S.level >= 4 && $('puz').hidden && !lock.game;
  for (const k of CONTESTS) roomBtn(S.level < 4 ? CNAME[k] + '. Opens at level 4.' : free ? 'Practice: ' + CNAME[k] + '.' : CNAME[k] + '. Finish the lock puzzle first.', free, () => { closeCraft(); startContest(0, k, true); });
}
function cycleBuzz() {
  S.buzzLv = (S.buzzLv + 2) % 3; S.buzz = S.buzzLv > 0;
  buzz([30, 40, 30], true); save(); hud();
}
function resetGame(b) {
  if (b.dataset.sure) { try { localStorage.removeItem(KEY); } catch (e) {} location.reload(); return; }
  b.dataset.sure = '1'; b.textContent = 'Tap again to erase this save for good.';
  setTimeout(() => { delete b.dataset.sure; b.textContent = 'Start a new game'; }, 5000);
}

