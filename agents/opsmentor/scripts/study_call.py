#!/usr/bin/env python3
"""OpsMentor study call via CallMeBot (Telegram). Runs every 30 min; calls only at today's study slot(s), picked from the shift
roster (/root/opsmentor/roster.md, falls back to /root/nutri/roster.md). Silent when nothing to do; exit 1 on API failure."""
import json, os, re, sys, urllib.parse, urllib.request, datetime
user = os.environ.get("CALLMEBOT_TELEGRAM_USER", "").strip()
now = datetime.datetime.now()
today = now.date().isoformat()
# study slots (local time) by shift start
SLOTS = {"07:00": ["16:30"], "10:00": ["19:00"], "14:00": ["10:30"], "22:00": ["15:00"], "OFF": ["10:30", "18:30"]}
DEFAULT = ["19:00"]
def shift_for(day):
    for p in ("/root/opsmentor/roster.md", "/root/nutri/roster.md"):
        if os.path.exists(p):
            for line in open(p):
                if line.startswith(f"| {day} "):
                    cells = [c.strip() for c in line.strip().strip("|").split("|")]
                    if len(cells) >= 4 and cells[3].upper() == "OFF": return "OFF"
                    m = re.search(r"(\d\d:\d\d)\s*[–-]", cells[2] if len(cells) > 2 else "")
                    return m.group(1) if m else None
    return None
shift = shift_for(today)
slots = SLOTS.get(shift, DEFAULT)
if "--show" in sys.argv:
    print(f"{today} shift={shift} study slots={slots}"); sys.exit(0)
due = None
for s in slots:
    h, m = map(int, s.split(":")); st = now.replace(hour=h, minute=m, second=0, microsecond=0)
    if st <= now < st + datetime.timedelta(minutes=30): due = s
if not due or not user:
    sys.exit(0)
mark = f"/root/opsmentor/.called-{today}-{due.replace(':','')}"
if os.path.exists(mark): sys.exit(0)
state_txt = open("/root/opsmentor/state.md").read() if os.path.exists("/root/opsmentor/state.md") else ""
try: t = json.load(open("/root/opsmentor/today.json"))
except Exception: t = {}
if t.get("date") == today and t.get("done"): sys.exit(0)
if "ONBOARDING: pending" in state_txt:
    text = ("Hi the owner, this is OpsMentor. It's study time. Before your first lesson, please answer the onboarding questions "
            "in your Discord thread. Five minutes, and a voice note is fine.")
else:
    topic = t.get("topic") if t.get("date") == today else None
    text = "Hi the owner, this is OpsMentor. It's study time. "
    text += f"Today's topic is {topic}, about {t.get('minutes') or 60} minutes. " if topic else "Your lesson for today is waiting in Discord. "
    if t.get("streak"): text += f"Your streak is {t['streak']} days. "
    text += "Open Discord, start the lab, and reply done when you finish."
q = urllib.parse.urlencode({"user": user, "text": text, "lang": "en-GB-Standard-B", "rpt": "2", "cc": "missed", "timeout": "30"})
with urllib.request.urlopen("https://api.callmebot.com/start.php?" + q, timeout=60) as r:
    body = r.read().decode("utf-8", "replace")
open(mark, "w").write(body[:200])
low = body.lower()
if "not authori" in low or "invalid" in low or "/start" in low:
    print("Study call failed: " + re.sub(r"<[^>]+>", " ", body)[:300]); sys.exit(1)
