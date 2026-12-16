#!/usr/bin/env python3
"""Repository checks: frontmatter, sections, links, SVG validity, README/skill consistency."""
import re
import sys
import xml.dom.minidom as minidom
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
m = re.match(r"---\nname: (.+)\ndescription: (.+)\n---\n", skill)
check(m is not None, "SKILL.md: bad frontmatter")
if m:
    check(m.group(1) == "fivem-optimization", "SKILL.md: name must be fivem-optimization")
    check(len(m.group(2)) > 20, "SKILL.md: description too short")

sections = re.findall(r"^## (\d+)\. ", skill, re.M)
check(sections == [str(i) for i in range(1, 14)], "SKILL.md: sections 1..13 expected, got %s" % sections)

# every references/ file mentioned in SKILL.md or AGENTS.md exists
for doc in ("SKILL.md", "AGENTS.md"):
    text = (ROOT / doc).read_text(encoding="utf-8")
    for ref in re.findall(r"`(references/[\w.-]+)`", text):
        check((ROOT / ref).exists(), "%s mentions missing %s" % (doc, ref))

# README local links and images resolve
readme = (ROOT / "README.md").read_text(encoding="utf-8")
for target in re.findall(r'(?:src="|\]\()((?!https?:|#)[^")\s]+)', readme):
    check((ROOT / target).exists(), "README links to missing %s" % target)

check("13 sections" in (ROOT / "assets" / "pillars.svg").read_text(encoding="utf-8"), "pillars.svg is out of date")

for svg in sorted((ROOT / "assets").glob("*.svg")):
    try:
        minidom.parse(str(svg))
    except Exception as e:
        errors.append("%s: invalid XML (%s)" % (svg.name, e))
    text = svg.read_text(encoding="utf-8")
    check("<script" not in text and "http://" not in text.replace("http://www.w3.org/2000/svg", ""),
          "%s: contains script or external reference" % svg.name)

if errors:
    print("FAILED")
    for e in errors:
        print(" -", e)
    sys.exit(1)
print("OK: frontmatter, 13 sections, links, %d SVGs" % len(list((ROOT / "assets").glob("*.svg"))))
