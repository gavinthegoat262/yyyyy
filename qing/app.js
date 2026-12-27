"use strict";
const HOURS = [3, 8, 13, 18, 23], LEN = 75 * 60e3, DAY = 864e5;
const $ = id => document.getElementById(id);
let data, priv = null, me = load("qing") || {}, tick = null, shownWeek = null, busy = false, message = "";

function load(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }
function save(k, v) { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch {} }

// h("p.cls", {attrs}, ...children) builds an element. Text is never parsed as HTML.
function h(tag, attrs, ...kids) {
  const [name, ...cls] = tag.split("."), el = document.createElement(name);
  if (cls.length) el.className = cls.join(" ");
  if (attrs && (attrs.nodeType || typeof attrs !== "object" || Array.isArray(attrs))) { kids.unshift(attrs); attrs = null; }
  for (const k in attrs || {}) {
    if (k.startsWith("on")) el.addEventListener(k.slice(2), attrs[k]);
    else if (attrs[k] !== false && attrs[k] != null) el.setAttribute(k, attrs[k]);
  }
  el.append(...kids.flat().filter(k => k != null && k !== false && k !== ""));
  return el;
}

// ---------- time. Everything is kept in UTC and shown in the viewer's zone.
const fmt = o => { const f = new Intl.DateTimeFormat("en-US", o); return t => f.format(t); };
const clock = fmt({ hour: "numeric", minute: "2-digit" });
const day = fmt({ weekday: "short", month: "short", day: "numeric" });
const wday = fmt({ weekday: "short" });
const zone = () => new Intl.DateTimeFormat("en-US", { timeZoneName: "short" }).formatToParts(new Date()).find(p => p.type === "timeZoneName").value;
const utcDay = fmt({ weekday: "short", month: "short", day: "numeric", timeZone: "UTC" });
const iso = t => new Date(t).toISOString().slice(0, 10);

function friday(t) { // midnight UTC on the Friday of the weekend that is on now or comes next
  const d = Math.floor(t / DAY) * DAY, f = d - ((new Date(d).getUTCDay() + 2) % 7) * DAY;
  return t < f + 2 * DAY + 23 * 36e5 + LEN ? f : f + 7 * DAY;
}
function weekend(f) {
  return [0, 1, 2].flatMap(d => HOURS.map(hr => {
    const start = f + d * DAY + hr * 36e5, date = iso(start);
    const off = data.sessions.find(c => c.from && date >= c.from && date <= (c.to || c.from));
    return { id: `S${date}-${String(hr).padStart(2, "0")}`, start, end: start + LEN, off };
  }));
}
function nextSession() {
  const now = Date.now();
  for (let f = friday(now), i = 0; i < 12; i++, f += 7 * DAY) {
    const s = weekend(f).find(s => s.end > now && !s.off);
    if (s) return s;
  }
}
function left(ms) {
  const s = Math.max(0, Math.floor(ms / 1000)), p = n => String(n).padStart(2, "0");
  const d = Math.floor(s / 86400);
  return `${d ? d + "d " : ""}${p(Math.floor(s / 3600) % 24)}h ${p(Math.floor(s / 60) % 60)}m${d ? "" : ` ${p(s % 60)}s`}`;
}

// ---------- sheet
async function api(body) {
  const r = await fetch(API_URL, { method: "POST", body: JSON.stringify({ ...body, passcode: me.code, username: me.name }) });
  const j = await r.json();
  if (!j.ok) throw Object.assign(new Error(j.error || "The sheet did not answer."), { fromSheet: true, badcode: j.badcode });
  return j;
}
const minFighters = () => Number(data.nation.min_fighters) || 2;
const signed = s => priv.signups.filter(x => x.session === s.id).map(x => x.username);
const mine = s => priv && signed(s).some(n => n.toLowerCase() === me.name.toLowerCase());
function askLogin() {
  $("lerr").textContent = ""; $("lname").value = me.name || ""; $("login").showModal();
}
async function toggle(s) {
  if (busy) return;
  if (!priv) return askLogin();
  busy = true; message = ""; draw();
  try { priv = await api({ action: mine(s) ? "leave" : "join", session: s.id }); }
  catch (e) { message = e.fromSheet ? e.message : "That didn't save. Check your connection and try again."; }
  busy = false; draw();
}
function joinBtn(s) {
  if (!API_URL || s.off || s.end < Date.now()) return null;
  return h("button", { type: "button", class: mine(s) ? "plain" : null, disabled: busy ? "" : null, onclick: () => toggle(s) }, mine(s) ? "Leave" : "Join");
}
function whoText(s) {
  if (!API_URL) return h("p", "Sign-ups aren't open here yet. Say in Discord if you're coming.");
  if (!priv) return h("p", "Sign in to see who's going.");
  const n = signed(s), short = minFighters() - n.length;
  if (!n.length) return h("p.need", "Nobody yet");
  return h("p.names", n.join(", "), short > 0 ? h("span.need", ` · needs ${short} more`) : "");
}
const row = (cls, side, ...body) => h("div.row" + cls, h("div", side), h("div", body));
const active = s => /^active$/i.test(s.result);

