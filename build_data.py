#!/usr/bin/env python3
"""Build papers.json for the website from the Awesome-Inference-Time-Scaling README.

    python3 build_data.py ../Awesome-Inference-Time-Scaling/README.md
"""
import json, re, sys

src = open(sys.argv[1] if len(sys.argv) > 1 else "README.md", encoding="utf-8").read()
toc = src[src.index("## 📖 Paper List"):]
groups, sec_group, sec_emoji = [], {}, {}
cur = None
for line in toc.split("\n### ")[0].splitlines():
    m = re.match(r"\*\*(.+)\*\*$", line.strip())
    if m:
        cur = m.group(1); groups.append({"name": cur, "sections": []}); continue
    m = re.match(r"- (\S+) \[(.+?)\]\(#", line)
    if m:
        if cur is None:  # flat table of contents: one implicit group
            cur = "Topics"; groups.append({"name": cur, "sections": []})
        groups[-1]["sections"].append(m.group(2)); sec_group[m.group(2)] = cur; sec_emoji[m.group(2)] = m.group(1)

papers = []
for block in re.split(r"(?m)^### ", src)[1:]:
    sec = block.split("\n", 1)[0].strip()
    if sec not in sec_group:
        continue
    for e in re.split(r"(?m)^(?=🔹 )", block):
        if not e.startswith("🔹"):
            continue
        m = re.match(r"🔹 \[(.+?)\]\((.+?)\)", e)
        def field(name):
            f = re.search(r"\*\*" + re.escape(name) + r":\*\* (.+)", e)
            return f.group(1).strip() if f else ""
        code = re.search(r"\*\*Official Code:\*\* \[[^\]]*\]\(([^)]+)\)", e)
        repo = re.search(r"img\.shields\.io/github/stars/([^?]+)\?", e)
        proj = re.search(r"\*\*Project Page:\*\* \[[^\]]*\]\(([^)]+)\)", e)
        venue = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", field("Publisher"))
        if not repo and code:
            gh = re.match(r"https://github\.com/([^/]+/[^/#?]+)", code.group(1))
            repo = gh and gh
        aid = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", m.group(2))
        papers.append({
            "section": sec, "title": m.group(1), "url": m.group(2),
            "arxiv": aid.group(1) if aid else "",
            "authors": field("Authors"), "date": field("Date"), "venue": venue,
            "tldr": re.sub(r"<!--.*?-->", "", field("TL;DR")).strip(),
            "code": code.group(1) if code else "", "repo": repo.group(1).removesuffix(".git") if repo else "",
            "project": proj.group(1) if proj else "",
        })
import datetime
out = {"groups": groups, "emoji": sec_emoji, "papers": papers, "updated": datetime.date.today().isoformat()}
json.dump(out, open("papers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(papers), "papers,", sum(len(g["sections"]) for g in groups), "sections")
