/* ---------- build 4.2: the petty King, his contest (crack the safe by feel), and heavier haptics ---------- */
/* Every speaker has a buzz you can feel: a signature pattern in milliseconds (buzz, pause, buzz...). */
const SIG = {K: [10, 20, 10, 20, 10], D: [15, 60, 15], R: [60, 40, 20, 40, 20], F: [45], B: [90], N: [8, 30, 12, 30, 18], Y: [6, 12, 6, 12, 6, 12, 6], M: [5, 10, 5, 10, 5, 10, 5, 10, 5], G: [5, 5, 5, 5, 5, 5, 30], C: [20, 20, 20, 20, 60]};
const isKingBoss = () => S.story && S.level % 5 === 0 && !isShipLevel() && !isLandLevel();
const KINGSAY = {ouch: ['Unfair!', 'I was not ready!', 'That one did not count!', 'I am telling the Department!', 'My swan! It is a rental!', 'I LET you do that!']};
const CREDIT = ['The King says HE did all that smacking.', 'Official record: smacked by the King. Personally.', 'The King would like it known he was "helping".', "By royal order, that was the King's boss fight."];
const NOTICES = ['You, holding the phone. Stop helping it.', 'I can see you tapping. It is rude.', 'The score up there is mine. I counted it first.',
  'Rate the King five stars. There is no button. Do it anyway.', 'I am the true king of the seas. That thing is a big wet nobody.',
  'Turning Story off will not make me go away. (It will. Please do not.)', 'This level was my idea.', 'Dave is not allowed to have favorites.',
  'I have my own cage now. It is bigger. I am not in it. That would be silly.', 'I bought eight pool noodles. I have tentacles too. See?',
  'That sticker on your score is mine. Do not peel it.', 'I have read your save file. Unimpressive.', 'My trophies are in the Cage. Go and admire them.',
  'The seagull does not speak for me. The crab does not speak for me. I speak for me.', 'If you can read this, bow.', 'I was a tutorial once. In my own game. It was better.'];