// ---------- pages
const pages = {
  home() {
    const s = nextSession(), live = s && s.start <= Date.now();
    const cd = h("div.count", { role: "timer" });
    if (s) {
      const set = () => { if (Date.now() >= (live ? s.end : s.start)) return draw(); cd.textContent = left((live ? s.end : s.start) - Date.now()); };
      set(); tick = setInterval(set, 1000);
    }
    const now = data.sieges.filter(active), cur = weekend(friday(Date.now())).find(x => x.off && x.end > Date.now());
    return [
      cur && h("p.notice", h("b", "No battles this weekend. "), `Called off: ${cur.off.note || "no reason given"}.${now.length ? " Open sieges are on hold." : ""}`),
      h("div.split",
        h("section", h("h2", live ? "Battle on now" : "Next battle"),
          s ? h("div.ledger",
            row("", h("time", wday(s.start), h("br"), clock(s.start)), cd, h("p", live ? "until it ends. " : "", `${day(s.start)}, ${clock(s.start)} to ${clock(s.end)} your time (${zone()}).`)),
            row("", "Going", whoText(s), joinBtn(s)),
            row("", "Sieges", now.length ? h("p", `${now.length} still open: ${now.map(x => x.town).join(", ")}.`) : h("p", "None on right now. New ones start on a Friday or Saturday, so check back."))) : h("p", "No sessions set."),
          h("p", h("a", { href: "#war" }, "See all 15 sessions"))),
        h("section", h("h2", "Active sieges"),
          now.length ? siegeTable(now) : h("p", "None."),
          priv && priv.posts.length ? [h("h2", "Announcements"), h("div.ledger", priv.posts.slice(0, 5).map(p => row("", p.date, h("p", p.text))))] : null,
          (data.screenshots || []).length
            ? data.screenshots.slice(0, 4).map(x => h("figure.shot", h("img", { src: x.src, alt: x.caption || "In-game screenshot", loading: "lazy" }), h("figcaption", x.caption || "")))
            : h("div.shot", "In-game screenshot goes here")))
    ];
  },
  war() {
    const base = friday(Date.now()), s = nextSession(), now = Date.now();
    if (shownWeek == null || shownWeek < base) shownWeek = s ? friday(s.start) : base;
    const list = weekend(shownWeek), off = list.find(x => x.off);
    const wk = [base, base + 7 * DAY].map(f => h("button.plain", { type: "button", "aria-pressed": String(f === shownWeek), onclick: () => { shownWeek = f; draw(); } }, `${utcDay(f).slice(5)} to ${utcDay(f + 2 * DAY).slice(5)}`));
    const dayBox = i => h("section", h("h3", ["Friday", "Saturday", "Sunday"][i], " sessions"),
      h("div.ledger", list.slice(i * 5, i * 5 + 5).map(x => {
        const cls = x.off ? ".off.done" : x.end < now ? ".done" : s && x.id === s.id ? ".next" : "";
        return row(".slot" + cls, h("time", { datetime: new Date(x.start).toISOString() }, wday(x.start), h("br"), clock(x.start)),
          h("div", x.off ? h("p", `Called off: ${x.off.note || ""}`) : x.end < now ? h("p", priv && signed(x).length ? signed(x).join(", ") : "Over")
            : !API_URL ? h("p", x.start <= now ? "On now" : s && x.id === s.id ? "Next up" : "Open") : whoText(x)), joinBtn(x) || "");
      })));
    return [h("h2", "War schedule"),
      h("p", `Times are yours (${zone()}). Each session runs 75 minutes. Days are server days, so the first session can land the evening before.`),
      h("div.bar", wk),
      off && h("p.notice", `Some or all of these are called off: ${off.off.note}.`),
      !API_URL && h("p.notice", "Sign-ups aren't open here yet. Say in Discord which sessions you can make."),
      h("div.days", [0, 1, 2].map(dayBox))];
  },
  roster() {
    const info = {}; if (priv) priv.members.forEach(m => info[m.username.toLowerCase()] = m);
    const all = data.members.map(m => ({ rank: "", times: "", ...m, ...info[m.username.toLowerCase()] })).sort((a, b) => a.username.localeCompare(b.username, "en", { sensitivity: "base" }));
    const opts = k => [...new Set(all.map(m => m[k]).filter(Boolean))].sort().map(v => h("option", { value: v }, v));
    const q = h("input", { type: "search", autocapitalize: "off", spellcheck: "false" }), town = h("select", h("option", { value: "" }, "All"), opts("town")), rank = h("select", h("option", { value: "" }, "All"), opts("rank"));
    const body = h("tbody"), n = h("p"), total = Number(data.nation.residents) || 0;
    const run = () => {
      const f = all.filter(m => m.username.toLowerCase().includes(q.value.trim().toLowerCase()) && (!town.value || m.town === town.value) && (!rank.value || m.rank === rank.value));
      n.textContent = f.length === all.length ? `${all.length} names listed.` + (total > all.length ? ` The wiki counts ${total}, so some are missing.` : "") : f.length ? `${f.length} of ${all.length}.` : "Nobody matches that.";
      body.replaceChildren(...f.map(m => h("tr", h("td", { style: "overflow-wrap:break-word" }, m.username), h("td", m.town), priv && h("td", m.rank || "not set"), priv && h("td", m.times || "not set"))));
    };
    [q, town, rank].forEach(e => e.addEventListener("input", run)); run();
    return [h("h2", "Roster"), h("div.bar", h("label", "Name", q), h("label", "Town", town), priv && h("label", "Rank", rank)), n,
      !priv && API_URL ? h("p", "Sign in to see ranks and usual times.") : "",
      h("div.scroll", h("table", h("thead", h("tr", h("th", "Name"), h("th", "Town"), priv && h("th", "Rank"), priv && h("th", "Usual times"))), body))];
  },
  sieges() {
    const a = data.sieges.filter(active), b = data.sieges.filter(s => !active(s)).sort((x, y) => y.date.localeCompare(x.date));
    const c = r => b.filter(s => s.result.toLowerCase() === r).length;
    return [h("h2", "Active sieges"), a.length ? siegeTable(a) : h("p", "None right now."),
      h("h2", { style: "margin-top:1.6rem" }, "Past sieges"), h("p", `${c("won")} won, ${c("lost")} lost.`), siegeTable(b)];
  },
  towns() {
    return [h("h2", "Towns"), h("p", `${data.towns.length} towns. Capital: ${data.nation.capital}.`),
      h("div.scroll", h("table", h("thead", h("tr", h("th", "Town"), h("th", "Mayor"), h("th", "Occupied"))),
        h("tbody", data.towns.map(t => h("tr", h("td", t.name, t.name === data.nation.capital ? " (capital)" : ""), h("td", { style: "overflow-wrap:break-word" }, t.mayor), h("td", /^(yes|true)$/i.test(t.occupied) ? h("span.need", "Yes") : "No"))))))];
  },
  tools() {
    const end = h("input", { type: "date" }), ro = h("output"), ch = h("input", { type: "number", min: "0", step: "1", inputmode: "numeric", placeholder: "42" }), co = h("output");
    const rev = () => {
      const t = Date.parse(end.value + "T00:00:00Z");
      if (isNaN(t)) return ro.replaceChildren("Pick the day the siege ended, usually a Sunday.");
      const r = t + 10 * DAY, wk = r + ((12 - new Date(r).getUTCDay()) % 7) * DAY, d = Math.ceil((r - Date.now()) / DAY);
      const dow = new Date(r).getUTCDay(), first = dow === 6 || dow === 5 ? r : wk;
      ro.replaceChildren(h("b", utcDay(r)), h("p", d > 0 ? `${d} ${d === 1 ? "day" : "days"} from now.` : "A revolt can start now."), h("p", `First day a siege can start after that: ${utcDay(first)}.`));
    };
    const chest = () => {
      const n = Math.floor(Number(ch.value));
      ch.value && n >= 0 ? co.replaceChildren(h("b", `${(n * 5).toLocaleString("en-US")} gold`), h("p", `${n.toLocaleString("en-US")} chunks x 5.`)) : co.replaceChildren("Type how many chunks the town has.");
    };
    end.addEventListener("input", rev); ch.addEventListener("input", chest); rev(); chest();
    return [h("h2", "War tools"), h("div.split", { style: "margin-top:1rem" },
      h("section", h("h3", "When can a town revolt?"), h("p", "10 days after the siege ends. The town bank must hold 5 gold per chunk. It isn't taken."), h("label", "Siege ended", end), ro),
      h("section", h("h3", "War chest"), h("p", "Starting a siege costs 5 gold per chunk from the nation bank. Whoever wins the siege gets it."), h("label", "Chunks in the town", ch), co))];
  },
  new() {
    return [h("h2", "New members"), h("h3", { style: "margin-top:1rem" }, "Your first battle"), h("div.ledger",
      row("", "Rank", h("p", `Ask ${data.nation.leader} or your mayor for a military rank. No rank, no points.`)),
      row("", "Pick", h("p", "Open the ", h("a", { href: "#war" }, "schedule"), ". Times are already in your time zone."), h("p", API_URL ? "Tap Join on the ones you can make. Can't come after all? Tap Leave so someone can cover." : "Say in Discord which ones you can make.")),
      row("", "Show up", h("p", "Once a session starts, type ", h("span.mono", "/sw spawn <town>"), " to get to our commander. If that fails, spawn at the nearest town and walk."), h("p", "Sessions are 75 minutes. ", h("span.mono", "/sw nextsession"), " tells you when the next one is.")),
      row("", "Score", h("p", "Stand within 16 blocks of the siege banner for 7 minutes without dying. Then you earn points every 20 seconds: 5 if we're attacking, 3 if we're defending."), h("p", "Kills count too: 120 points for killing a defender, 100 for killing an attacker.")),
      row("", "Dying", h("p", "You keep your items within 250 blocks of the banner. Gear still takes damage, but it won't break.")),
      row("", "After", h("p", "Points count at the end of Sunday, server time."))),
      h("h3", "What ranks do"), h("p", "Don't walk into a siege without a rank. After a 15 second warning you get war sickness: poison, weakness, blindness and slowness."),
      h("div.ledger",
        row("", "Guard", h("p", "Fights in sieges by or against their own town. Your mayor gives this one.")),
        row("", "Private to Colonel", h("p", "Fights in any siege by or against the nation or its alliance. The leader or a general gives these.")),
        row("", "General", h("p", "Same, and can give nation ranks, start or abandon sieges, and capture towns.")),
        row("", "Mayor", h("p", "Already ranked for sieges on their own town."))),
      h("h3", { style: "margin-top:1.4rem" }, "Good to know"), h("div.ledger",
        row("", "Start", h("p", "Sieges start on a Friday or Saturday.")),
        row("", "Besieged", h("p", "A town under siege can't leave or join a nation, take new residents or claim land.")),
        row("", "Immunity", h("p", "After a siege, the town can't be sieged again for 14 days.")),
        row("", "Revolt", h("p", "A captured town can revolt 10 days after the siege ends."))),
      h("p", "Full rules: ", h("a", { href: "https://diplomaticamc.com/docs/siegewar/" }, "DiplomaticaMC siege guide"))];
  }
};
function siegeTable(list) {
  const tone = s => /lost/i.test(s.result) ? "need" : "";
  return h("div.scroll", h("table", h("thead", h("tr", h("th", "Date"), h("th", "Town"), h("th", "Result"), h("th.wide", "War chest"))),
    h("tbody", list.map(s => h("tr", h("td.mono.nw", fmt({ month: "short", day: "numeric", timeZone: "UTC" })(Date.parse(s.date) || 0)),
      h("td", h("b", s.town), s.against ? h("div", `vs ${s.against}`) : "", s.note ? h("div", s.note) : ""),
      h("td", h("span", { class: tone(s) }, s.result[0].toUpperCase() + s.result.slice(1)), s.balance ? h("div.mono", { style: "font-size:.85rem" }, s.balance) : ""),
      h("td.mono.wide", s.chest ? Number(String(s.chest).replace(/,/g, "")).toLocaleString("en-US") + " gold" : ""))))));
}

