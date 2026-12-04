#!/usr/bin/env python3
"""Relays new MailPilot inbox updates (mail profile cron outputs) to WhatsApp. Empty stdout = nothing to send."""
import glob, os, re
OUT = "/root/.hermes/profiles/mail/cron/output"
STATE = "/root/mailpilot/relayed.txt"
done = set(open(STATE).read().split()) if os.path.exists(STATE) else set()
files = sorted(glob.glob(os.path.join(OUT, "*", "*.md")), key=os.path.getmtime)
msgs = []
for f in files:
    key = os.path.relpath(f, OUT)
    if key in done:
        continue
    done.add(key)
    text = open(f, encoding="utf-8", errors="replace").read()
    if "# Cron Job: Inbox check" not in text:
        continue
    m = re.search(r"\n## Response\s*\n(.*)\Z", text, re.S)
    resp = (m.group(1).strip() if m else "")
    if not resp or re.fullmatch(r"\W*\[?S\w*NT\]?\W*", resp) or "[SILENT]" in resp:
        continue
    resp = resp.replace("Reply here to change any draft.", "Reply in this group to change any draft.")
    msgs.append(resp)
with open(STATE, "w") as fh:
    fh.write("\n".join(sorted(done)))
if msgs:
    print("\n\n".join(msgs))
