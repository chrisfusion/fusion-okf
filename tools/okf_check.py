#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Validate, index and drift-check the fusion-platform OKF bundle.

Commands:
  validate  OKF v0.3 conformance plus the fusion profile (see README.md)
  index     (re)generate every index.md, and the Relations block of plan pages
  drift     list concepts whose repo:// sources changed after generated.at
  check     validate + index --check + drift (CI entry point)
  verify    record a human review (appends a verified event)
"""
from __future__ import annotations

import argparse
import datetime as dt
import re
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import yaml

OKF_VERSION = "0.3"
RESERVED = {"index.md", "log.md"}
PROFILE_REQUIRED = ("type", "title", "description")
STATUS_VALUES = {"draft", "stable", "deprecated"}
# Keys defined by OKF itself; anything else must be an extension key (x-<producer>-<name>).
OKF_KEYS = {"type", "title", "description", "resource", "tags", "sources", "generated", "verified",
            "status", "superseded_by", "stale_after"}
EXT_PREFIX = "x-fusion-"
RESOLUTION_KEY = EXT_PREFIX + "resolution"  # Known Issue only
RESOLUTION_VALUES = {"unresolved", "resolved", "wontfix"}
# Every page says which platform release it describes or plans: current-state pages describe 1.0 today,
# pages for implemented 2.0 features sit next to them. A page valid for both lists both.
RELEASE_KEY = EXT_PREFIX + "release"
RELEASES = ("1.0", "2.0")
ACTOR_RE = re.compile(r"^(human:[\w.@-]+|process:[\w.@-]+|[\w.-]+/[\w.:-]+)$")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
FOOTNOTE_REF_RE = re.compile(r"\[\^([\w-]+)\](?!:)")
REPO_SCHEME = "repo://"
DIRS_FILE = ".okf-dirs.yaml"


# --------------------------------------------------------------------------- model


@dataclass
class Concept:
    path: Path  # absolute
    rel: str  # bundle-relative, posix, with .md
    meta: dict
    body: str


@dataclass
class Report:
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def error(self, where: str, msg: str) -> None:
        self.errors.append(f"ERROR   {where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"WARNING {where}: {msg}")

    def print(self) -> None:
        for line in self.errors + self.warnings:
            print(line)
        print(f"-- {len(self.errors)} error(s), {len(self.warnings)} warning(s)")


# --------------------------------------------------------------------------- parsing


def split_frontmatter(text: str) -> tuple[str | None, str]:
    """Return (frontmatter_yaml, body); frontmatter is None when absent."""
    if not text.startswith("---\n"):
        return None, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return None, text
    return text[4:end], text[end + 5 :]


def load_concepts(bundle: Path, report: Report) -> list[Concept]:
    concepts = []
    for path in sorted(bundle.rglob("*.md")):
        if path.name in RESERVED:
            continue
        rel = path.relative_to(bundle).as_posix()
        raw, body = split_frontmatter(path.read_text(encoding="utf-8"))
        if raw is None:
            report.error(rel, "missing YAML frontmatter")
            continue
        try:
            meta = yaml.safe_load(raw) or {}
        except yaml.YAMLError as exc:
            report.error(rel, f"unparseable frontmatter: {exc}")
            continue
        if not isinstance(meta, dict):
            report.error(rel, "frontmatter is not a mapping")
            continue
        concepts.append(Concept(path, rel, meta, body))
    return concepts


def as_list(value) -> list:
    """OKF allows a bare mapping where a list is expected (verified)."""
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def parse_timestamp(value) -> tuple[dt.datetime | None, str | None]:
    """OKF 0.3 timestamp: date-time with offset, or a date (start of that day in UTC).

    Returns (aware datetime, None) or (None, reason)."""
    if isinstance(value, str):
        try:
            value = (dt.date.fromisoformat(value) if len(value) == 10
                     else dt.datetime.fromisoformat(value.replace("Z", "+00:00")))
        except ValueError:
            return None, "is not an ISO 8601 date-time"
    if isinstance(value, dt.datetime):
        if value.tzinfo is None:
            return None, "is a date-time without offset"
        return value, None
    if isinstance(value, dt.date):
        return dt.datetime.combine(value, dt.time(), dt.timezone.utc), None
    return None, "is not an ISO 8601 date-time"


def to_datetime(value) -> dt.datetime | None:
    return parse_timestamp(value)[0]


def resolve_repo_uri(uri: str, repos_root: Path) -> Path:
    """repo://<repo>/<path>[#anchor] -> <repos_root>/<repo>/<path>"""
    return repos_root / uri[len(REPO_SCHEME) :].split("#", 1)[0]


