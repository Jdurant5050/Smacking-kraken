/* ===== KRAKEN LAB (SK-EXP-001): private development build only. This block is never part of the public game. ===== */
(() => {
  const LAB_KEY = 'skLab.v1', SCHEMA = 1, GAME = 'smacking-kraken', MAX_PRESETS = 12;

  /* Every adjustable setting lives in this list. A future setting (speed, wind-up, sound...) is one more entry. */
  const PARAMS = {
    hitZone: {
      label: 'Hit forgiveness', min: 1, max: 1.5, step: 0.05, def: 1, apply: setZone,
      help: [
        'What it changes: how wide the two smack rings are. A target counts as hit when it is inside a ring at the moment the arms land.',
        'Why a designer adjusts it: this is the game’s "forgiveness". It decides how exact your timing has to be.',
        'Higher: more taps land. Feels generous and relaxed. Lower: you need better timing. Feels sharper and more earned.',
        'Tradeoff: too wide and there is nothing left to get good at, so hits stop feeling special. Too narrow and misses feel unfair.'
      ]
    }
  };
  const BUILTIN = [
    {name: 'Original baseline', values: {hitZone: 1}},
    {name: 'Forgiving variant A', values: {hitZone: 1.25}}
  ];

  const round2 = v => Math.round(v * 100) / 100;
  const defaults = () => { const o = {}; for (const k of Object.keys(PARAMS)) o[k] = PARAMS[k].def; return o; };
  const same = (a, b) => Object.keys(PARAMS).every(k => a[k] === b[k]);
  const fmt = v => v.toFixed(2) + '×';
  const cleanName = s => s.replace(/[\u0000-\u001f\u007f]/g, '').trim();

  /* Returns {values} or {error}. Rejects, never clamps: a bad preset changes nothing. */
  function checkValues(v) {
    if (!v || typeof v !== 'object' || Array.isArray(v)) return {error: 'The preset has no settings in it. Nothing was changed.'};
    for (const k of Object.keys(v)) if (!Object.prototype.hasOwnProperty.call(PARAMS, k)) return {error: 'Unknown setting "' + String(k).slice(0, 30) + '". Nothing was changed.'};
    const out = defaults();
    for (const k of Object.keys(PARAMS)) {
      if (!Object.prototype.hasOwnProperty.call(v, k)) continue;
      const n = v[k], p = PARAMS[k];
      if (typeof n !== 'number' || !Number.isFinite(n)) return {error: p.label + ' must be a number. Nothing was changed.'};
      if (n < p.min || n > p.max) return {error: p.label + ' must be between ' + p.min.toFixed(2) + ' and ' + p.max.toFixed(2) + '. Nothing was changed.'};
      out[k] = round2(n);
    }
    return {values: out};
  }
  function checkPreset(o) {
    if (!o || typeof o !== 'object' || Array.isArray(o)) return {error: 'That is not a preset. Nothing was changed.'};
    for (const k of Object.keys(o)) if (!['schema', 'game', 'name', 'values'].includes(k)) return {error: 'The preset has an extra part it should not have. Nothing was changed.'};
    if (o.schema !== SCHEMA) return {error: 'This preset is from a different lab version. Nothing was changed.'};
    if (o.game !== GAME) return {error: 'This preset is for a different game. Nothing was changed.'};
    if (typeof o.name !== 'string') return {error: 'The preset has no name. Nothing was changed.'};
    const name = cleanName(o.name);
    if (!name || name.length > 40) return {error: 'The preset name must be 1 to 40 characters. Nothing was changed.'};
    const r = checkValues(o.values);
    return r.error ? r : {name, values: r.values};
  }
  function parsePreset(text) {
    if (typeof text !== 'string' || !text.trim()) return {error: 'The box is empty. Paste a preset first.'};
    if (text.length > 2000) return {error: 'That text is too long to be a preset. Nothing was changed.'};
    let o;
    try { o = JSON.parse(text); } catch (e) { return {error: 'That text is not a valid preset. Nothing was changed.'}; }
    return checkPreset(o);
  }
  const toPreset = (name, values) => ({schema: SCHEMA, game: GAME, name, values: Object.assign({}, values)});

  /* ----- lab state, saved under its own key. The game save is never written from here. ----- */
  const L = {name: BUILTIN[0].name, values: defaults(), presets: [], collapsed: false};
  let storageOK = true;
  function persist() {
    try { localStorage.setItem(LAB_KEY, JSON.stringify({v: SCHEMA, current: toPreset(L.name, L.values), presets: L.presets.map(p => toPreset(p.name, p.values)), collapsed: L.collapsed})); }
    catch (e) { storageOK = false; }
  }
  (function restore() {
    let d = null;
    try { d = JSON.parse(localStorage.getItem(LAB_KEY) || 'null'); } catch (e) { storageOK = false; }
    if (!d || typeof d !== 'object' || d.v !== SCHEMA) return;
    const cur = checkPreset(d.current);
    if (!cur.error) { L.name = cur.name; L.values = cur.values; }
    if (Array.isArray(d.presets)) for (const p of d.presets.slice(0, MAX_PRESETS)) { const r = checkPreset(p); if (!r.error) L.presets.push({name: r.name, values: r.values}); }
    L.collapsed = d.collapsed === true;
  })();

  /* ----- applying a setting: never in the middle of a smack, so a swing in progress keeps its outcome ----- */
  let waitTimer = 0;
  function applyNow() {
    if (tent.on) return false;
    let changed = false;
    for (const k of Object.keys(PARAMS)) if (CFG[k] !== L.values[k]) { CFG[k] = L.values[k]; changed = true; }
    if (changed) for (const k of Object.keys(PARAMS)) PARAMS[k].apply();
    return true;
  }
  function apply() {
    clearInterval(waitTimer);
    if (!applyNow()) waitTimer = setInterval(() => { if (applyNow()) clearInterval(waitTimer); }, 30);
  }
  function setCurrent(name, values) {
    L.values = Object.assign({}, values);
    const b = BUILTIN.find(p => same(p.values, L.values));
    L.name = b ? b.name : name;
    apply(); persist(); render();
  }
  function setValue(key, v) {
    const p = PARAMS[key];
    if (typeof v !== 'number' || !Number.isFinite(v) || v < p.min || v > p.max) return false;
    const values = Object.assign({}, L.values); values[key] = round2(v);
    const saved = L.presets.find(q => same(q.values, values));
    setCurrent(saved ? saved.name : 'Custom', values);
    return true;
  }

  /* ----- interface ----- */
  function el(tag, props, kids) {
    const n = document.createElement(tag);
    if (props) for (const k of Object.keys(props)) { if (k === 'text') n.textContent = props[k]; else n.setAttribute(k, props[k]); }
    if (kids) for (const c of kids) n.appendChild(c);
    return n;
  }
  const btn = (id, text, fn) => { const b = el('button', {type: 'button', id, text}); b.addEventListener('click', fn); return b; };
  const style = el('style'); style.textContent = LAB_CSS; document.head.appendChild(style);

  const A = BUILTIN[0], B = BUILTIN[1];
  const tagNow = el('b', {id: 'lab-now'});
  const tag = el('div', {id: 'lab-tag'}, [document.createTextNode('PRIVATE LAB BUILD · '), tagNow]);
  const bA = btn('lab-a', '', () => setCurrent(A.name, A.values));
  const bB = btn('lab-b', '', () => setCurrent(B.name, B.values));
  const bMore = btn('lab-more', 'Lab', openPanel);
  const bHide = btn('lab-hide', 'Hide', () => { L.collapsed = true; persist(); render(); bShow.focus(); });
  const row = el('div', {id: 'lab-row'}, [bA, bB, bMore, bHide]);
  const bShow = btn('lab-show', '', () => { L.collapsed = false; persist(); render(); bMore.focus(); });
  const bar = el('div', {id: 'lab-bar', role: 'region', 'aria-label': 'Kraken Lab. Private development build.'}, [tag, row, bShow]);
  bHide.setAttribute('aria-label', 'Hide lab controls');
  bMore.setAttribute('aria-label', 'Open the lab');

  const P = PARAMS.hitZone;
  const h2 = el('h2', {id: 'lab-h', tabindex: '-1', text: 'Kraken Lab'});
  const warn = el('p', {id: 'lab-warn', text: 'Private development build. None of this is in the public game. Lab progress is saved separately from the real game.'});
  const cur = el('p', {id: 'lab-cur'});
  const range = el('input', {type: 'range', id: 'lab-range', min: String(P.min), max: String(P.max), step: String(P.step), 'aria-label': P.label + ', from ' + P.min.toFixed(2) + ' to ' + P.max.toFixed(2)});
  range.addEventListener('input', () => setValue('hitZone', Number(range.value)));
  const bMinus = btn('lab-minus', '−', () => setValue('hitZone', Math.max(P.min, round2(L.values.hitZone - P.step))));
  const bPlus = btn('lab-plus', '+', () => setValue('hitZone', Math.min(P.max, round2(L.values.hitZone + P.step))));
  bMinus.setAttribute('aria-label', 'Less forgiving'); bPlus.setAttribute('aria-label', 'More forgiving');
  const val = el('output', {id: 'lab-val', for: 'lab-range', 'aria-live': 'polite'});
  const qA = btn('lab-qa', '', () => setCurrent(A.name, A.values));
  const qB = btn('lab-qb', '', () => setCurrent(B.name, B.values));
  const help = el('details', {id: 'lab-help'}, [el('summary', {text: 'What does this setting do?'})].concat(P.help.map(t => el('p', {text: t}))));
  const bReset = btn('lab-reset', 'Reset to the original baseline', () => { setCurrent(A.name, defaults()); say('Back to the original. ' + fmt(1) + '.'); });
  const nameIn = el('input', {type: 'text', id: 'lab-name', maxlength: '40', autocomplete: 'off', placeholder: 'For example: Feels fair'});
  const bSave = btn('lab-save', 'Save current setting as a preset', savePreset);
  const list = el('div', {id: 'lab-list'});
  const bCopy = btn('lab-copy', 'Copy current preset', copyPreset);
  const json = el('textarea', {id: 'lab-json', rows: '4', spellcheck: 'false', autocomplete: 'off'});
  const bImport = btn('lab-import', 'Import the preset in the box', importPreset);
  const msg = el('p', {id: 'lab-msg', 'aria-live': 'polite'});
  const bFresh = btn('lab-fresh', 'Restart the lab game from level 1', freshStart);
  const bClose = btn('lab-close', 'Close and keep smacking', closePanel);
  const panel = el('div', {id: 'lab-panel', role: 'dialog', 'aria-modal': 'true', 'aria-labelledby': 'lab-h', hidden: ''}, [el('div', {class: 'card'}, [
    h2, warn, cur,
    el('h3', {text: P.label}), el('div', {id: 'lab-ctl'}, [bMinus, range, bPlus]), val,
    el('div', {id: 'lab-quick'}, [qA, qB]), help, bReset,
    el('h3', {text: 'Presets'}), el('label', {for: 'lab-name', text: 'Name for this setting'}), nameIn, bSave, list,
    el('h3', {text: 'Share a preset'}), bCopy, el('label', {for: 'lab-json', text: 'Preset text. Paste one here to import it.'}), json, bImport, msg,
    el('h3', {text: 'Fair test'}), el('p', {text: 'For a fair A and B comparison, start both sessions from level 1. This only clears the lab game, never the real one.'}), bFresh,
    bClose
  ])]);
  document.body.appendChild(bar);
  document.body.appendChild(panel);

  function say(t) { msg.textContent = t; }
  function render() {
    const v = L.values.hitZone, pct = Math.round((v - 1) * 100);
    tagNow.textContent = L.name + ' · ' + fmt(v);
    bA.textContent = 'A · ' + fmt(A.values.hitZone); bB.textContent = 'B · ' + fmt(B.values.hitZone);
    bA.setAttribute('aria-label', 'Switch to A, ' + A.name + ', ' + fmt(A.values.hitZone));
    bB.setAttribute('aria-label', 'Switch to B, ' + B.name + ', ' + fmt(B.values.hitZone));
    qA.textContent = 'A: ' + A.name + ' ' + fmt(A.values.hitZone); qB.textContent = 'B: ' + B.name + ' ' + fmt(B.values.hitZone);
    for (const [b, p] of [[bA, A], [qA, A], [bB, B], [qB, B]]) b.setAttribute('aria-pressed', String(same(p.values, L.values)));
    tag.hidden = row.hidden = L.collapsed; bShow.hidden = !L.collapsed;
    bShow.textContent = 'PRIVATE LAB BUILD · ' + fmt(v) + ' · Show controls';
    cur.textContent = 'Current preset: ' + L.name + (storageOK ? '' : ' (this viewer cannot remember settings after a reload)');
    range.value = String(v);
    range.setAttribute('aria-valuetext', fmt(v));
    val.textContent = fmt(v) + (pct ? ' · rings ' + pct + '% wider than the original' : ' · the original ring size');
    bMinus.disabled = v <= P.min; bPlus.disabled = v >= P.max;
    list.textContent = '';
    L.presets.forEach((p, i) => {
      const load = btn('lab-load-' + i, p.name + ' · ' + fmt(p.values.hitZone), () => { setCurrent(p.name, p.values); say('Loaded "' + p.name + '".'); });
      load.setAttribute('aria-pressed', String(same(p.values, L.values) && p.name === L.name));
      const del = btn('lab-del-' + i, 'Delete', () => { L.presets.splice(i, 1); persist(); render(); say('Deleted "' + p.name + '".'); bSave.focus(); });
      del.setAttribute('aria-label', 'Delete preset ' + p.name);
      list.appendChild(el('div', {class: 'lab-item'}, [load, del]));
    });
    syncHeight();
  }
  function savePreset() {
    const name = cleanName(nameIn.value);
    if (!name) { say('Type a name first.'); nameIn.focus(); return; }
    if (BUILTIN.some(b => b.name === name)) { say('That name belongs to a built-in preset. Pick another.'); nameIn.focus(); return; }
    const i = L.presets.findIndex(p => p.name === name);
    if (i < 0 && L.presets.length >= MAX_PRESETS) { say('The lab holds ' + MAX_PRESETS + ' presets. Delete one first.'); return; }
    const p = {name, values: Object.assign({}, L.values)};
    if (i < 0) L.presets.push(p); else L.presets[i] = p;
    if (!BUILTIN.some(b => same(b.values, L.values))) L.name = name;
    nameIn.value = ''; persist(); render(); say('Saved "' + name + '" at ' + fmt(p.values.hitZone) + '.');
  }
  function copyPreset() {
    const text = JSON.stringify(toPreset(L.name, L.values));
    json.value = text;
    const fallback = () => { json.focus(); json.select(); say('The preset is in the box below. Press and hold it to copy.'); };
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(() => say('Copied. It is also in the box below.'), fallback);
      else fallback();
    } catch (e) { fallback(); }
  }
  function importPreset() {
    const r = parsePreset(json.value);
    if (r.error) { say(r.error); return; }
    setCurrent(r.name, r.values);
    say('Imported "' + r.name + '" at ' + fmt(r.values.hitZone) + '.');
  }
  const FRESH = JSON.stringify(S);   /* the game's starting state, captured before any save is loaded */
  let freshArmed = 0;
  function freshStart() {
    if (!freshArmed) {
      bFresh.textContent = 'Tap again to restart the lab game from level 1';
      freshArmed = setTimeout(() => { freshArmed = 0; bFresh.textContent = 'Restart the lab game from level 1'; }, 4000);
      return;
    }
    clearTimeout(freshArmed); freshArmed = 0; bFresh.textContent = 'Restart the lab game from level 1';
    try { localStorage.removeItem(KEY); } catch (e) {}
    /* reset in place (no page reload, which some private viewers block). Slow and Sound choices are kept. */
    const f = JSON.parse(FRESH), keep = {slow: S.slow, sound: S.sound};
    for (const k of Object.keys(f)) S[k] = f[k];
    S.slow = keep.slow; S.sound = keep.sound;
    targets = []; drops = []; pops = []; power = null; boss = null; mate = null; bubble = null; banner = null;
    streak = 0; inkT = 0; inkBurst = 0; hits = 0; misses = 0; rocket = 0; spawnT = 0.6; heroT = 12; tent.on = false;
    kx = cx; kvx = 0; scale = targetScale();
    apply(); setZone(); setupLock(); hud();
    closePanel();
  }

  /* ----- opening and closing. The game pauses while the lab is open, and lab keys never reach the game. ----- */
  let open = false, wasPaused = false;
  function openPanel() { if (open) return; open = true; wasPaused = paused; paused = true; say(''); render(); panel.hidden = false; panel.firstChild.scrollTop = 0; h2.focus(); }
  function closePanel() { if (!open) return; open = false; panel.hidden = true; paused = wasPaused; (L.collapsed ? bShow : bMore).focus(); }
  window.addEventListener('keydown', e => {
    if (open) {
      if (e.code === 'Escape') { e.preventDefault(); closePanel(); }
      else if (e.code === 'Tab') {
        const f = Array.from(panel.querySelectorAll('button:not([disabled]),input,textarea,summary')).filter(n => n.offsetParent !== null);
        const first = f[0], last = f[f.length - 1], at = document.activeElement;
        if (e.shiftKey && (at === first || at === h2 || !panel.contains(at))) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && (at === last || !panel.contains(at))) { e.preventDefault(); first.focus(); }
      }
      e.stopPropagation();
    } else if (bar.contains(e.target)) e.stopPropagation();
  }, true);
  document.addEventListener('focusin', e => { if (open && !panel.contains(e.target)) h2.focus(); });

  /* ----- the lab bar sits under the game, so it never covers the sea ----- */
  let barH = -1, booted = false;
  function syncHeight() {
    const h = bar.offsetHeight;
    if (h === barH) return;
    barH = h;
    document.documentElement.style.setProperty('--labh', h + 'px');
    if (booted) layout();
  }
  if (window.ResizeObserver) new ResizeObserver(syncHeight).observe(bar);
  window.addEventListener('resize', syncHeight);

  document.title = 'Smacking Kraken (PRIVATE LAB BUILD)';
  render();
  apply();
  setTimeout(() => { booted = true; }, 0);

  /* ----- handle for automated tests. Exists only in this private build. ----- */
  window.__skLab = {
    schema: SCHEMA,
    applied: () => CFG.hitZone,
    wanted: () => L.values.hitZone,
    name: () => L.name,
    set: v => setValue('hitZone', v),
    parse: text => parsePreset(text),
    exportText: () => JSON.stringify(toPreset(L.name, L.values)),
    probe: () => ({zone, u, kx, off: off(), W, H, dpr, tentOn: tent.on, paused, phase, released, score: S.score, level: S.level, gear: S.gear, saveKey: KEY, labKey: LAB_KEY,
      ringY: [wave(kx - off()), wave(kx + off())],
      targets: targets.map(t => ({type: t.type, x: t.x, w: t.w, fly: t.fly, hero: t.hero, waved: !!t.waved, inZone: inZone(t)}))}),
    test: {
      spawnAt(type, x) { const t = spawn(type); t.x = x; t.speed = 0; return t; },
      clear() { targets = []; },
      eligible(type, gap, side) { const t = {fly: false, w: TYPES[type].w, x: kx + side * (off() + gap)}; return inZone(t); },
      calm() { streak = 0; inkT = 0; for (const t of targets) t.inked = false; },
      setGear(g) { S.gear = g; setZone(); },
      tap
    }
  };
})();
