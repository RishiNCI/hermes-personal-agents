#!/usr/bin/env python3
"""Deterministic ATS check: parse a CV the way an ATS would and score it against a job description.
Usage: ats_check.py <cv.pdf|cv.docx|cv.md> <job.txt> [--master master-cv.md] [--json]
Score is an estimate of parseability + keyword coverage, not any employer's real ATS score."""
import json, re, subprocess, sys, os
from collections import Counter

SKILLS = """aws,amazon web services,azure,gcp,google cloud,kubernetes,k8s,eks,aks,gke,openshift,docker,containers,helm,argocd,argo cd,flux,
terraform,terragrunt,cloudformation,pulumi,ansible,puppet,chef,saltstack,packer,vagrant,jenkins,gitlab ci,gitlab,github actions,github,bitbucket,
azure devops,circleci,teamcity,bamboo,spinnaker,ci/cd,cicd,continuous integration,continuous delivery,git,python,bash,shell scripting,powershell,go,golang,
java,javascript,typescript,node.js,ruby,perl,sql,postgresql,mysql,oracle,mongodb,redis,kafka,rabbitmq,elasticsearch,opensearch,linux,rhel,red hat,ubuntu,
centos,unix,windows server,active directory,macos,vmware,hyper-v,networking,tcp/ip,dns,dhcp,http,https,tls,ssl,load balancing,nginx,apache,haproxy,
iis,tomcat,weblogic,websphere,jboss,middleware,api,rest,microservices,serverless,lambda,ec2,s3,rds,vpc,iam,cloudwatch,route 53,cloudfront,
prometheus,grafana,splunk,datadog,new relic,dynatrace,appdynamics,elk,kibana,logstash,loki,opentelemetry,nagios,zabbix,pagerduty,opsgenie,
monitoring,observability,alerting,logging,sre,site reliability,slo,sli,sla,error budget,incident management,incident response,problem management,
change management,root cause analysis,rca,postmortem,on-call,itil,servicenow,jira,confluence,remedy,zendesk,salesforce,troubleshooting,
production support,application support,technical support,l2,l3,runbooks,automation,scripting,capacity planning,disaster recovery,backup,
high availability,scalability,security,devsecops,sonarqube,vault,secrets management,soc 2,iso 27001,gdpr,agile,scrum,kanban,
customer facing,stakeholder management,documentation,mentoring,ai,machine learning,mlops,llm,data pipelines,power bi,excel""".replace("\n","").split(",")
SKILLS = sorted({s.strip() for s in SKILLS if s.strip()}, key=len, reverse=True)
HEADINGS = {"summary": r"(professional )?(summary|profile)", "skills": r"(core |technical |key )?skills", "experience": r"(professional |work )?experience|employment history",
            "education": r"education", "certifications": r"certifications?|licen[cs]es"}