# --------------------------------------------------------------------------- validate


def validate(bundle: Path, repos_root: Path, report: Report) -> list[Concept]:
    concepts = load_concepts(bundle, report)
    for c in concepts:
        validate_meta(c, bundle, report)
        validate_links(c, bundle, report)
        validate_sources(c, repos_root, report)
    validate_plans(concepts, report)
    validate_reserved(bundle, report)
    return concepts


def check_timestamp(c: Concept, value, where: str, report: Report) -> dt.datetime | None:
    parsed, problem = parse_timestamp(value)
    if problem:
        report.error(c.rel, f"{where} {problem}")
    return parsed


def validate_meta(c: Concept, bundle: Path, report: Report) -> None:
    for key in PROFILE_REQUIRED:
        if not str(c.meta.get(key) or "").strip():
            # type is required by OKF itself, title/description by our profile
            report.error(c.rel, f"missing required field '{key}'")
    for key in c.meta:
        if key not in OKF_KEYS and not str(key).startswith("x-"):
            report.warn(c.rel, f"extension key '{key}' should be named {EXT_PREFIX}<name>")
    if "tags" in c.meta and not isinstance(c.meta["tags"], list):
        report.error(c.rel, "tags must be a YAML list")
    status = c.meta.get("status")
    if status is not None and status not in STATUS_VALUES:
        report.error(c.rel, f"invalid status '{status}'")
    superseded_by = c.meta.get("superseded_by")
    if superseded_by is not None:
        if status != "deprecated":
            report.error(c.rel, "superseded_by is only allowed with status: deprecated")
        elif not resolve_in_bundle(str(superseded_by), c, bundle).is_file():
            report.error(c.rel, f"superseded_by target not found: {superseded_by}")
    validate_release(c, report)
    resolution = c.meta.get(RESOLUTION_KEY)
    if c.meta.get("type") == "Known Issue":
        if resolution not in RESOLUTION_VALUES:
            report.error(c.rel, f"Known Issue needs {RESOLUTION_KEY}: one of {sorted(RESOLUTION_VALUES)}")
    elif resolution is not None:
        report.error(c.rel, f"{RESOLUTION_KEY} is only allowed on Known Issue pages")
    generated_at = None
    generated = c.meta.get("generated")
    if generated is not None:
        if not isinstance(generated, dict) or not generated.get("by"):
            report.error(c.rel, "generated needs at least 'by'")
        else:
            check_actor(c, generated["by"], "generated.by", report)
            if "at" in generated:
                generated_at = check_timestamp(c, generated["at"], "generated.at", report)
    verified_at = []
    for entry in as_list(c.meta.get("verified")):
        if not isinstance(entry, dict) or not entry.get("by") or not entry.get("at"):
            report.error(c.rel, "verified entries need 'by' and 'at'")
            continue
        check_actor(c, entry["by"], "verified.by", report)
        at = check_timestamp(c, entry["at"], "verified.at", report)
        if at:
            verified_at.append(at)
    if verified_at and generated_at and max(verified_at) < generated_at:
        # OKF 0.3 section 5.3: only verifications at or after generated.at count
        report.warn(c.rel, "verification is older than generated.at and no longer counts - re-review, then 'make verify'")
    if c.meta.get("stale_after") not in (None, ""):
        check_timestamp(c, c.meta["stale_after"], "stale_after", report)


def releases_of(c: Concept) -> list[str]:
    return [str(r) for r in as_list(c.meta.get(RELEASE_KEY))]


