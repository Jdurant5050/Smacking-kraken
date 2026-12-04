/* ---------- builds 4.1 to 4.3: story. All story text lives in STORY, so it is easy to change or remove. ---------- */
/* Speakers: K = the Kraken (called squid while small), D = Dave, R = the King, F = the Department,
   B = Bigfoot, N = Nessie, Y = the Yeti, M = Mothman. A scene plays once, the first time its level starts. */
const CAST = {D: 'DAVE, LEVER GUARD', R: 'THE KING', F: 'THE DEPARTMENT', B: 'BIGFOOT', N: 'NESSIE', Y: 'THE YETI', M: 'MOTHMAN', G: 'ROYAL SEAGULL', C: 'HERALD CRAB'};
const STORY = {
  scenes: {
    1: {title: 'Chapter 1: Release the Squid', lines: [
      ['R', 'Release the Kraken!'],
      ['D', 'Sire, it is... quite small. It is a squid.'],
      ['R', 'Then release the squid! I have guests.'],
      ['K', 'Nobody asked if I was busy. I was busy. I was alone, but I was busy.']]},
    2: {title: 'Chapter 2: Paperwork', lines: [
      ['F', 'Kraken Release Request, form 7B. Reason for release?'],
      ['D', 'The King says the navy looked at us funny.'],
      ['F', 'That is a valid reason. STAMP.'],
      ['K', 'I have a poster of Nessie. Nobody would ever stamp Nessie.']]},
    3: {title: 'Chapter 3: Dave', lines: [
      ['D', 'Hey. Sorry about the chains. It is the job.'],
      ['K', 'You could just ask me, you know.'],
      ['D', 'Ask you? ...Is that allowed?'],
      ['F', 'It is not on the form.']]},
    4: {title: 'Chapter 4: Fan Mail', lines: [
      ['K', 'Dear Bigfoot. I am your biggest fan. I am also the biggest. Please write back.'],
      ['D', 'Are you writing fan mail in there?'],
      ['K', 'No. ...Do you have a stamp?'],
      ['F', 'We have MANY stamps.']]},
    5: {title: 'Chapter 5: A Reply', lines: [
      ['D', 'Mail for you. It smells like a forest.'],
      ['B', 'Dear Kraken. Nobody believes in me either. Want to be friends? P.S. I cannot swim.'],
      ['K', 'HE WROTE BACK. Dave. DAVE. He wrote back.'],
      ['D', 'That is great, buddy. ...I said buddy. Do not tell the King.']]},
    6: {title: 'Chapter 6: Field Trip', lines: [
      ['R', 'Release it on the beach! The traffic annoys me.'],
      ['F', 'A land release is form 7C. STAMP.'],
      ['B', 'I will meet you there. Look for the blurry guy.'],
      ['K', 'A friend. In person. Act normal. I have never once acted normal.']]},
    7: {title: 'Chapter 7: The Bucket', lines: [
      ['D', 'The guards have a lunchroom. I saved you a seat. Well. A bucket.'],
      ['K', 'You saved me a bucket?'],
      ['D', 'It is a nice bucket.'],
      ['K', 'Nobody ever saved me a bucket.']]},
    8: {title: "Chapter 8: The King's Birthday", lines: [
      ['R', 'It is my birthday! Release the Kraken at the navy!'],
      ['D', 'Sire, that is OUR navy.'],
      ['R', 'And it is MY birthday.'],
      ['F', 'Birthdays are a valid reason. STAMP.']]},
    9: {title: 'Chapter 9: A Visitor', lines: [
      ['N', 'Bigfoot says you are all right. I brought a casserole. It is mostly lake.'],
      ['K', 'You are real. You are in my CAGE.'],
      ['N', 'Everyone needs somewhere to be, dear.'],
      ['D', 'Should I... leave the gate open a little?']]},
    10: {title: 'Chapter 10: Form 1A', lines: [
      ['D', 'I filled out a new form. Form 1A. "Ask the Kraken nicely."'],
      ['F', 'There is no form 1A.'],
      ['D', 'There is now. I drew the boxes myself.'],
      ['F', '...The boxes are very neat. STAMP.']]},
    11: {title: 'Chapter 11: The King Asks', lines: [
      ['R', 'Kraken. I am told I must ask. Would you PL... PLEA... I decree that you WANT to.'],
      ['K', 'Close enough. I was going anyway. My friends are watching.'],
      ['R', 'I have friends. They are busy. All of them. Forever.'],
      ['F', 'Noted. STAMP.']]},
    12: {title: 'Chapter 12: Monster Night', lines: [
      ['Y', 'I brought snacks. They are frozen. Everything I own is frozen.'],
      ['M', 'I brought a lamp. Nobody touch the lamp.'],
      ['B', 'Dave, you are sitting in my blurry spot.'],
      ['D', 'Sorry, Mr. Foot.'],
      ['K', 'This is the best night of my life. Nobody release me. I am busy. With FRIENDS.']]},
    13: {title: 'Chapter 13: The True King of the Seas', lines: [
      ['R', 'I have ordered a statue. Of me. Smacking a ship. With my own royal arms.'],
      ['D', 'Sire, you have never smacked a ship.'],
      ['R', 'The statue has. That is what counts.'],
      ['K', 'Can my friends come to the unveiling?'],
      ['R', 'NO. ...How many are there now? I am not jealous. Write down that I am not jealous.'],
      ['G', 'WRITE DOWN THAT HE IS JEALOUS!']]},
    14: {title: 'Chapter 14: The Space Ship', give: 3, lines: [
      ['K', 'I am building a space ship. I do not know why. I think I just like building.'],
      ['B', 'We brought parts. Nessie brought a casserole dish. It is load-bearing now.'],
      ['D', 'I brought the bucket. For the trip. You said everyone gets a seat.'],
      ['C', 'Toot! By order of the King, nobody may leave the sea! ...I was told to say that. Good luck.'],
      ['G', 'NOBODY MAY EAT THE CHEESE!']]}
  },
  /* plays once, when the space ship first launches */
  finale: {title: 'Finale: Everyone Goes to Space', lines: [
    ['K', 'Seat check. Bigfoot. Nessie. Yeti. Mothman. Dave. Bucket.'],
    ['D', 'All here, buddy.'],
    ['R', 'I am NOT hiding behind the snack box. This is a royal inspection. Of space.'],
    ['G', 'ROYAL INSPECTION OF CHEESE!'],
    ['K', '...Fine. He can come. Somebody save him a bucket. Do not tell him it was me.'],
    ['K', 'I used to be alone and busy. Now I am just busy.']]},
  /* things the shore crew says during play. Stage 0 = levels 1 to 3, 1 = 4 to 6, 2 = 7 to 10, 3 = 11 and up. */
  chatter: [
    ['Dave: Sorry! It is the job!', 'The King: I could do that. I choose not to.', 'The Department: Smack logged. Form 7B.', 'Dave: Nice one. I mean. Bad squid.'],
    ['Dave: Good smack, buddy!', 'The Department: Please smack inside the lines.', 'The King: Why is Dave cheering? Dave, cheer for ME.', 'Dave: Bigfoot wrote back, huh?'],
    ['Dave: Your bucket is saved for lunch!', 'The King: Is it having fun? Make it stop having fun.', 'The Department: Form 1A is not a real form. Yet.', 'Dave: Nessie says hi!'],
    ['Dave: That is my friend down there!', 'The King: I am the true king of the seas. Ask anyone I pay.', 'The Department: STAMP. For fun this time.', 'The King: I did not WANT a bucket anyway.']
  ]
};
let scene = null, chat = null, chatT = 9, chatN = 0;
function voice(id) {
  if (id === 'K') tone([180, 250], 0.12, 0.08);
  else if (id === 'D') tone([330, 300], 0.12, 0.07);
  else if (id === 'R') tone([150, 130], 0.16, 0.09, 'triangle');
  else if (id === 'F') noise(0.12, 1200, 0.08);
  else if (id === 'B') tone([110, 100], 0.18, 0.1, 'triangle');
  else if (id === 'N') tone([520, 600], 0.14, 0.07);
  else if (id === 'Y') tone([260, 250], 0.16, 0.07);
  else tone([700, 760], 0.12, 0.06);
}
function showLine() {
  const ln = scene.sc.lines[scene.i], n = scene.sc.lines.length;
  $('sc-title').textContent = scene.sc.title;
  $('sc-who').textContent = (ln[0] === 'K' ? 'THE ' + who().toUpperCase() : CAST[ln[0]]) + '  (' + (scene.i + 1) + ' of ' + n + ')';
  $('sc-line').textContent = ln[1];
  $('sc-next').textContent = scene.i === n - 1 ? 'Done' : 'Next';
  voice(ln[0]);
}
function playScene(sc, done, pause) {
  scene = {sc, i: 0, done, pause: !!pause};
  if (pause) paused = true;
  $('scene').hidden = false;
  showLine();
  try { $('sc-next').focus({preventScroll: true}); } catch (e) {}
}
function endScene() {
  if (!scene) return;
  const s = scene;
  scene = null; $('scene').hidden = true;
  if (s.pause) paused = false;
  s.done();
  try { cv.focus({preventScroll: true}); } catch (e) {}
}
function nextLine() {
  if (!scene) return;
  initAudio();
  if (++scene.i >= scene.sc.lines.length) endScene(); else showLine();
}
function setStory(on) {
  S.story = on;
  if (!on) { chat = null; if (scene) endScene(); }
  save(); hud();
}
function storyPanel() {
  const keys = Object.keys(STORY.scenes).map(Number).sort((a, b) => a - b);
  $('c-parts').textContent = 'The story so far. A new chapter plays the first time you reach its level. Tap one to hear it again.';
  $('c-list').textContent = '';
  const t = roomBtn(S.story ? 'Story is ON. Tap to turn scenes and shore chatter off.' : 'Story is OFF. Tap to turn it back on.', true, () => { setStory(!S.story); craftPanel(); });
  t.setAttribute('aria-pressed', String(S.story));
  for (const L of keys) {
    const sc = STORY.scenes[L], open = S.level >= L;
    roomBtn(open ? sc.title + '. Tap to replay.' : 'Chapter ' + L + ': not yet. Reach level ' + L + '.', open, () => { closeCraft(); playScene(sc, () => {}, true); });
  }
}
/* Dave stands by the lever in a diving bowl. The shore crew's chatter shows above him. */
function drawCast() {
  ctx.save(); ctx.translate(homeX(), H); ctx.scale(u * 0.8, u * 0.8);
  ink(3);
  line(181, -6, 181, 4); line(193, -6, 193, 4);
  box(176, -36, 22, 30, '#3F7CAC');
  disc(187, -48, 11, '#FFF4E0'); dot(183, -49, 1.8); dot(191, -49, 1.8);
  ctx.beginPath(); ctx.arc(187, -46, 5, 0.2, Math.PI - 0.2); ctx.stroke();
  ctx.beginPath(); ctx.arc(187, -48, 17, 0, 7); ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.fill(); ctx.stroke();
  ctx.restore();
}
function drawChat() {
  const fs = Math.max(14, 14 * u);
  ctx.font = '700 ' + fs + 'px ' + BODY;
  label(wrap(chat.text, Math.min(W - 40, 240 * u)), homeX() + 150 * u, H - 62 * u, fs, '#FFFFFF', false);
}
function tickStory(dt, active) {
  if (S.story && active && !tutorial() && (chatT -= dt) <= 0) {
    const st = S.level <= 3 ? 0 : S.level <= 6 ? 1 : S.level <= 10 ? 2 : 3, set = STORY.chatter[st];
    chat = {text: set[chatN++ % set.length], t: 3.8}; chatT = rand(15, 24);
  }
  if (chat && (chat.t -= dt) <= 0) chat = null;
}

