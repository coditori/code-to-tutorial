#!/usr/bin/env python3
"""Scan a repository without a model (standard library only).

    python3 scan.py <repo root> [--dir tutorial] [--graph graphify-out/graph.json] [--days 30]

Prints a summary and, when the tutorial folder exists, writes <dir>/scan.json.
With a map.json in the folder it also measures each part: its files, how often
it changed, and (with a graphify graph) which other parts its code calls or
imports, set against the map's own "needs".

Only files git tracks are counted. Nothing git ignores is opened. A code graph
shows calls and imports; it cannot show one part reading what another wrote to
a database or asking it over HTTP, so "the map names and the code does not
show" is a list to look at, not a list of mistakes.
"""

from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
import sys
from pathlib import Path

LANGUAGES = {
    ".py": "Python", ".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript",
    ".mjs": "JavaScript", ".cjs": "JavaScript", ".astro": "Astro", ".vue": "Vue", ".svelte": "Svelte",
    ".java": "Java", ".kt": "Kotlin", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".php": "PHP",
    ".cs": "C#", ".c": "C", ".h": "C", ".cpp": "C++", ".hpp": "C++", ".swift": "Swift", ".scala": "Scala",
    ".sql": "SQL", ".sh": "Shell", ".css": "CSS", ".scss": "CSS", ".html": "HTML",
}
MEDIA = {".png", ".jpg", ".jpeg", ".webp", ".gif", ".svg", ".ico", ".pdf", ".glb", ".usdz", ".mp4", ".woff", ".woff2", ".ttf"}
LOCKS = {"uv.lock", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock", "go.sum"}
DECISION = re.compile(r"(^|/)(adr|ADR|decisions?|rfcs?)([-_/]|$)|(^|/)ADR[_-]", re.I)
STARTS = ("Dockerfile", "compose.yaml", "compose.yml", "docker-compose.yml", "Makefile", "Procfile",
          "package.json", "pyproject.toml", "pom.xml", "build.gradle", "go.mod", "Cargo.toml")
CODE_EDGES = {"calls", "imports", "imports_from", "uses", "inherits", "references", "indirect_call"}
TEST_FILE = re.compile(r"(^|/)(tests?|e2e|__tests__|fixtures)/|\.(test|spec)\.[a-z]+$|(^|/)test_[^/]*\.py$|(^|/)conftest\.py$")


def git(root: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=False)
    return done.stdout if done.returncode == 0 else ""


def part_of(path: str, parts: list[dict]) -> str | None:
    best, length = None, -1
    for part in parts:
        for prefix in part.get("paths", []):
            hit = path.startswith(prefix) if prefix.endswith("/") else path == prefix
            if hit and len(prefix) > length:
                best, length = part["id"], len(prefix)
    return best


def scan(root: Path, folder: Path, graph_path: Path | None, days: int) -> dict:
    files = [f for f in git(root, "ls-files", "-z").split("\0") if f]
    languages: collections.Counter[str] = collections.Counter()
    media = locks = 0
    for name in files:
        suffix = Path(name).suffix.lower()
        if Path(name).name in LOCKS:
            locks += 1
        elif suffix in MEDIA:
            media += 1
        elif suffix in LANGUAGES:
            languages[LANGUAGES[suffix]] += 1
    markdown = [f for f in files if f.lower().endswith((".md", ".mdx", ".rst", ".adoc"))]
    decisions = [f for f in markdown if DECISION.search(f)]
    agent_docs = [f for f in files if Path(f).name in ("CLAUDE.md", "AGENTS.md", "copilot-instructions.md", "GEMINI.md")]
    starts = [f for f in files if Path(f).name in STARTS or f.startswith(".github/workflows/")]

    changed: collections.Counter[str] = collections.Counter()
    commits = 0
    for line in git(root, "log", f"--since={days} days ago", "--name-only", "--format=@%h").splitlines():
        if line.startswith("@"):
            commits += 1
        elif line:
            changed[line] += 1
    top = collections.Counter()
    for name, count in changed.items():
        top[name.split("/")[0] + ("/" if "/" in name else "")] += count

    head = git(root, "log", "-1", "--format=%h|%ad|%s", "--date=short").strip().split("|", 2)
    behind = git(root, "rev-list", "--count", "HEAD..@{u}").strip()
    result = {
        "commit": head[0] if head else "", "date": head[1] if len(head) > 1 else "",
        "behind_upstream": int(behind) if behind.isdigit() else None,
        "files": len(files), "media_files": media, "lock_files": locks,
        "languages": dict(languages.most_common()),
        "docs": {"markdown": len(markdown), "decision_records": sorted(decisions), "agent_instructions": agent_docs,
                 "readme": [f for f in files if Path(f).name.lower().startswith("readme") and "/" not in f]},
        "starts_through": sorted(starts)[:40],
        "history": {"days": days, "commits": commits, "changes_by_top_folder": dict(top.most_common(12))},
    }

    map_file = folder / "map.json"
    if map_file.exists():
        parts = json.loads(map_file.read_text(encoding="utf-8")).get("parts", [])
        per = {p["id"]: {"files": 0, "changes": 0, "docs_naming_it": 0} for p in parts}
        unmapped: collections.Counter[str] = collections.Counter()
        for name in files:
            owner = part_of(name, parts)
            if owner:
                per[owner]["files"] += 1
                per[owner]["changes"] += changed.get(name, 0)
            elif Path(name).suffix.lower() in LANGUAGES:
                unmapped["/".join(name.split("/")[:3])] += 1
        result["parts"] = per
        result["code_outside_the_map"] = dict(unmapped.most_common(15))
        if graph_path and graph_path.exists():
            graph = json.loads(graph_path.read_text(encoding="utf-8"))
            where = {n["id"]: part_of(n.get("source_file") or "", parts) for n in graph.get("nodes", [])}
            edges: collections.Counter[tuple[str, str]] = collections.Counter()
            for edge in graph.get("links") or graph.get("edges") or []:
                if edge.get("relation") not in CODE_EDGES or TEST_FILE.search(edge.get("source_file") or ""):
                    continue  # a test uses everything: its links say nothing about how the parts depend
                a, b = where.get(edge.get("source")), where.get(edge.get("target"))
                if a and b and a != b:
                    edges[(a, b)] += 1
            used_by: collections.Counter[str] = collections.Counter()
            for (a, b), count in edges.items():
                used_by[b] += count
            for part_id in per:
                per[part_id]["used_by_other_parts"] = used_by.get(part_id, 0)
            needs = {p["id"]: set(p.get("needs", [])) for p in parts}
            result["graph"] = {
                "built_at_commit": graph.get("built_at_commit", "")[:8],
                "edges_between_parts": [{"from": a, "to": b, "count": c} for (a, b), c in edges.most_common(60)],
                "in_code_not_in_map": sorted(f"{a} -> {b} ({c})" for (a, b), c in edges.items()
                                             if c >= 3 and b not in needs[a] and a not in needs[b]),
                "in_map_not_in_code": sorted(f"{a} -> {b}" for a in needs for b in needs[a]
                                             if not edges.get((a, b)) and not edges.get((b, a))),
            }
    return result


def summary(root: Path, result: dict) -> str:
    languages = ", ".join(f"{count} {name}" for name, count in list(result["languages"].items())[:5])
    docs = result["docs"]
    lines = [
        f"{root.name}: {result['files']:,} files in git, {result['media_files']:,} of them pictures or other media.",
        f"Code: {languages}.",
        f"Docs: {len(docs['readme'])} README, {', '.join(docs['agent_instructions']) or 'no agent instructions'}, "
        f"{len(docs['decision_records'])} decision records, {docs['markdown']} text documents in all.",
        f"Last {result['history']['days']} days: {result['history']['commits']} commits. "
        f"Checked out: {result['commit']} of {result['date']}"
        + (f", {result['behind_upstream']} commits behind its upstream." if result["behind_upstream"] else "."),
    ]
    if "parts" in result:
        ranked = sorted(result["parts"].items(), key=lambda kv: -kv[1]["changes"])[:5]
        lines.append("Parts that changed most: " + ", ".join(f"{k} ({v['changes']})" for k, v in ranked) + ".")
    if "graph" in result:
        lines.append(f"Graph of {result['graph']['built_at_commit']}: "
                     f"{len(result['graph']['in_code_not_in_map'])} links between parts the map does not name, "
                     f"{len(result['graph']['in_map_not_in_code'])} the map names and the code does not show.")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("root", type=Path)
    parser.add_argument("--dir", default="tutorial")
    parser.add_argument("--graph", default="graphify-out/graph.json")
    parser.add_argument("--days", type=int, default=30)
    args = parser.parse_args()
    root = args.root.resolve()
    folder = root / args.dir
    result = scan(root, folder, root / args.graph if args.graph else None, args.days)
    print(summary(root, result))
    if folder.is_dir():
        (folder / "scan.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Written: {folder / 'scan.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