def validate_release(c: Concept, report: Report) -> None:
    values = as_list(c.meta.get(RELEASE_KEY))
    if not values:
        report.error(c.rel, f"missing {RELEASE_KEY}: one of {list(RELEASES)}, or a list of them")
    for value in values:
        if not isinstance(value, str):
            report.error(c.rel, f"{RELEASE_KEY} values must be quoted strings, e.g. \"1.0\" (got {value!r})")
        elif value not in RELEASES:
            report.error(c.rel, f"unknown release '{value}' - known: {list(RELEASES)}")


def release_label(c: Concept) -> str:
    return "/".join(releases_of(c)) or "?"


def check_actor(c: Concept, actor: str, where: str, report: Report) -> None:
    if not ACTOR_RE.match(str(actor)):
        report.error(c.rel, f"{where} '{actor}' does not follow the actor convention")


def resolve_in_bundle(target: str, c: Concept, bundle: Path) -> Path:
    """OKF 0.3 section 6: '/x' resolves from the bundle root, anything else from the file's directory."""
    clean = target.split("#", 1)[0]
    return (bundle / clean.lstrip("/")) if clean.startswith("/") else (c.path.parent / clean)


def validate_links(c: Concept, bundle: Path, report: Report) -> None:
    for target in LINK_RE.findall(c.body):
        if re.match(r"^[a-z]+://|^mailto:|^#", target):
            continue
        if not resolve_in_bundle(target, c, bundle).exists():
            # OKF: broken links are allowed (not-yet-written knowledge) -> warning only
            report.warn(c.rel, f"link target not found: {target}")


def validate_sources(c: Concept, repos_root: Path, report: Report) -> None:
    ids = set()
    for src in as_list(c.meta.get("sources")):
        if not isinstance(src, dict) or not src.get("resource"):
            report.error(c.rel, "every sources entry needs 'resource'")
            continue
        if src.get("id"):
            ids.add(src["id"])
        res = str(src["resource"])
        if res.startswith(REPO_SCHEME) and not resolve_repo_uri(res, repos_root).exists():
            report.warn(c.rel, f"source not found locally: {res}")
    for ref in sorted(set(FOOTNOTE_REF_RE.findall(c.body)) - ids):
        report.error(c.rel, f"footnote [^{ref}] has no matching sources[].id")


def validate_reserved(bundle: Path, report: Report) -> None:
    for path in bundle.rglob("index.md"):
        rel = path.relative_to(bundle).as_posix()
        raw, _ = split_frontmatter(path.read_text(encoding="utf-8"))
        if raw is not None and path.parent != bundle:
            report.error(rel, "only the bundle-root index.md may carry frontmatter")
    for path in bundle.rglob("log.md"):
        rel = path.relative_to(bundle).as_posix()
        text = path.read_text(encoding="utf-8")
        if text.startswith("---\n"):
            report.error(rel, "log.md must not carry frontmatter (OKF 0.3)")
        for line in text.splitlines():
            if line.startswith("## ") and not re.match(r"^## \d{4}-\d{2}-\d{2}$", line):
                report.error(rel, f"log heading must be '## YYYY-MM-DD': {line}")


# --------------------------------------------------------------------------- plans
# plans/ holds intended changes (initiatives, designs, tasks); everything else describes main.

PLANS_DIR = "plans/"
LIFECYCLE_KEY = EXT_PREFIX + "lifecycle"
CANONICAL_KEY = EXT_PREFIX + "canonical"
LIFECYCLE_VALUES = ("idea", "proposed", "accepted", "in-progress", "done", "rejected", "superseded")
CLOSED = {"done", "rejected", "superseded"}
PLAN_TYPES = {"Initiative", "Design", "Decision", "Change", "Milestone", "Task", "Idea"}
CANONICAL_TYPES = {"Initiative", "Idea"}  # the root page of a plan names where its canonical text lives
PLANNING_WORDS = re.compile(r"\b(planned|proposals?|proposed)\b", re.IGNORECASE)
REL_START = "<!-- okf:relations - generated by 'make index' from the x-fusion-* frontmatter, do not edit -->"
REL_END = "<!-- /okf:relations -->"
REL_BLOCK_RE = re.compile(r"\n*" + re.escape(REL_START) + r".*?" + re.escape(REL_END) + r"\n*", re.DOTALL)


def is_plan(c: Concept) -> bool:
    return c.rel.startswith(PLANS_DIR)


