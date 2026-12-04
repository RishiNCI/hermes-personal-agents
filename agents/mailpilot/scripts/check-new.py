#!/usr/bin/env python3
"""Cron gate for MailPilot: lists INBOX emails not yet processed. Prints {"wakeAgent": false} when nothing is new."""
import json, os, subprocess, datetime
STATE = "/root/mailpilot/processed.txt"
env = dict(os.environ); env["RUST_LOG"] = "error"
out = subprocess.run(["himalaya", "envelope", "list", "-f", "INBOX", "-o", "json", "--page-size", "60"],
                     capture_output=True, text=True, env=env, timeout=90)
if out.returncode != 0:
    raise SystemExit("himalaya failed: " + out.stderr[-300:])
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