const GULL = ['TRUE KING OF THE CHEESE!', 'STOP HELPING THE FISH!', 'FIVE STARS FOR ME, THE BIRD!', 'I CAN SEE YOU SNACKING!', 'MINE! MINE! THE SCORE IS MINE!', 'DAVE HAS A FAVORITE! IT IS ME!', 'BOW TO THE BIRD!'];
const CRAB = ['Toot! Hear ye!', 'Toot toot! Wrong scroll. One moment.', 'TOOT. That is all I know.', 'Hear ye! The seagull is a liar!', 'Toot. I do not get paid for this.'];
const DECREES = [
  {id: 'tuesday', text: () => new Date().getDay() === 2 ? 'Smacking is banned on Tuesdays. It IS Tuesday. I will allow it. Once.' : 'Smacking is banned on Tuesdays. It is not Tuesday. I checked. Carry on.'},
  {id: 'rename', text: () => 'Points are now called King Points. They were always mine.'},
  {id: 'faster', text: () => 'All boats will go faster. To make it look bad.'},
  {id: 'crown', text: () => 'Everything that floats must wear my crown.'},
  {id: 'tax', text: () => 'Smack tax. Every 10th smack, one point is mine.'},
  {id: 'cheer', text: () => 'When it smacks something, you will all cheer for ME.'},
  {id: 'menu', text: () => 'The Menu is now the Royal Menu. Same menu. Better name.'},
  {id: 'sign', text: () => 'Every sign must now end with: Long live the King.'}
];
let decree = null, royalT = 0, noticeT = 30, noticeN = 0, sideN = 0;
function showRoyal(head, text, secs) {
  const el = $('royal');
  /* the sidekicks: the herald crab announces decrees, the seagull repeats notices badly */
  el.textContent = head === 'ROYAL DECREE' ? 'HERALD CRAB: ' + CRAB[sideN % CRAB.length] + '\n' + head + ': ' + text : head + ': ' + text + '\nSEAGULL: ' + GULL[sideN % GULL.length];
  sideN++; el.hidden = false; royalT = secs;
  buzz(head === 'ROYAL DECREE' ? SIG.C : SIG.R); tone([196, 262, 330], 0.3, 0.07, 'triangle');
}
function tickRoyal(dt, active) {
  if (royalT > 0 && (royalT -= dt) <= 0) $('royal').hidden = true;
  if (!S.story) { if (!$('royal').hidden) $('royal').hidden = true; return; }
  if (active && S.level >= 2 && royalT <= 0 && (noticeT -= dt) <= 0) { showRoyal('ROYAL NOTICE', NOTICES[noticeN++ % NOTICES.length], 6); noticeT = rand(34, 52); }
}
function setDecree() {
  const d = S.story && S.level >= 3 ? DECREES[(S.level - 3) % DECREES.length] : null;
  decree = d ? d.id : null;
  if (d) { showRoyal('ROYAL DECREE', d.text(), 7.5); noticeT = Math.max(noticeT, 20); }
  hud();
}
const pointsLabel = () => !S.story ? 'points' : decree === 'rename' ? 'King Points' : phase === 'chain' ? 'points (his, he says)' : 'points';
function kingHit(t) {
  if (decree === 'tax' && hits % 10 === 0 && S.score > 0) { S.score--; pops.push({x: t.x, y: wave(t.x) - 120 * u, text: 'Royal tax: -1', life: 1.6}); }
  if (decree === 'cheer' && hits % 4 === 0) pops.push({x: t.x, y: wave(t.x) - 120 * u, text: 'Hooray for the King!', life: 1.6});
}
function drawCrowns() {
  ink(2.5 * u);
  for (const t of targets) {
    if (t.fly || t.hero || t.type === 'boss') continue;
    const x = t.x, y = wave(t.x) + t.yo - 96 * u, s = 7 * u;
    poly([x - 2 * s, y, x - 2 * s, y - 2 * s, x - s, y - s, x, y - 2.3 * s, x + s, y - s, x + 2 * s, y - 2 * s, x + 2 * s, y], '#F2C14E');
  }
}
/* the King as a boss: a rented swan boat and pool-noodle tentacles, because he copies the Kraken */
function drawKing(t) {
  const wob = reduced ? 0 : Math.sin(time * 5) * 6;
  poly([-70, -40, -108, -62, -84, -20], '#FFFFFF');
  oval(0, -26, 84, 38, '#FFFFFF');
  ctx.beginPath(); ctx.moveTo(62, -40); ctx.quadraticCurveTo(98, -90, 70, -120);
  ink(20); ctx.stroke(); ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 14; ctx.stroke(); ink(3);
  oval(78, -124, 16, 11, '#FFFFFF'); poly([90, -128, 110, -122, 90, -118], '#F08A24'); dot(80, -127, 2.5);
  for (const n of [[-36, -1], [-20, 1], [14, -1], [30, 1]]) {
    ctx.beginPath(); ctx.moveTo(n[0], -52); ctx.quadraticCurveTo(n[0] + n[1] * 18, -82 + wob * n[1], n[0] + n[1] * 8, -108);
    ink(12); ctx.stroke(); ctx.strokeStyle = KR; ctx.lineWidth = 6; ctx.stroke(); ink(3);
  }
  box(-18, -74, 30, 32, '#B24C8F');
  disc(-3, -86, 12, '#FFF4E0'); dot(-7, -88, 2); dot(2, -88, 2); line(-8, -81, 1, -82);
  poly([-15, -96, -15, -110, -9, -102, -3, -112, 3, -102, 9, -110, 9, -96], '#F2C14E');
}

MEDALS.push(
  {id: 'safe', name: 'Safe Hands', how: "Win one of the King's Contests.", ok: () => S.st.contests >= 1, give: {goo: 3, metal: 3}},
  {id: 'five', name: 'Champion of Petty Things', how: "Win 5 of the King's Contests.", p: () => S.st.contests + ' of 5', ok: () => S.st.contests >= 5, give: {quack: 2, goo: 4}},
  {id: 'space', name: 'Everyone Goes to Space', how: 'Launch the space ship with your friends.', ok: () => S.finale === true, gift: 2},
  {id: 'feel', name: 'By Feel Alone', how: "Win a King's Contest with the clue hidden.", ok: () => S.st.blind >= 1, gift: 1},
  {id: 'swan', name: 'Swan Song', how: 'Beat the King in his rented swan.', ok: () => S.st.kings >= 1, give: {quack: 2, cloth: 3}}
);