function draw() {
  clearInterval(tick);
  const key = pages[location.hash.slice(1)] ? location.hash.slice(1) : "home", n = data.nation;
  document.title = `${n.name}: ${document.querySelector(`nav a[href="#${key}"]`).textContent}`;
  document.querySelectorAll("nav a").forEach(a => a.getAttribute("href") === "#" + key ? a.setAttribute("aria-current", "page") : a.removeAttribute("aria-current"));
  $("nation").textContent = n.name; $("sub").textContent = `Led by ${n.leader}`;
  $("flag").replaceChildren(n.flag ? h("img", { src: n.flag, alt: `${n.name} flag` }) : "Flag");
  $("who").hidden = !API_URL; $("who").textContent = priv ? "Sign out" : "Sign in";
  $("names").replaceChildren(...data.members.map(m => h("option", { value: m.username })));
  $("page").replaceChildren(...[message && h("p.notice", { role: "alert" }, message), ...pages[key]()].filter(Boolean));
  const u = Date.parse(data.updated);
  $("foot").textContent = (u ? `Town and siege info from ${day(u)}, ${clock(u)}. ` : "") + "Run by players, not by DiplomaticaMC.";
}

$("who").onclick = () => { if (priv) { priv = null; me = { name: me.name }; save("qing", me); draw(); } else askLogin(); };
$("lcancel").onclick = () => $("login").close();
$("loginform").onsubmit = async e => {
  e.preventDefault();
  const btn = e.submitter || e.target.querySelector("button"); btn.disabled = true; $("lerr").textContent = "Checking…";
  me = { name: $("lname").value.trim(), code: $("lcode").value };
  try { priv = await api({ action: "read" }); save("qing", me); $("lcode").value = ""; $("login").close(); draw(); }
  catch (err) { me = { name: me.name }; $("lerr").textContent = err.fromSheet ? err.message : "Couldn't reach the sheet. Try again."; }
  btn.disabled = false;
};
addEventListener("hashchange", () => { message = ""; draw(); scrollTo(0, 0); });

