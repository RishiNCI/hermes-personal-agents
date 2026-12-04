#!/usr/bin/env python3
"""Humanize check for CVs and cover letters. Usage: cv_lint.py <file.md|.txt|.docx> [--cover]. Exit 1 with reasons."""
import re, sys, collections
p = sys.argv[1]
if p.endswith(".docx"):
    import docx; t = "\n".join(x.text for x in docx.Document(p).paragraphs)
else:
    t = open(p, encoding="utf-8").read()
low = t.lower(); probs = []
if re.search("[—–]", t): probs.append("em/en dashes: use commas, full stops or a plain hyphen (dates: 'Jul 2021 - Feb 2023')")
banned = ["spearheaded","leveraged","leveraging","dynamic","synergy","synergies","results-driven","results driven","passionate","detail-oriented",
 "proven track record","go-getter","utilize","utilized","utilise","utilised","seamless","seamlessly","robust","cutting-edge","cutting edge","innovative",
 "best-in-class","world-class","thought leader","self-starter","hard-working","hardworking","team player","think outside the box","fast-paced environment",
 "orchestrated","championed","pioneered","revolutionized","revolutionised","empowered","delve","tapestry","testament","meticulous","adept at",
 "i have not","i haven't","have not run","not at scale","note:","(placeholder","[","]","tbd","lorem","as an ai","furthermore","moreover","additionally",
 "in today's","ever-evolving","evolving landscape","honed","wealth of experience","excellent communication skills","strong communication skills",
 "accomplished ","measured by"]
hits = sorted({b.strip() for b in banned if b in low})
if hits: probs.append("AI-sounding / filler / non-final wording: " + ", ".join(hits))
bul = [l.strip()[2:].strip() for l in t.splitlines() if l.strip().startswith(("- ","* ","• "))]
first = collections.Counter(b.split()[0].lower().strip(",.") for b in bul if b.split())
rep = [f"{w} x{n}" for w,n in first.items() if n > 2]
if rep: probs.append("too many bullets start with the same word: " + ", ".join(rep))
pat = [b for b in bul if re.search(r"\bby\b.*\b(measured|resulting)\b|\bresulting in\b", b.lower())]
if len(pat) > 3: probs.append(f"{len(pat)} bullets use the same 'X, resulting in Y, by Z' formula: vary the structure")
if "--cover" in sys.argv:
    w = len(re.findall(r"\w+", t))
    if w > 330: probs.append(f"cover letter too long ({w} words): keep it under ~300")
    if "dear hiring manager" in low and "i am writing to" in low: probs.append("cliché opener ('I am writing to...')")
    if "!" in t: probs.append("exclamation marks")
if probs: print("REJECTED:\n- " + "\n- ".join(probs)); sys.exit(1)
print("humanize check ok")
