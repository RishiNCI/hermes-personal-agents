#!/usr/bin/env python3
"""OpsMentor study-time call via CallMeBot (Telegram voice call). No-agent cron script.
Silent (no output) on success or when no call is needed; non-zero exit on failure so the cron alerts."""
import json, os, sys, urllib.parse, urllib.request, datetime, re
user = os.environ.get("CALLMEBOT_TELEGRAM_USER", "").strip()
if not user:
    sys.exit(0)  # not configured yet
today = datetime.date.today().isoformat()
state_txt = open("/root/opsmentor/state.md").read() if os.path.exists("/root/opsmentor/state.md") else ""
t = {}
try:
    t = json.load(open("/root/opsmentor/today.json"))
except Exception:
    pass
if t.get("date") == today and t.get("done"):
    sys.exit(0)  # already studied today: no call
if "ONBOARDING: pending" in state_txt:
    text = ("Hi the owner, this is OpsMentor. It's study time. Before your first lesson, please answer the onboarding questions "
            "in your Discord thread. It takes five minutes, and you can reply with a voice note.")
else:
    topic = t.get("topic") if t.get("date") == today else None
    mins = t.get("minutes") or 60
    streak = t.get("streak")
    text = f"Hi the owner, this is OpsMentor. It's study time. "
    text += f"Today's topic is {topic}, about {mins} minutes. " if topic else "Your lesson for today is waiting in Discord. "
    if streak: text += f"Your streak is {streak} days, keep it going. "
    text += "Open Discord, start the lab, and reply done when you finish."
q = urllib.parse.urlencode({"user": user, "text": text, "lang": "en-GB-Standard-B", "rpt": "2", "cc": "missed", "timeout": "30"})
with urllib.request.urlopen("https://api.callmebot.com/start.php?" + q, timeout=60) as r:
    body = r.read().decode("utf-8", "replace")
low = body.lower()
if any(w in low for w in ("error", "not authorized", "not authorised", "invalid", "you need to", "/start")) and "call" not in low.split("error")[0][-40:]:
    print("Study call failed: " + re.sub(r"<[^>]+>", " ", body)[:300]); sys.exit(1)
