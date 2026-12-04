#!/usr/bin/env python3
"""JobHunter discovery gate. Pulls new Ireland roles from public ATS boards (Greenhouse/Ashby/Lever) and LinkedIn alert emails,
filters by role family + location, saves full descriptions to /root/job-agent/jobs/inbox/, prints a list for the agent.
Prints {"wakeAgent": false} when there is nothing new."""
import json, os, re, subprocess, time, html, urllib.request, datetime, hashlib
BASE = "/root/job-agent"; INBOX = f"{BASE}/jobs/inbox"; SEEN = f"{BASE}/jobs/seen.json"
os.makedirs(INBOX, exist_ok=True)
seen = json.load(open(SEEN)) if os.path.exists(SEEN) else {}
first_run = not seen
ROLE = re.compile(r"\b(sre|site reliability|reliability|devops|dev ops|platform|cloud|infrastructure|production (support|engineer|specialist|operations)|application support|"
                  r"technical support|support engineer|systems engineer|it operations|middleware|technical operations|operations engineer|observability|"
                  r"incident|noc|deployment engineer|customer reliability|solutions engineer|forward deployed|technical account)\b", re.I)
EXCLUDE = re.compile(r"\b(staff|principal|director|head of|vp|vice president|intern|internship|graduate programme|manager, |sales|account executive|recruiter|counsel|designer|marketing|finance|legal|accounting|accountant|tax|android|ios)\b", re.I)
LOC = re.compile(r"\b(ireland|dublin|cork|galway|limerick|waterford)\b", re.I)
REMOTE_EU = re.compile(r"remote.*(emea|europe|eu\b)|(emea|europe).*remote", re.I)
def get(u, js=True):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (JobHunter personal job search)"})
    with urllib.request.urlopen(req, timeout=25) as r:
        b = r.read().decode("utf-8", "replace")
    return json.loads(b) if js else b
def clean(h): return re.sub(r"\n{3,}", "\n\n", re.sub(r"<[^>]+>", "\n", html.unescape(html.unescape(h or "")))).strip()
def keep(title, loc):
    return ROLE.search(title or "") and not EXCLUDE.search(title or "") and (LOC.search(loc or "") or REMOTE_EU.search(loc or ""))
new = []
def add(src, jid, company, title, loc, url, desc, posted=""):
    key = f"{src}:{jid}"
    if key in seen: return
    seen[key] = datetime.date.today().isoformat()
    if first_run and src != "linkedin":  # baseline: don't flood with the whole backlog, keep only recent postings
        try:
            if posted and (datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(posted.replace("Z","+00:00"))).days > 7: return
        except Exception: pass
    slug = re.sub(r"[^a-z0-9]+", "-", f"{company}-{title}".lower()).strip("-")[:70]
    path = f"{INBOX}/{datetime.date.today().isoformat()}-{slug}-{hashlib.md5(key.encode()).hexdigest()[:6]}.md"
    with open(path, "w") as f:
        f.write(f"# {title}\nCompany: {company}\nLocation: {loc}\nSource: {src}\nURL: {url}\nPosted: {posted}\nFound: {datetime.date.today()}\n\n## Description\n{desc}\n")
    new.append((company, title, loc, url, path))
boards = json.load(open(f"{BASE}/config/boards.json"))
for kind, token in boards:
    try:
        if kind == "greenhouse":
            for j in get(f"https://boards-api.greenhouse.io/v1/boards/{token}/jobs?content=true").get("jobs", []):
                loc = (j.get("location") or {}).get("name", "")
                if keep(j.get("title"), loc):
                    add("greenhouse", f"{token}-{j['id']}", token.title(), j["title"], loc, j.get("absolute_url",""), clean(j.get("content")), j.get("updated_at",""))
        elif kind == "ashby":
            for j in get(f"https://api.ashbyhq.com/posting-api/job-board/{token}").get("jobs", []):
                loc = (j.get("location") or "") + " " + " ".join(x.get("location","") for x in j.get("secondaryLocations", []) or [])
                if keep(j.get("title"), loc):
                    add("ashby", f"{token}-{j['id']}", token.title(), j["title"], loc.strip(), j.get("jobUrl",""), j.get("descriptionPlain") or clean(j.get("descriptionHtml")), j.get("publishedAt",""))
        elif kind == "lever":
            for j in get(f"https://api.lever.co/v0/postings/{token}?mode=json"):
                loc = json.dumps(j.get("categories", {}))
                if keep(j.get("text"), loc):
                    add("lever", f"{token}-{j['id']}", token.title(), j["text"], (j.get("categories") or {}).get("location",""), j.get("hostedUrl",""), j.get("descriptionPlain",""), "")
    except Exception as e:
        pass
# LinkedIn job-alert emails (last 2 days) via himalaya, read with -p (stays unread)
try:
    env = dict(os.environ, RUST_LOG="error")
    lst = json.loads(subprocess.run(["himalaya","envelope","list","-f","INBOX","-o","json","--page-size","120"], capture_output=True, text=True, env=env, timeout=90).stdout or "[]")
    cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=2)
    for e in lst:
        addr = ((e.get("from") or {}).get("addr") or "").lower()
        if "jobalerts" not in addr and "jobs-noreply@linkedin" not in addr: continue
        try:
            if datetime.datetime.fromisoformat(e["date"].replace(" ", "T")) < cutoff: continue
        except Exception: pass
        body = subprocess.run(["himalaya","message","read","-p",str(e["id"])], capture_output=True, text=True, env=env, timeout=60).stdout
        for m in re.finditer(r"linkedin\.com/(?:comm/)?jobs/view/(\d+)", body):
            jid = m.group(1)
            if f"linkedin:{jid}" in seen: continue
            try:
                page = get(f"https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/{jid}", js=False); time.sleep(1.5)
                title = clean((re.search(r'<h2[^>]*top-card-layout__title[^>]*>(.*?)</h2>', page, re.S) or [None,""])[1]).strip()
                comp = clean((re.search(r'topcard__org-name-link[^>]*>(.*?)</a>', page, re.S) or [None,""])[1]).strip()
                loc = clean((re.search(r'topcard__flavor topcard__flavor--bullet[^>]*>(.*?)</span>', page, re.S) or [None,""])[1]).strip()
                desc = clean((re.search(r'show-more-less-html__markup[^>]*>(.*?)</div>', page, re.S) or [None,""])[1])
            except Exception:
                title, comp, loc, desc = "", "", "", ""
            if title and keep(title, loc):
                add("linkedin", jid, comp, title, loc, f"https://www.linkedin.com/jobs/view/{jid}", desc)
            else:
                seen[f"linkedin:{jid}"] = datetime.date.today().isoformat()
except Exception:
    pass
json.dump(seen, open(SEEN, "w"))
if not new:
    print(json.dumps({"wakeAgent": False})); raise SystemExit
print(f"{len(new)} new matching job(s) saved in {INBOX}:")
for c, t, l, u, p in new:
    print(f"- {c} | {t} | {l} | {u} | file: {p}")