def has_type(name: str) -> Callable[[Concept], bool]:
    return lambda c: c.meta.get("type") == name


@dataclass(frozen=True)
class Relation:
    key: str
    label: str
    many: bool
    target_ok: Callable[[Concept], bool]
    rule: str


RELATIONS = (
    Relation(EXT_PREFIX + "affects", "Affects", True, lambda t: not is_plan(t), "a current-state page outside plans/"),
    Relation(EXT_PREFIX + "resolves", "Resolves", True, has_type("Known Issue"), "a Known Issue page"),
    Relation(EXT_PREFIX + "depends-on", "Depends on", True, is_plan, "a plan page"),
    Relation(EXT_PREFIX + "milestone", "Milestone", False, has_type("Milestone"), "a Milestone page"),
)
PLAN_KEYS = (LIFECYCLE_KEY, CANONICAL_KEY, *(r.key for r in RELATIONS))


def target_of(raw, by_rel: dict[str, Concept]) -> Concept | None:
    """Relation values are bundle-absolute paths (/services/fusion-forge.md)."""
    raw = str(raw)
    return by_rel.get(raw[1:]) if raw.startswith("/") else None


def plan_root(c: Concept, by_rel: dict[str, Concept]) -> Concept:
    """The Initiative a plan page belongs to (plans/<initiative>/...), else the page itself (ideas)."""
    top = "/".join(c.rel.split("/")[:2]) + "/"
    return next((x for x in by_rel.values() if x.rel.startswith(top) and x.rel.count("/") == 2
                 and x.meta.get("type") == "Initiative"), c)


def plan_tasks(root: Concept, by_rel: dict[str, Concept]) -> list[Concept]:
    return [t for t in by_rel.values()
            if t.meta.get("type") == "Task" and t is not root and plan_root(t, by_rel) is root]


def validate_plans(concepts: list[Concept], report: Report) -> None:
    by_rel = {c.rel: c for c in concepts}
    for c in concepts:
        if not is_plan(c):
            for key in PLAN_KEYS:
                if key in c.meta:
                    report.error(c.rel, f"{key} is only allowed under {PLANS_DIR}")
            if c.meta.get("status") != "deprecated":
                check_planning_words(c, report)
            continue
        if c.meta.get("type") not in PLAN_TYPES:
            report.error(c.rel, f"type under {PLANS_DIR} must be one of {sorted(PLAN_TYPES)}")
        lifecycle = c.meta.get(LIFECYCLE_KEY)
        if lifecycle not in LIFECYCLE_VALUES:
            report.error(c.rel, f"{LIFECYCLE_KEY} must be one of {list(LIFECYCLE_VALUES)}")
        validate_canonical(c, report)
        for r in RELATIONS:
            value = c.meta.get(r.key)
            if value is None:
                continue
            if not r.many and isinstance(value, list):
                report.error(c.rel, f"{r.key} takes a single path")
            for raw in as_list(value):
                target = target_of(raw, by_rel)
                if target is None:
                    report.error(c.rel, f"{r.key} target not found (use a bundle-absolute path): {raw}")
                elif not r.target_ok(target):
                    report.error(c.rel, f"{r.key} must point to {r.rule}: {raw}")
        if c.meta.get("type") == "Initiative" and lifecycle == "done":
            still_open = [t.rel for t in plan_tasks(c, by_rel) if t.meta.get(LIFECYCLE_KEY) not in CLOSED]
            if still_open:
                report.warn(c.rel, f"initiative is done but tasks are open: {', '.join(still_open)}")


def validate_canonical(c: Concept, report: Report) -> None:
    canonical = c.meta.get(CANONICAL_KEY)
    if canonical is None:
        if c.meta.get("type") in CANONICAL_TYPES:
            report.error(c.rel, f"{c.meta['type']} needs {CANONICAL_KEY}: okf or repo://<repo>/<path>")
        return
    canonical = str(canonical)
    if canonical == "okf":
        return
    if not canonical.startswith(REPO_SCHEME):
        report.error(c.rel, f"{CANONICAL_KEY} must be 'okf' or a repo:// URI")
    elif canonical not in {str((s or {}).get("resource")) for s in as_list(c.meta.get("sources"))}:
        report.error(c.rel, f"{CANONICAL_KEY} must also be listed in sources, so drift watches it")


