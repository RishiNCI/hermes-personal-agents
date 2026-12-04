#!/usr/bin/env python3
"""Pass-3 guard: every number and every ATS keyword in the Pass-2 resume must still be in the humanized final.
Usage: check_preserve.py <cv-pass2.md> <cv.md>"""
import re, sys
sys.path.insert(0, "/root/job-agent/scripts")
from ats_check import find_skills
p2, fin = (open(f, encoding="utf-8").read() for f in sys.argv[1:3])
num = lambda t: set(re.findall(r"\d+(?:[.,]\d+)?\s?(?:%|x|k|m|\+)?", t.lower()))
lost_n = sorted(n.strip() for n in num(p2) - num(fin) if not re.fullmatch(r"(19|20)\d\d", n.strip()))
lost_k = sorted(set(find_skills(p2)) - set(find_skills(fin)))
probs = []
if lost_n: probs.append("numbers dropped in humanize pass: " + ", ".join(lost_n))
if lost_k: probs.append("keywords dropped in humanize pass: " + ", ".join(lost_k))
if probs: print("REJECTED:\n- " + "\n- ".join(probs)); sys.exit(1)
print("preserve check ok: all numbers and keywords kept")