(async () => {
  const get = async u => { const r = await fetch(u, { cache: "no-cache" }); if (!r.ok) throw new Error(r.status); return r.json(); };
  try { data = await get("data.json"); } catch { $("page").textContent = "Couldn't load. Check your connection and reload."; return; }
  draw();
  if (!API_URL) return;
  const pub = get(API_URL).then(s => {
    // data.json comes from the wiki. Anything filled in on the Sheet wins; blank cells don't.
    const merge = (k, key, need) => {
      const m = new Map(data[k].map(x => [key(x), x]));
      for (const x of s[k] || []) {
        const filled = Object.fromEntries(Object.entries(x).filter(([, v]) => v !== "")), id = key(x);
        if (m.has(id) || filled[need]) m.set(id, { ...m.get(id), ...filled });
        if (/^hide$/i.test(x[need])) m.delete(id);
      }
      data[k] = [...m.values()];
    };
    merge("members", x => x.username.toLowerCase(), "town");
    merge("towns", x => x.name.toLowerCase(), "mayor");
    merge("sieges", x => x.date + x.town.toLowerCase(), "result");
    data.sessions = s.sessions;
    for (const k in s.nation) if (s.nation[k]) data.nation[k] = s.nation[k];
  }).catch(() => { message = "Couldn't reach the sheet, so this may be out of date."; });
  const pr = me.code ? api({ action: "read" }).then(p => priv = p).catch(e => { if (e.badcode) { me = { name: me.name }; save("qing", me); } }) : null;
  await Promise.all([pub, pr]); draw();
})();
