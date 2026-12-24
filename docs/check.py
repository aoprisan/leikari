#!/usr/bin/env python3
"""Checks the documentation against the code.

- Every `blood` block of a lesson stands word for word in the lesson's program (or in the file named
  behind ```blood).
- The `text` block of a lesson is what the program prints.
- The reference names everything public.
- Links to files lead somewhere.
"""
import re
import subprocess
import sys
import textwrap
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
errors = []


def flat(code):
    return textwrap.dedent(code).strip("\n")


def quoted(block, source):
    """Whether the lines of `block` follow each other in `source`, whatever the indentation."""
    want = flat(block).split("\n")
    have = source.split("\n")
    return any(flat("\n".join(have[i:i + len(want)])) == "\n".join(want) for i in range(len(have)))


def lesson(path):
    text = path.read_text()
    program = re.match(r"<!-- program: (\S+) -->", text)
    if not program:
        return [f"{path.name}: no program named"]
    out = []
    source = (ROOT / program[1]).read_text()
    for other, block in re.findall(r"^```blood ?(\S*)\n(.*?)^```", text, re.M | re.S):
        if not quoted(block, (ROOT / other).read_text() if other else source):
            out.append(f"{path.name}: not in {other or program[1]}:\n{block}")
    shown = re.findall(r"^```text\n(.*?)^```", text, re.M | re.S)
    if shown:
        name = re.search(r"^namespace (\S+)", source, re.M)[1]
        run = subprocess.run(["blood", "run", f"{name}.main"], cwd=ROOT, capture_output=True, text=True, timeout=120)
        if run.returncode != 0 or run.stdout != shown[0]:
            out.append(f"{path.name}: {name} prints (exit code {run.returncode})\n{run.stdout}{run.stderr}")
    elif not program[1].endswith("_tests.blood"):
        out.append(f"{path.name}: shows no output")
    return out


lessons = sorted((DOCS / "tutorial").glob("*.md"))
with ThreadPoolExecutor(2) as pool:
    for found in pool.map(lesson, lessons):
        errors += found

reference = (DOCS / "reference.md").read_text()
public = 0
for path in ROOT.glob("[!.]*.blood"):
    for name in re.findall(r"^pub (?:fn|struct|enum) ([\w.]+)", path.read_text(), re.M):
        public += 1
        if not re.search(rf"\b{re.escape(name)}\b", reference):
            errors.append(f"reference.md: {name} is missing")

for path in [ROOT / "README.md", *DOCS.rglob("*.md")]:
    for link in re.findall(r"\]\(([^)#\s]+)", path.read_text()):
        if "://" not in link and not (path.parent / link).exists():
            errors.append(f"{path.relative_to(ROOT)}: no file {link}")

print("\n".join(errors) or f"ok: {len(lessons)} lessons, {public} public names")
sys.exit(bool(errors))