def text_of(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        return subprocess.run(["pdftotext", "-enc", "UTF-8", path, "-"], capture_output=True, text=True).stdout
    if ext == ".docx":
        import docx
        d = docx.Document(path)
        return "\n".join(p.text for p in d.paragraphs)
    return open(path, encoding="utf-8", errors="replace").read()

def docx_layout_flags(path):
    flags = []
    if not path.lower().endswith(".docx"): return flags
    import docx, zipfile
    d = docx.Document(path)
    if d.tables: flags.append(f"{len(d.tables)} table(s): some ATS parsers scramble tables")
    z = zipfile.ZipFile(path); names = z.namelist()
    if any(n.startswith("word/media/") for n in names): flags.append("contains images/graphics")
    xml = z.read("word/document.xml").decode("utf8", "ignore")
    if "<w:cols " in xml and 'w:num="2"' in xml: flags.append("multi-column layout")
    if "<w:txbxContent" in xml: flags.append("text boxes (often skipped by ATS)")
    if any(n.startswith("word/header") for n in names):
        hx = "".join(z.read(n).decode("utf8","ignore") for n in names if n.startswith("word/header"))
        if "@" in hx: flags.append("contact details inside header (some ATS skip headers)")
    return flags

def find_skills(t):
    t = " " + re.sub(r"\s+", " ", t.lower()) + " "
    found = Counter()
    for s in SKILLS:
        n = len(re.findall(r"(?<![a-z0-9])" + re.escape(s) + r"(?![a-z0-9])", t))
        if n: found[s] = n
    # collapse synonyms
    syn = {"k8s":"kubernetes","amazon web services":"aws","google cloud":"gcp","cicd":"ci/cd","golang":"go","red hat":"rhel","argo cd":"argocd","rca":"root cause analysis","site reliability":"sre"}
    for a,b in syn.items():
        if a in found: found[b] += found.pop(a)
    return found

def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) < 2: print(__doc__); sys.exit(2)
    cv_path, jd_path = a[0], a[1]
    master = sys.argv[sys.argv.index("--master")+1] if "--master" in sys.argv else None
    cv = text_of(cv_path); jd = open(jd_path, encoding="utf-8", errors="replace").read()
    issues, score_parts = [], {}
    words = len(re.findall(r"\w+", cv))
    if words < 150: issues.append("very little text extracted: the file may be an image or badly formatted")
    # contact
    contact = {"email": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", cv)), "phone": bool(re.search(r"\+?\d[\d\s()-]{8,}", cv)),
               "linkedin": "linkedin.com" in cv.lower(), "location": bool(re.search(r"dublin|ireland|cork|galway|limerick", cv.lower()))}
    for k,v in contact.items():
        if not v: issues.append(f"missing {k} in parsed text")
    score_parts["contact"] = 10 * sum(contact.values()) / 4
    # headings
    lines = [l.strip().lower() for l in cv.splitlines() if l.strip()]
    present = {h: any(re.fullmatch(p, l.strip(" :")) for l in lines) for h,p in HEADINGS.items()}
    for h,v in present.items():
        if not v: issues.append(f"no standard '{h}' heading found")
    score_parts["headings"] = 15 * sum(present.values()) / len(HEADINGS)
    # format
    fl = docx_layout_flags(cv_path); issues += fl
    if re.search("[•●▪‣⁃]", cv) is None and words > 150 and cv_path.endswith(".pdf"):
        pass
    if re.search("[-]", cv): issues.append("private-use glyphs (icon fonts) in text: ATS will show junk characters")
    if cv_path.endswith(".pdf"):
        # pdftotext writes a form feed after every page, so count them rather
        # than adding one: 2 pages means 2 form feeds, not 3 pages.
        pages = cv.count("\f") or 1
        if not cv.endswith("\f"):
            pages += 1
    else:
        pages = max(1, round(words / 550))
    if pages > 2: issues.append(f"{pages} pages: aim for 1-2")
    score_parts["format"] = max(0, 15 - 4*len(fl) - (5 if pages > 2 else 0))
    # dates
    dates = re.findall(r"(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.? \d{4}|\b\d{2}/\d{4}\b", cv.lower())
    if len(dates) < 2: issues.append("few recognisable dates (use 'Mon YYYY - Mon YYYY')")
    score_parts["dates"] = 5 if len(dates) >= 2 else 1
    # keywords
    jd_sk, cv_sk = find_skills(jd), find_skills(cv)
    master_sk = find_skills(open(master).read()) if master else Counter()
    req = [k for k,_ in jd_sk.most_common()]
    matched = [k for k in req if k in cv_sk]
    missing = [k for k in req if k not in cv_sk]
    weights = {k: 1 + min(jd_sk[k], 3) for k in req}
    cov = (sum(weights[k] for k in matched) / sum(weights.values())) if req else 1
    score_parts["keywords"] = round(55 * cov, 1)
    total = round(sum(score_parts.values()))
    res = {"score": total, "parts": score_parts, "pages": pages, "words": words, "matched_keywords": matched,
           "missing_but_in_master_cv": [k for k in missing if k in master_sk],
           "missing_not_evidenced": [k for k in missing if k not in master_sk] if master else missing,
           "issues": issues}
    if "--json" in sys.argv: print(json.dumps(res, indent=1)); return
    print(f"ATS estimate: {total}/100  (keywords {score_parts['keywords']}/55, headings {score_parts['headings']:.0f}/15, format {score_parts['format']}/15, contact {score_parts['contact']:.0f}/10, dates {score_parts['dates']}/5)")
    print(f"Pages: {pages}, words: {words}")
    print("Matched:", ", ".join(matched) or "-")
    if master: print("Missing but TRUE in master CV (add naturally):", ", ".join(res["missing_but_in_master_cv"]) or "-")
    print("Missing and not evidenced (do NOT claim):", ", ".join(res["missing_not_evidenced"]) or "-")
    print("Issues:", "; ".join(issues) or "none")

if __name__ == "__main__": main()