def check_planning_words(c: Concept, report: Report) -> None:
    """Current-state pages describe main. A plan is mentioned only as a link into plans/."""
    for line in [str(c.meta.get("description", "")), *c.body.splitlines()]:
        match = PLANNING_WORDS.search(re.sub(r"`[^`]*`", "", line))  # quoted code is not our wording
        if match and "/plans/" not in line:
            report.warn(c.rel, f"planning language ('{match.group(0)}') outside {PLANS_DIR} - "
                               f"move the plan there and link it")
            return


def concept_link(t: Concept) -> str:
    lifecycle = f" ({t.meta[LIFECYCLE_KEY]})" if is_plan(t) and t.meta.get(LIFECYCLE_KEY) else ""
    return f"[{t.meta.get('title')}](/{t.rel}){lifecycle}"


def with_relations(c: Concept, by_rel: dict[str, Concept]) -> str:
    """Plan page text with a regenerated Relations block.

    x-fusion-* keys are not graph edges in OKF, so the block repeats them as body links."""
    items = []
    for r in RELATIONS:
        links = [concept_link(t) for raw in as_list(c.meta.get(r.key)) if (t := target_of(raw, by_rel))]
        if links:
            items.append(f"* **{r.label}:** " + ", ".join(links))
    if c.meta.get("type") == "Milestone":
        members = sorted((x for x in by_rel.values() if x.meta.get(EXT_PREFIX + "milestone") == "/" + c.rel),
                         key=lambda x: x.rel)
        if members:
            items.append("* **In this milestone:** " + ", ".join(concept_link(x) for x in members))
    raw, body = split_frontmatter(c.path.read_text(encoding="utf-8"))
    body = REL_BLOCK_RE.sub("\n", body).rstrip() + "\n"
    if items:
        body += "\n" + "\n".join([REL_START, "## Relations", "", *items, REL_END]) + "\n"
    return f"---\n{raw}\n---\n{body}"


def render_plans_overview(plans: Path, by_rel: dict[str, Concept]) -> list[str]:
    """Extra sections of plans/index.md: initiative progress and planned changes per current-state page."""
    def rel_link(t: Concept) -> str:
        return f"[{t.meta.get('title')}]({Path(t.rel).relative_to(PLANS_DIR).as_posix()})"
    lines = []
    roots = sorted((c for c in by_rel.values() if c.meta.get("type") in CANONICAL_TYPES and is_plan(c)),
                   key=lambda c: (release_label(c), c.meta.get("type") != "Initiative", str(c.meta.get("title")).lower()))
    if roots:
        lines += ["## Plans", "", "| Release | Plan | Type | Lifecycle | Status | Tasks done | Canonical text |",
                  "|---|---|---|---|---|---|---|"]
        for root in roots:
            tasks = plan_tasks(root, by_rel)
            done = sum(t.meta.get(LIFECYCLE_KEY) in CLOSED for t in tasks)
            progress = f"{done}/{len(tasks)}" if tasks else "-"
            lines.append(f"| {release_label(root)} | {rel_link(root)} | {root.meta['type']} | {root.meta.get(LIFECYCLE_KEY)} | "
                         f"{root.meta.get('status', 'stable')} | {progress} | `{root.meta.get(CANONICAL_KEY)}` |")
        lines.append("")
    affected: dict[str, dict[str, Concept]] = {}
    for c in by_rel.values():
        if not is_plan(c):
            continue
        for raw in as_list(c.meta.get(EXT_PREFIX + "affects")):
            if target := target_of(raw, by_rel):
                root = plan_root(c, by_rel)
                affected.setdefault(target.rel, {})[root.rel] = root
    if affected:
        lines += ["## Planned changes by current-state page", ""]
        for rel in sorted(affected):
            roots_here = sorted(affected[rel].values(), key=lambda r: r.rel)
            lines.append(f"* [{by_rel[rel].meta.get('title')}](/{rel}) - " + ", ".join(rel_link(r) for r in roots_here))
        lines.append("")
    return lines


# --------------------------------------------------------------------------- index


