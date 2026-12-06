#!/usr/bin/env python3
"""Cron gate for MailPilot: lists INBOX emails not yet processed. Prints {"wakeAgent": false} when nothing is new."""
import json, os, subprocess, datetime
STATE = "/root/mailpilot/processed.txt"
env = dict(os.environ); env["RUST_LOG"] = "error"
out = subprocess.run(["himalaya", "envelope", "list", "-f", "INBOX", "-o", "json", "--page-size", "60"],
                     capture_output=True, text=True, env=env, timeout=90)
ALERT = "/root/mailpilot/.login-alert"
if out.returncode != 0:
    import time as _t
    auth = "credentials" in out.stderr.lower() or "authenticat" in out.stderr.lower()
    last = os.path.getmtime(ALERT) if os.path.exists(ALERT) else 0
    if _t.time() - last > 12 * 3600:
        open(ALERT, "w").write(out.stderr[-500:])
        print("MAILPILOT HEALTH ALERT: Gmail login failed (" + ("invalid app password" if auth else "connection error") + "). "
              "Do not triage. Send the owner ONE short message: MailPilot can't read Gmail since the app password stopped working; "
              "he should create a new Gmail app password (or ask to have it recreated), and nothing in the inbox is being watched until then.")
    else:
        print(json.dumps({"wakeAgent": False}))
    raise SystemExit
if os.path.exists(ALERT):
    os.remove(ALERT)
envs = json.loads(out.stdout or "[]")
first_run = not os.path.exists(STATE)
seen = set() if first_run else set(open(STATE).read().split())
cutoff = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(days=3)
new = []
for e in envs:
    i = str(e["id"])
    if i in seen:
        continue
    if first_run:
        try:
            d = datetime.datetime.fromisoformat(e.get("date", "").replace(" ", "T"))
            if d < cutoff or "Seen" in (e.get("flags") or []):
                seen.add(i)
                continue
        except Exception:
            pass
    new.append(e)
for e in new:
    seen.add(str(e["id"]))
with open(STATE, "w") as fh:
    fh.write("\n".join(sorted(seen, key=int)))
if not new:
    print(json.dumps({"wakeAgent": False}))
    raise SystemExit
print(f"{len(new)} new email(s) in INBOX since last check (read with `himalaya message read -p <id>`; -p keeps them unread):")
for e in new:
    f = e.get("from") or {}
    flags = ",".join(e.get("flags") or [])
    print(f"- id {e['id']} | from: {f.get('name') or ''} <{f.get('addr') or ''}> | subject: {e.get('subject', '')} | date: {e.get('date', '')} | flags: {flags}")
