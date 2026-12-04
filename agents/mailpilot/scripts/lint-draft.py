#!/usr/bin/env python3
"""Rejects drafts that look AI-written or are not ready to send. Exit 1 with reasons."""
import re, sys
body = open(sys.argv[1], encoding="utf-8").read()
low = body.lower()
problems = []
if re.search("[—–]", body):
    problems.append("contains an em/en dash: use a comma, full stop or plain hyphen")
if re.search(r"\[[^\]]*\]|\{[^}]*\}|<[A-Z ]+>|\bTBD\b|\bXX+\b", body):
    problems.append("contains a placeholder ([...], {...}, TBD, XX): drafts must be ready to send, so ask the owner for the missing fact instead")
if re.search(r"^\s*>", body, re.M):
    problems.append("contains quoted text: write only the reply, Gmail threads it automatically")
if re.search("[\U0001F300-\U0001FAFF☀-➿]", body):
    problems.append("contains emoji")
if "!" in body:
    problems.append("contains an exclamation mark (the owner never uses them)")
banned = ["hope this email finds you", "hope you are doing well", "hope you're doing well", "hope you are well",
          "genuinely", "truly", "delighted", "thrilled", "excited to", "i wanted to reach out", "reaching out",
          "flag up front", "one thing to flag", "touch base", "circle back", "don't hesitate", "do not hesitate",
          "great question", "i appreciate you", "leverage", "seamless", "robust", "furthermore", "additionally",
          "moreover", "in addition,", "rest assured", "i trust this", "as an ai", "it's worth noting",
          "it is worth noting", "navigate", "landscape", "resonate", "align with", "aligns with", "deeply",
          "keen to explore", "at your earliest convenience", "sounds fascinating", "really appeals", "appeals to me", " appeals", "exciting opportunity", "i am confident", "i'm confident", "passionate", "sounds close to", "would like to hear more", "sounds like a great", "sounds interesting", "sounds very interesting"]
hits = [b for b in banned if b in low]
if hits:
    problems.append("uses AI-sounding phrases: " + ", ".join(hits))
lines = [x.strip() for x in body.strip().splitlines()]
if not lines or not re.match(r"^(Hi|Hello|Dear)\s+\S.*,$", lines[0]):
    problems.append('first line must be a greeting like "Hi Lee," or "Dear Ms Smith,"')
paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
if len(paras) > 1 and re.search(r"\b(looks like|sounds|good fit|great fit|interesting|exciting|impressive|perfect)\b", paras[1].split(".")[0].lower() + " " + (paras[1].split(".")[1].lower() if paras[1].count(".") > 1 else "")):
    problems.append("the opening must only thank them; do not comment on the role, company or their message")
if re.search(r"(?im)^\s*one thing\b", body):
    problems.append('do not start a sentence with "One thing"')
words = len(re.findall(r"\w+", body))
if words > 120:
    problems.append("too long (%d words): the owner writes 3-8 lines" % words)
if problems:
    print("DRAFT REJECTED - rewrite and try again:\n- " + "\n- ".join(problems))
    sys.exit(1)
print("lint ok")