def root_frontmatter(bundle: Path, dirs_meta: dict) -> list[str]:
    """Bundle metadata (OKF 0.3 section 8.1). Keys already in the root index.md are kept."""
    root = bundle / "index.md"
    raw = split_frontmatter(root.read_text(encoding="utf-8"))[0] if root.exists() else None
    meta = yaml.safe_load(raw or "") or {}
    meta["okf_version"] = OKF_VERSION
    for key in ("title", "description", "license"):
        if dirs_meta.get(".", {}).get(key):
            meta[key] = dirs_meta["."][key]
    ordered = {k: meta[k] for k in ("okf_version", "title", "description", "license") if k in meta}
    ordered |= {k: v for k, v in meta.items() if k not in ordered}
    dumped = yaml.safe_dump(ordered, sort_keys=False, allow_unicode=True, width=10_000)
    return ["---", *dumped.rstrip().split("\n"), "---", ""]


def dir_meta_of(dirs_meta: dict, rel_dir: str) -> dict:
    """Heading data for a directory; '*/<name>' entries apply to every directory with that name."""
    return dirs_meta.get(rel_dir) or dirs_meta.get("*/" + rel_dir.rsplit("/", 1)[-1]) or {}


def render_indexes(bundle: Path, concepts: list[Concept]) -> dict[Path, str]:
    dirs_meta = yaml.safe_load((bundle / DIRS_FILE).read_text(encoding="utf-8")) or {}
    by_rel = {c.rel: c for c in concepts}
    by_dir: dict[Path, list[Concept]] = {}
    for c in concepts:
        by_dir.setdefault(c.path.parent, []).append(c)
    all_dirs = {bundle} | {p for p in bundle.rglob("*") if p.is_dir()}
    out = {}
    for d in sorted(all_dirs):
        lines = []
        if d == bundle:
            lines += root_frontmatter(bundle, dirs_meta)
        rel_dir = "" if d == bundle else d.relative_to(bundle).as_posix()
        dir_meta = dir_meta_of(dirs_meta, rel_dir or ".")
        lines += [f"# {dir_meta.get('title', rel_dir or 'fusion-platform knowledge bundle')}", ""]
        if dir_meta.get("intro"):
            lines += [dir_meta["intro"].strip(), ""]
        # plan pages keep their file order (t00-, m1-, ...); everything else is sorted by title
        items = sorted(by_dir.get(d, []), key=lambda c: c.path.name if is_plan(c) else str(c.meta.get("title", "")).lower())
        if items:
            lines += ["## Concepts", ""]
            for c in items:
                state = (c.meta.get(RESOLUTION_KEY) or c.meta.get(LIFECYCLE_KEY)
                         or ("deprecated" if c.meta.get("status") == "deprecated" else None))
                marker = f"**{state}** " if state else ""
                lines.append(f"* `{release_label(c)}` {marker}[{c.meta.get('title')}]({c.path.name}) - {c.meta.get('description', '')}")
            lines.append("")
        subdirs = sorted(p for p in d.iterdir() if p.is_dir())
        if subdirs:
            lines += ["## Subdirectories", ""]
            for sub in subdirs:
                key = sub.relative_to(bundle).as_posix()
                desc = dir_meta_of(dirs_meta, key).get("description", "")
                lines.append(f"* [{sub.name}]({sub.name}/index.md) - {desc}")
            lines.append("")
        if rel_dir + "/" == PLANS_DIR:
            lines += render_plans_overview(d, by_rel)
        out[d / "index.md"] = "\n".join(lines).rstrip() + "\n"
    return out


def render_generated(bundle: Path, concepts: list[Concept]) -> dict[Path, str]:
    """Every generated file: index.md files plus the Relations block of plan pages."""
    by_rel = {c.rel: c for c in concepts}
    out = render_indexes(bundle, concepts)
    out |= {c.path: with_relations(c, by_rel) for c in concepts if is_plan(c)}
    return out


def write_generated(bundle: Path, concepts: list[Concept], check_only: bool, report: Report) -> None:
    for path, content in render_generated(bundle, concepts).items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current == content:
            continue
        rel = path.relative_to(bundle).as_posix()
        if check_only:
            report.error(rel, "out of date - run 'make index'")
        else:
            path.write_text(content, encoding="utf-8")
            print(f"wrote {rel}")


