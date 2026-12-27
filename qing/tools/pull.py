"""Reads the nation's public wiki pages and updates data.json.
If anything looks wrong it stops without writing, so the last good data stays up."""
import html, json, re, sys, time, urllib.request
from datetime import datetime, timezone

WIKI, NATION = "https://wiki.diplomaticamc.com", "Qing_Dynasty"

def get(path):
    time.sleep(1)  # go easy on the wiki
    req = urllib.request.Request(WIKI + path, headers={"User-Agent": "nation-site-updater/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")

def text(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()
def cells(tr): return re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)
def after(lines, label): return lines[lines.index(label) + 1] if label in lines else ""

page = get("/nation/" + NATION)
name = text(re.search(r"<h1[^>]*>(.*?)</h1>", page, re.S)[1])
lines = [l for l in (text(x) for x in re.split(r"<[^>]+>", page)) if l]
towns, members, sieges = [], [], []

for tr in re.findall(r"<tr[^>]*>.*?</tr>", page, re.S):
    c = cells(tr)
    if len(c) >= 7 and "/siege/" in c[0]:
        path, day = re.search(r'href="(/siege/\d+)">([^<]+)', c[0]).groups()
        att, res, tag = text(c[3]), text(c[5]), text(c[6]).lower()
        ours = att == name
        s = {"date": datetime.strptime(day, "%d %b %Y").strftime("%Y-%m-%d"), "town": text(c[1]),
             "against": "" if ours else att, "result": "active" if res == "In progress" else tag or res,
             "balance": "", "chest": "", "note": f"{name} attacking" if ours else ""}
        if s["result"] == "active":
            p = [l for l in (text(x) for x in re.split(r"<[^>]+>", get(path))) if l]
            bal = after(p, "Final balance") or after(p, "Balance") or after(p, "Siege balance")
            if re.fullmatch(r"[-−+]?[\d,]+", bal):
                neg = bal[0] in "-−"
                s["balance"] = f"{bal.lstrip('-−+')} for {(after(p, 'Defender') if neg else att)}"
            s["chest"] = re.sub(r"\D", "", after(p, "War chest"))
        sieges.append(s)
    elif len(c) >= 6 and "/player/" in c[2]:
        link = re.search(r'href="(/town/[^"]+)"[^>]*>(.*?)</a>', c[1], re.S)
        if not link: continue
        path, town = link[1], text(link[2])
        towns.append({"name": town, "mayor": text(c[2]), "occupied": "yes" if "Occupied" in text(c[1]) else ""})
        ul = re.search(r'<ul class="residents">(.*?)</ul>', get(html.unescape(path)), re.S)
        for m in re.findall(r'href="/player/[^"]+">(?:<img[^>]*>)?([^<]+)', ul[1] if ul else ""):
            members.append({"username": html.unescape(m).strip(), "town": town})

total = after(lines, "Residents")
if not towns or not sieges or not total.isdigit() or len(members) < int(total) * 0.8:
    sys.exit(f"Page looks different: {len(towns)} towns, {len(sieges)} sieges, {len(members)} of {total} members. Kept the old data.")

data = json.load(open("data.json", encoding="utf-8"))
data["nation"].update(name=name, leader=after(lines, "Leader"), capital=after(lines, "Capital"), residents=total)
data.update(updated=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), towns=towns, members=members, sieges=sieges)
with open("data.json", "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1, ensure_ascii=False)
print(len(towns), "towns", len(members), "members", [s for s in sieges if s["result"] == "active"])
