// Backend for the nation site. Lives in the Google Sheet: Extensions > Apps Script.
// The passcode is a Script Property called PASSCODE. Never type it in this file.
const SITE = 'https://gavinthegoat262.github.io/qing/';
const TABS = {
  nation: ['key', 'value'],
  members: ['username', 'town', 'rank', 'times'],
  towns: ['name', 'mayor', 'occupied'],
  sessions: ['from', 'to', 'note'],              // days that are called off
  signups: ['session', 'username', 'added'],
  sieges: ['date', 'town', 'against', 'result', 'balance', 'chest', 'note'],
  posts: ['date', 'text'],
  log: ['when', 'action', 'username', 'session']
};

// Run once by hand. Makes the tabs and fills empty ones from the site's data.json.
function setup() {
  const ss = SpreadsheetApp.getActive();
  const d = JSON.parse(UrlFetchApp.fetch(SITE + 'data.json').getContentText());
  // Only names go in. Blank cells mean "use what the wiki says", so the site keeps up by itself.
  d.nation = Object.keys(d.nation).map(k => ({ key: k, value: k === 'min_fighters' ? d.nation[k] : '' }));
  d.members = d.members.map(m => ({ username: m.username }));
  d.towns = d.towns.map(t => ({ name: t.name }));
  d.sieges = [];
  Object.keys(TABS).forEach(name => {
    const cols = TABS[name], sh = ss.getSheetByName(name) || ss.insertSheet(name);
    if (sh.getLastRow() > 1) return; // never overwrite someone's edits
    sh.getRange(1, 1, sh.getMaxRows(), cols.length).setNumberFormat('@');
    const rows = [cols].concat((d[name] || []).map(r => cols.map(c => String(r[c] == null ? '' : r[c]))));
    sh.getRange(1, 1, rows.length, cols.length).setValues(rows);
    sh.setFrozenRows(1);
  });
}

function rows(name) {
  const v = SpreadsheetApp.getActive().getSheetByName(name).getDataRange().getDisplayValues();
  const head = v.shift();
  return v.filter(r => r[0] !== '').map(r => Object.fromEntries(head.map((k, i) => [k, r[i].trim()])));
}
function out(o) { return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON); }

// Public: nothing here says who is online when, or who holds a rank.
function doGet() {
  return out({
    nation: Object.fromEntries(rows('nation').map(r => [r.key, r.value])),
    towns: rows('towns'), sieges: rows('sieges'), sessions: rows('sessions'),
    members: rows('members').map(m => ({ username: m.username, town: m.town }))
  });
}

function doPost(e) {
  let q;
  try { q = JSON.parse(e.postData.contents); } catch (x) { return out({ ok: false, error: 'Bad request.' }); }
  const code = PropertiesService.getScriptProperties().getProperty('PASSCODE');
  if (!code || !q || typeof q.passcode !== 'string' || q.passcode !== code) {
    Utilities.sleep(1500); // slows down guessing
    return out({ ok: false, badcode: true, error: 'Wrong passcode.' });
  }
  const user = String(q.username || '');
  if (!/^[A-Za-z0-9_]{2,16}$/.test(user)) return out({ ok: false, error: "That isn't a Minecraft name." });
  if (q.action === 'join' || q.action === 'leave') {
    const bad = change(q.action, user, String(q.session || ''));
    if (bad) return out({ ok: false, error: bad });
  } else if (q.action !== 'read') return out({ ok: false, error: 'Bad request.' });
  return out({ ok: true, members: rows('members'), signups: rows('signups'), posts: rows('posts') });
}

function change(action, user, session) {
  const m = /^S(\d{4}-\d\d-\d\d)-(03|08|13|18|23)$/.exec(session);
  const start = m ? Date.parse(m[1] + 'T' + m[2] + ':00:00Z') : NaN;
  if (isNaN(start) || [0, 5, 6].indexOf(new Date(start).getUTCDay()) < 0) return 'No such session.';
  if (start + 75 * 60000 < Date.now()) return 'That session is over.';
  if (start > Date.now() + 15 * 864e5) return 'That session is too far ahead.';
  if (action === 'join' && rows('sessions').some(c => m[1] >= c.from && m[1] <= (c.to || c.from))) return 'That session is called off.';
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(10000)) return 'The sheet is busy. Try again.';
  try {
    const ss = SpreadsheetApp.getActive(), sh = ss.getSheetByName('signups'), v = sh.getDataRange().getDisplayValues();
    const at = v.findIndex(r => r[0] === session && r[1].toLowerCase() === user.toLowerCase());
    if ((action === 'join') === (at >= 0)) return ''; // already done
    const now = new Date().toISOString();
    if (action === 'join') sh.appendRow([session, user, now]); else sh.deleteRow(at + 1);
    ss.getSheetByName('log').appendRow([now, action, user, session]);
    SpreadsheetApp.flush();
    return '';
  } finally { lock.releaseLock(); }
}