# --------------------------------------------------------------------------- drift


def git_last_change(file: Path) -> tuple[dt.datetime | None, bool]:
    """Return (last commit datetime, has_uncommitted_changes) for a file."""
    repo = file.parent
    def git(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True).stdout.strip()
    # Commits marked [okf-skip] (e.g. adding the bundle pointer line) do not count as content changes.
    date = git("log", "-1", "--format=%cI", "--invert-grep", "--grep=\\[okf-skip\\]", "--", file.name)
    dirty = bool(git("status", "--porcelain", "--", file.name))
    return (to_datetime(date) if date else None), dirty


def drift(concepts: list[Concept], repos_root: Path, report: Report) -> None:
    cache: dict[Path, tuple[dt.datetime | None, bool]] = {}
    for c in concepts:
        generated_at = to_datetime((c.meta.get("generated") or {}).get("at"))
        for src in as_list(c.meta.get("sources")):
            res = str((src or {}).get("resource", ""))
            if not res.startswith(REPO_SCHEME):
                continue
            file = resolve_repo_uri(res, repos_root)
            if not file.is_file():
                continue
            if file not in cache:
                cache[file] = git_last_change(file)
            changed, dirty = cache[file]
            if dirty:
                report.warn(c.rel, f"source has uncommitted changes: {res}")
            elif generated_at and changed and changed > generated_at:
                report.warn(c.rel, f"source changed {changed.isoformat()} after generated.at: {res}")


# --------------------------------------------------------------------------- verify


def verify(bundle: Path, pages: list[str], by: str, report: Report) -> None:
    """Record a review: append a verified {by, at} event and move status draft -> stable.

    Earlier events stay as history (OKF 0.3 section 5.3); only the newest one has to be current."""
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    event = f"{{ by: {by}, at: {now} }}"
    for rel in pages:
        path = bundle / rel
        if not path.is_file():
            report.error(rel, "no such page")
            continue
        text = path.read_text(encoding="utf-8")
        head, sep, body = text.partition("\n---\n")
        if not head.startswith("---") or not sep:
            report.error(rel, "no frontmatter")
            continue
        lines = head.split("\n")
        start = next((i for i, l in enumerate(lines) if l.startswith("verified:")), None)
        if start is None:
            at = next((i for i, l in enumerate(lines) if l.startswith("generated:")), len(lines) - 1)
            lines.insert(at + 1, f"verified: {event}")
        else:
            if lines[start].strip() != "verified:":  # bare mapping -> list
                lines[start: start + 1] = ["verified:", "  - " + lines[start].split(":", 1)[1].strip()]
            end = start + 1
            while end < len(lines) and lines[end].startswith("  - "):
                end += 1
            lines.insert(end, f"  - {event}")
        head = "\n".join("status: stable" if l == "status: draft" else l for l in lines)
        path.write_text(head + sep + body, encoding="utf-8")
        print(f"verified {rel}")


# --------------------------------------------------------------------------- main


def main() -> int:
    here = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=["validate", "index", "drift", "check", "verify"])
    parser.add_argument("pages", nargs="*", help="verify: bundle-relative page paths")
    parser.add_argument("--by", default="", help="verify: reviewer, e.g. human:chrisfusion")
    parser.add_argument("--bundle", type=Path, default=here / "bundle")
    parser.add_argument("--repos-root", type=Path, default=here.parent,
                        help="directory holding the sibling fusion-* repos (repo:// root)")
    args = parser.parse_args()

    report = Report()
    concepts = validate(args.bundle, args.repos_root, report)
    if args.command == "index":
        write_generated(args.bundle, concepts, check_only=False, report=report)
    elif args.command == "drift":
        report = Report()  # drift output only
        drift(concepts, args.repos_root, report)
    elif args.command == "verify":
        if not args.pages or not args.by:
            parser.error("verify needs page paths and --by")
        report = Report()
        verify(args.bundle, args.pages, args.by, report)
    elif args.command == "check":
        write_generated(args.bundle, concepts, check_only=True, report=report)
        drift(concepts, args.repos_root, report)
    report.print()
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
