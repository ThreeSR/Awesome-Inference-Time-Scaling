#!/usr/bin/env python3
"""Build papers.json for the website from the Awesome-Inference-Time-Scaling README.

    python3 build_data.py ../Awesome-Inference-Time-Scaling/README.md

The README (master branch) is the source of truth. The site groups its topics
into browsing modules (MODULES below); every README topic must belong to
exactly one, or the build stops.
"""
import datetime, json, re, sys

MODULES = [
    ("Self-Improvement", ["Self-Improvement and RSI"]),
    ("Agentic Scaling", ["Agentic Test-Time Scaling"]),
    ("Search and Verifiers", ["Search and Verifiers"]),
    ("Parallel and Sequential", ["Parallel Scaling", "Sequential Refinement"]),
    ("Efficiency", ["Efficient Test-Time Scaling"]),
    ("Test-Time Training", ["Test-Time Training and RL"]),
    ("Generation and Applications", ["Generation and Diffusion", "Domain-Specific Applications"]),
    ("Analysis and Surveys", ["Benchmarks and Analysis", "Surveys and Position"]),
]
TYPE_BY_SECTION = {"Benchmarks and Analysis": "Benchmark or analysis", "Surveys and Position": "Survey or position"}

# Publisher strings come from Semantic Scholar or from contributors, so they vary.
# Map them to short names. A full conference name without a year stays without
# a year: the arXiv date is not always the publication year.
FULL = [
    (r"^Conference on Empirical Methods in Natural Language Processing$", "EMNLP"),
    (r"^International Conference on Learning Representations$", "ICLR"),
    (r"^Neural Information Processing Systems$", "NeurIPS"),
    (r"^International Conference on Machine Learning$", "ICML"),
    (r"^Annual Meeting of the Association for Computational Linguistics$", "ACL"),
    (r"^International Conference on Automated Software Engineering$", "ASE"),
    (r"^Findings of the Association for Computational Linguistics: (\w+) (\d{4})$", r"Findings of \1 \2"),
    (r"^Figshare\b.*", "Figshare"),
]


def short_venue(v):
    v = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", v).strip()
    m = re.match(r"^arXiv(?:\.org)?\s*(?:;\s*(?:accepted to|published (?:in|at))\s+(.+)|\((.+)\))$", v)
    if m:
        v = (m.group(1) or m.group(2)).strip()
    if re.match(r"^arXiv(\.org)?( \d{4})?$", v) or not v:
        return "arXiv.org"
    for pat, rep in FULL:
        if re.match(pat, v):
            return re.sub(pat, rep, v)
    return v


src = open(sys.argv[1] if len(sys.argv) > 1 else "README.md", encoding="utf-8").read()
sec_group = {s: g for g, ss in MODULES for s in ss}
readme_secs = re.findall(r"(?m)^### (.+)$", src[src.index("## 📖 Paper List"):])
assert sorted(readme_secs) == sorted(sec_group), (set(readme_secs) ^ set(sec_group))


def field(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* (.+)", e)
    return f.group(1).strip() if f else ""


def link(e, name):
    f = re.search(r"\*\*" + re.escape(name) + r":\*\* \[[^\]]*\]\(([^)]+)\)", e)
    return f.group(1) if f else ""


papers = []
for block in re.split(r"(?m)^### ", src)[1:]:
    sec = block.split("\n", 1)[0].strip()
    if sec not in sec_group:
        continue
    for e in re.split(r"(?m)^(?=🔹 )", block):
        if not e.startswith("🔹"):
            continue
        m = re.match(r"🔹 \[(.+?)\]\((.+?)\)", e)
        title, url = m.group(1), m.group(2)
        aid = re.search(r"arxiv\.org/abs/(\d{4}\.\d{4,5})", url)
        aid = aid.group(1) if aid else ""
        code = link(e, "Official Code") or link(e, "Official Portal & Index")
        repo = re.match(r"https://github\.com/([^/]+/[^/#?]+)", code or "")
        repo = re.sub(r"\.git$", "", repo.group(1)) if repo else ""
        project = link(e, "Project Page")
        if not project:
            pp = re.search(r"\[Project Page\]\(([^)]+)\)", e)
            project = pp.group(1) if pp else ""
        ab = re.search(r"<summary>Expand</summary>\s*\n\s*(.+?)\n\s*</details>", e, re.S)
        papers.append({
            "section": sec, "group": sec_group[sec], "title": title, "url": url, "arxiv": aid,
            "authors": field(e, "Authors"), "date": field(e, "Date"),
            "venue": short_venue(field(e, "Publisher")), "type": TYPE_BY_SECTION.get(sec, "Method"),
            "tldr": re.sub(r"<!--.*?-->", "", field(e, "TL;DR")).strip().strip("_"),
            "abstract": " ".join(ab.group(1).split()) if ab else "",
            "code": code, "repo": repo, "project": project,
        })

out = {"groups": [{"name": g, "sections": ss} for g, ss in MODULES], "papers": papers,
       "updated": datetime.date.today().isoformat()}
json.dump(out, open("papers.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print(len(papers), "papers,", len(sec_group), "topics,", sum(1 for p in papers if p["code"]), "with code;",
      "no date:", [p["title"] for p in papers if not p["date"]])
