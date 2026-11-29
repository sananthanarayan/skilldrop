#!/usr/bin/env python3
"""Consistency lint for skilldrop. No deps, no network. Run from the repo root:

    python3 validate.py            # exit 0 = clean, 1 = failures
    python3 validate.py --quiet    # failures only, no warnings

Checks (FAIL):
  - folder name == SKILL.md frontmatter `name` == manifest.json `name`
  - manifest has all required fields (name, version, description, entrypoint,
    deps, env, related, tags, model)
  - manifest `model.tier` == model-routing.json tier, both directions
  - a skill with scripts/ declares `permissions` (RFC-0039)
  - manifest `related`: every entry is a real skill folder, and every sibling
    skill referenced in SKILL.md (backticked) appears in `related` — and vice versa
  - every skill ships evals/evals.json and evals/eval_queries.json, and they have the
    right shape: evals.json has >=1 eval with prompt + assertions; eval_queries.json
    has both should_trigger true and false rows
  - manifest description == SKILL.md frontmatter description (whitespace-normalized)
  - packs/: every skill and loop sits in exactly one pack folder (RFC-0033, RFC-0034),
    each pack has a valid pack.json, and catalogue.json lists every pack; `requires` is real and one level deep;
    every journey step names a skill the pack's install delivers;
    a pack ships every skill its loops run
  - manifest hooks (optional): each entry's event is in the RFC-0006 vocabulary,
    its action is a real skill folder, and it carries a description
  - README.md skill counts match the number of skills on disk (prose drifts; the
    generated catalogue site cannot, so only the hand-written numbers need checking)
  - agents/<name>.md: filename == frontmatter `name`, and `description` is present
  - every `<name>` subagent a SKILL.md delegates to is a real file in agents/
  - (RFC-0015) every in-skill path a SKILL.md names (scripts/, references/,
    ${CLAUDE_SKILL_DIR}/…) resolves to a real file; long-form material
    (reference.md, references/, lenses/, rubrics/) is linked from SKILL.md; and
    prose markdown links across skills/agents/docs/root docs don't dangle
    (fenced blocks + {template} lines + placeholder targets are skipped)
  - (RFC-0026) every skill belongs to at least one `outcomes` entry in catalogue.json,
    and every outcome entry names a real skill folder
  - (RFC-0046) a skill in catalogue.json `retired` has no folder, and no current file
    names it (CHANGELOG.md and docs/ keep the history)
  - (RFC-0016) every SKILL.md has a `## Quality bar` and `## Anti-patterns`
    section (golden rule 7); a skill with scripts/ cites both the
    ${CLAUDE_SKILL_DIR}/ and plain scripts/ forms; and a heavy-tier judgment
    skill ships an examples/ input→output oracle

Warnings (non-fatal):
  - SKILL.md over ~500 lines (golden rule 3)
  - agents/<name>.md missing the recommended `tools` or `model` frontmatter
"""
import glob
import json
import os
import re
import subprocess
import sys

import catalog           # where skills, loops and packs live (RFC-0034)
import build_marketplace  # .claude-plugin/ drift check (RFC-0014)
import build_loops        # docs/loops/*.mmd + README drift check (RFC-0028)
import build_llms         # llms.txt drift check (RFC-0030)
import build_pack_guides  # guides/{how-to,reference}/packs/ drift check

ROOT = os.path.dirname(os.path.abspath(__file__))
AGENTS = os.path.join(ROOT, "agents")
# RFC-0034: skills and loops live in their pack — packs/<pack>/{skills,loops}/<name>/.
SKILL_PATH = catalog.skills()
LOOP_PATH = catalog.loops()
HANDOFF_FIELDS = ("to", "when", "purpose", "fallback")  # RFC-0028, closed
HOOK_EVENTS = {"session-start", "pre-commit-review", "on-demand"}  # RFC-0006; kept in sync with bin/skilldrop.js

# RFC-0015 — the doc↔reality checks: a SKILL.md's in-repo paths must resolve, its long-form
# material must be linked, and prose markdown links must not dangle. Fenced code blocks,
# {placeholder}/… template text, and lines carrying a {…} template token are skipped so the
# repo's own scaffold examples don't false-fail (the exact false positives a naive scan hits).
INSKILL_REF = re.compile(r"(?<![\w/])((?:scripts|references|templates|lenses|rubrics|assets|examples)/[\w./-]+)")
CLAUDE_DIR_REF = re.compile(r"\$\{CLAUDE_SKILL_DIR\}/([\w./-]+)")
MD_LINK = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
FENCE = re.compile(r"^```.*?^```", re.M | re.S)
# File names GitHub's dependency graph (and so Dependabot) reads as a project's dependencies.
DEPENDENCY_FILE = re.compile(
    r"^(package\.json|package-lock\.json|npm-shrinkwrap\.json|yarn\.lock|pnpm-lock\.yaml|bun\.lockb?"
    r"|[^/]*requirements[^/]*\.txt|pyproject\.toml|setup\.py|setup\.cfg|Pipfile|Pipfile\.lock|poetry\.lock|uv\.lock"
    r"|go\.mod|go\.sum|Cargo\.toml|Cargo\.lock|Gemfile|Gemfile\.lock|[^/]*\.gemspec|pom\.xml|build\.gradle(\.kts)?"
    r"|gradle\.lockfile|composer\.json|composer\.lock|[^/]*\.csproj|packages\.config|packages\.lock\.json"
    r"|pubspec\.(yaml|lock)|mix\.(exs|lock)|Package\.(swift|resolved)|environment\.ya?ml|action\.ya?ml)$")
MATERIAL = ("reference.md", "references/*.md", "lenses/*.md", "rubrics/*.md")  # AGENTS.md: link these from SKILL.md
LINK_DOCS = ("README.md", "AGENTS.md", "CLAUDE.md", "CONTRIBUTING.md", "SECURITY.md",
             "MODEL-ROUTING.md", "ARCHITECTURE.md")


CONTRACTS = os.path.join(ROOT, "contracts")
_schema_cache = {}


def schema(name):
    if name not in _schema_cache:
        with open(os.path.join(CONTRACTS, name), encoding="utf-8") as fh:
            _schema_cache[name] = json.load(fh)
    return _schema_cache[name]


_JSON_TYPES = {"object": dict, "array": list, "string": str, "boolean": bool,
               "integer": int, "number": (int, float)}


def check_schema(obj, sch, path="") -> list:
    """The subset of JSON Schema the contracts in contracts/ actually use.

    Deliberately not a full implementation and deliberately not `jsonschema`: a zero-runtime-
    dependency install is skilldrop's most valuable property, and the contracts are small and
    regular. If a contract ever needs a keyword this does not support, teach this function —
    do not add a dependency."""
    errs, at = [], path or "<root>"

    if "type" in sch:
        want = sch["type"]
        py = _JSON_TYPES.get(want)
        # bool is a subclass of int in Python; JSON Schema treats them as distinct.
        ok = isinstance(obj, py) and not (want in ("integer", "number") and isinstance(obj, bool))
        if not ok:
            return [f"{at}: expected {want}, got {type(obj).__name__}"]
    if "const" in sch and obj != sch["const"]:
        errs.append(f"{at}: must be {sch['const']!r}, got {obj!r}")
    if "enum" in sch and obj not in sch["enum"]:
        errs.append(f"{at}: must be one of {sch['enum']}, got {obj!r}")
    if isinstance(obj, str) and "pattern" in sch and not re.search(sch["pattern"], obj):
        errs.append(f"{at}: {obj!r} does not match {sch['pattern']}")

    if isinstance(obj, dict):
        props = sch.get("properties", {})
        for k in sch.get("required", []):
            if k not in obj:
                errs.append(f"{at}: missing required key `{k}`")
        addl = sch.get("additionalProperties", True)
        for k, v in obj.items():
            if k in props:
                errs += check_schema(v, props[k], f"{path}.{k}" if path else k)
            elif addl is False:
                errs.append(f"{at}: unknown key `{k}` — this contract is closed")
            elif isinstance(addl, dict):
                errs += check_schema(v, addl, f"{path}.{k}" if path else k)

    if isinstance(obj, list):
        if "minItems" in sch and len(obj) < sch["minItems"]:
            errs.append(f"{at}: needs at least {sch['minItems']} item(s), has {len(obj)}")
        if "items" in sch:
            for i, v in enumerate(obj):
                errs += check_schema(v, sch["items"], f"{path}[{i}]")

    if isinstance(obj, (int, float)) and not isinstance(obj, bool):
        if "minimum" in sch and obj < sch["minimum"]:
            errs.append(f"{at}: {obj} is below minimum {sch['minimum']}")
        if "maximum" in sch and obj > sch["maximum"]:
            errs.append(f"{at}: {obj} is above maximum {sch['maximum']}")
    return errs


def strip_fences(text):
    return FENCE.sub("", text)


def is_placeholder(target):
    return "..." in target or any(c in target for c in "{}<>")

failures, warnings = [], []


def fail(skill, msg):
    failures.append(f"{skill}: {msg}")


def warn(skill, msg):
    warnings.append(f"{skill}: {msg}")


SUBAGENT_REF = re.compile(r"`([a-z0-9][a-z0-9-]*)`\s+subagent")


def check_guides():
    """RFC-0029 — guides/ is Diátaxis by frontmatter `kind`, not by directory. The contract is
    what forces each page to declare which of the four jobs it is doing; a page that cannot
    pick one is doing two and should be split. Every guide must also be reachable from the
    index, or it is a file nobody finds."""
    gdir = os.path.join(ROOT, "guides")
    if not os.path.isdir(gdir):
        return
    index = os.path.join(gdir, "README.md")
    index_txt = open(index, encoding="utf-8").read() if os.path.exists(index) else ""
    if not index_txt:
        fail("guides", "no guides/README.md — the index is how a guide gets found")
    for g in sorted(glob.glob(os.path.join(gdir, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(g, ROOT).replace(os.sep, "/")
        if os.path.basename(g) == "README.md":
            continue
        fm = frontmatter(open(g, encoding="utf-8").read())
        fields = dict(re.findall(r"^([a-z-]+):\s*(.+?)\s*$", fm, re.M))
        for e in check_schema(fields, schema("guide.schema.json")):
            fail(rel, f"frontmatter {e}")
        if os.path.relpath(g, gdir).replace(os.sep, "/") not in index_txt:
            fail(rel, "not linked from guides/README.md — an unindexed guide is unfindable")
        # The page standard (RFC-0044, AGENTS.md § Writing a guide). Generated pack guides
        # (packs/ and skills/) take their words from SKILL.md and pack.json, which have their own voice rules.
        if os.path.basename(os.path.dirname(g)) not in ("packs", "skills"):
            check_guide_page(rel, open(g, encoding="utf-8").read(), fields)


# Words that pad or hedge a sentence without changing what it says. A guide that needs one of
# these as a word, rather than as filler, can name it in backticks.
FILLER = re.compile(r"\b(leverag\w*|robust\w*|seamless\w*|cutting-edge|best-in-class|world-class|"
                    r"next-generation|utili[sz]\w*|simply|effortless\w*|generally|"
                    r"you might want to|in most cases)\b", re.I)


# A how-to past this is doing a reference page's job too (AGENTS.md § Writing a guide).
HOWTO_WORDS = 400


def check_guide_page(rel, text, fields):
    """RFC-0044. A title that is the page's one H1, headings that name the task rather than a step
    number, no filler, and a how-to that opens with what the reader can do."""
    body = text.split("\n---", 1)[1] if text.startswith("---") else text
    prose = re.sub(r"```.*?```", "", body, flags=re.S)
    prose_lines = [re.sub(r"`[^`]*`", "", ln) for ln in prose.splitlines()]
    h1 = next((ln[2:].strip() for ln in prose_lines if ln.startswith("# ")), None)
    if h1 != fields.get("title"):
        fail(rel, f"frontmatter title {fields.get('title')!r} is not the page's H1 {h1!r} — keep them identical")
    for n, ln in enumerate(prose_lines, 1):
        if re.match(r"^#{1,6}\s+Step\s+\d", ln):
            fail(rel, f"heading {ln.strip()!r} — name the task in a verb phrase, not a step number")
        m = FILLER.search(ln)
        if m and not ln.lstrip().startswith("#"):
            fail(rel, f"{m.group(0)!r} is filler — say the specific thing, or drop the word")
    if fields.get("kind") == "how-to":
        words = len(re.sub(r"^#.*$", "", prose, flags=re.M).split())
        if words > HOWTO_WORDS:
            fail(rel, f"{words} words of prose — a how-to stays under {HOWTO_WORDS}; move flags, edge cases "
                      f"and detail to a reference page")
    if fields.get("kind") == "how-to" and h1 is not None:
        after = prose.split("# " + h1, 1)[1].lstrip("\n")
        first = after.splitlines()[0] if after else ""
        if not first or first[0] in "#-|>*0123456789<!":
            fail(rel, "a how-to opens with one sentence on what the reader can do, before any heading or list")


def check_agents(skill_dirs):
    """agents/ is the repo's second primitive and had no enforced invariants at all.
    The link a skill declares to a subagent is real — feature-implement-loop delegates
    to `devils-advocate` — so a rename that misses one silently breaks the delegation."""
    if not os.path.isdir(AGENTS):
        return set()
    names = set()
    for f in sorted(os.listdir(AGENTS)):
        if not f.endswith(".md") or f == "README.md":
            continue
        stem = f[:-3]
        names.add(stem)
        fm = frontmatter(open(os.path.join(AGENTS, f), encoding="utf-8").read())
        fields = dict(re.findall(r"^([a-z-]+):\s*(.+?)\s*$", fm, re.M))
        for e in check_schema(fields, schema("agent.schema.json")):
            fail(f"agents/{f}", f"frontmatter {e}")
        if fields.get("name") != stem:
            fail(f"agents/{f}", f"frontmatter name '{fields.get('name')}' != filename '{stem}'")
        if not fields.get("description"):
            fail(f"agents/{f}", "missing `description` — it is what routes a delegation here")
        for k in ("tools", "model"):
            if k not in fields:
                warn(f"agents/{f}", f"no `{k}` in frontmatter (recommended)")

    for d in skill_dirs:
        sp = os.path.join(SKILL_PATH[d], "SKILL.md")
        if not os.path.exists(sp):
            continue
        for ref in set(SUBAGENT_REF.findall(open(sp, encoding="utf-8").read())):
            if ref not in names:
                fail(d, f"SKILL.md delegates to the `{ref}` subagent, but agents/{ref}.md does not exist")
    return names



STAGE_TYPES = {"generate", "verify", "gate"}
GATE_KINDS = {"mechanical", "review", "human"}
GATE_ID = re.compile(r"^G[0-9]+(\.[0-9]+)?$")


def check_text_encoding():
    """RFC-0056: every text file a repo or skill script opens names its encoding. Without one,
    Python on Windows reads with the locale's code page (cp1252), and the first em-dash in a
    SKILL.md stops the script there, though it runs fine on macOS and Linux. Found by the Windows
    CI job; checked here so it can't come back. A file this Python can't parse (newer syntax) is
    skipped, not failed: CI parses it on a newer interpreter."""
    import ast
    files = glob.glob(os.path.join(ROOT, "*.py")) + glob.glob(os.path.join(ROOT, "packs", "**", "*.py"), recursive=True)
    for f in sorted(files):
        rel = os.path.relpath(f, ROOT).replace(os.sep, "/")
        if "/evals/files/" in rel or "/examples/inputs/" in rel:
            continue
        try:
            tree = ast.parse(open(f, encoding="utf-8").read())
        except SyntaxError:
            continue
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            fn = node.func
            is_open = isinstance(fn, ast.Name) and fn.id == "open"
            is_path = isinstance(fn, ast.Attribute) and fn.attr in ("read_text", "write_text")
            if not (is_open or is_path) or any(k.arg in ("encoding", None) for k in node.keywords):
                continue
            if is_open:
                mode = node.args[1] if len(node.args) >= 2 else next((k.value for k in node.keywords if k.arg == "mode"), None)
                if mode is not None and not isinstance(mode, ast.Constant):
                    continue
                if mode is not None and "b" in str(mode.value):
                    continue
            fail(rel, f"line {node.lineno}: {'open()' if is_open else fn.attr + '()'} reads or writes text without "
                      f'encoding="utf-8"; on Windows that is cp1252, which fails on the first non-ASCII character')


def check_loops(dir_set):
    """RFC-0028 — loops/ is the third primitive. A loop sequences skills; it never contains one.
    These checks exist because a loop that names a renamed skill, or a gate that can only say
    yes, is worse than no loop at all: it looks like governance and enforces nothing."""
    if not LOOP_PATH:
        return set()
    terminals = json.load(open(os.path.join(ROOT, "contracts", "terminals.json"), encoding="utf-8"))
    vclass = {v: m["class"] for v, m in terminals["verdicts"].items()}
    names, seen_gates = set(), {}

    for d in sorted(LOOP_PATH):
        names.add(d)
        p = LOOP_PATH[d]
        where = catalog.rel(p)
        if d in dir_set:
            fail(where, "a skill folder already has this name — a loop installs into the "
                        "same namespace (LOOP.md projects to SKILL.md), so the two collide")
        try:
            spec = json.load(open(os.path.join(p, "loop.json"), encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            fail(where, f"loop.json unreadable: {e}")
            continue
        md_path = os.path.join(p, "LOOP.md")
        if not os.path.exists(md_path):
            fail(where, "no LOOP.md — it is the entrypoint an agent reads")
            continue
        md = open(md_path, encoding="utf-8").read()
        fm = dict(re.findall(r"^(name|description):\s*(.+?)\s*$", frontmatter(md), re.M))

        for e in check_schema(spec, schema("loop.schema.json")):
            fail(where, f"loop.json {e}")
        # Same name triple-match skills are held to: folder == loop.json == frontmatter.
        if spec.get("name") != d or fm.get("name") != d:
            fail(where, f"name triple mismatch: folder '{d}', loop.json '{spec.get('name')}', "
                        f"LOOP.md '{fm.get('name')}'")
        if spec.get("entrypoint") != "LOOP.md":
            fail(where, "entrypoint must be 'LOOP.md'")
        if spec.get("kind") not in {"loop", "wrapper"}:
            fail(where, f"kind must be 'loop' or 'wrapper', got {spec.get('kind')!r}")
        cap = spec.get("cap", 3)
        if not isinstance(cap, int) or not 1 <= cap <= 10:
            fail(where, f"cap must be an int 1..10, got {cap!r}")
        if " ".join(str(spec.get("description", "")).split()) != " ".join(fm.get("description", "").split()):
            fail(where, "loop.json description and LOOP.md frontmatter description differ")
        # RFC-0030 — loops get the same eval discipline skills have. The shape is checked
        # here; the assertions are executed by reading them during the manual test pass.
        ev = os.path.join(p, "evals", "evals.json")
        if os.path.exists(ev):
            try:
                doc = json.load(open(ev, encoding="utf-8"))
            except json.JSONDecodeError as e:
                fail(where, f"evals/evals.json is not valid JSON: {e}")
            else:
                if doc.get("loop_name") != d:
                    fail(where, f"evals.json loop_name '{doc.get('loop_name')}' != folder '{d}'")
                cases = doc.get("evals") or []
                if not cases:
                    fail(where, "evals.json has no eval cases")
                for c in cases:
                    if not c.get("prompt") or not c.get("assertions"):
                        fail(where, f"eval '{c.get('id', '?')}' needs a prompt and assertions")
        eq = os.path.join(p, "evals", "eval_queries.json")
        if os.path.exists(eq):
            try:
                rows = json.load(open(eq, encoding="utf-8"))
            except json.JSONDecodeError as e:
                fail(where, f"evals/eval_queries.json is not valid JSON: {e}")
            else:
                trig = {bool(r.get("should_trigger")) for r in rows if isinstance(r, dict)}
                if trig != {True, False}:
                    fail(where, "eval_queries.json needs both should_trigger true AND false rows "
                                "— the false rows are what draw the boundary against a sibling loop")

        for section in ("## Quality bar", "## Anti-patterns"):
            if not re.search(rf"^{re.escape(section)}", md, re.M):
                fail(where, f"LOOP.md has no `{section}` section — a loop without one is a diagram")
        # RFC-0083: gate ids, verdict words and run-log talk in a loop's reply were the commonest
        # reason a loop lost to its own skills (RFC-0074), so every LOOP.md says what the reply says.
        if not re.search(r"^## What the reply says", md, re.M):
            fail(where, "LOOP.md has no `## What the reply says` section (RFC-0083): the reply leads with what "
                        "was asked for in plain words, with no gate id, verdict word, stage or skill name, "
                        "and no mention of the run log")
        if not re.search(r"^## Run log \(opt-in\)", md, re.M) or "SKILLDROP_LOOP_LOG" not in md:
            fail(where, "LOOP.md has no `## Run log (opt-in)` section — every loop logs its gate verdicts the same way, so `skilldrop loop-stats` can read them")
        if len(md.splitlines()) > 500:
            warn(where, f"LOOP.md is {len(md.splitlines())} lines — spill into reference material")

        stages = spec.get("stages") or []
        if not stages:
            fail(where, "no stages — a loop with no stages sequences nothing")
        stage_ids = []
        for i, st in enumerate(stages):
            sw = f"{where} stage[{i}]"
            sid = st.get("id")
            if sid in stage_ids:
                fail(sw, f"duplicate stage id '{sid}'")
            stage_ids.append(sid)
            if st.get("type") not in STAGE_TYPES:
                fail(sw, f"type must be one of {sorted(STAGE_TYPES)}, got {st.get('type')!r}")
            for s in st.get("skills", []):
                if s == "*":
                    if spec.get("kind") != "wrapper":
                        fail(sw, "`*` (any generator) is legal only in a wrapper")
                elif s not in dir_set:
                    fail(sw, f"names skill '{s}', which is not a skills/ folder")
            g = st.get("gate")
            if not g:
                continue
            gw = f"{where} gate {g.get('id', '?')}"
            gid = g.get("id", "")
            if not GATE_ID.match(str(gid)):
                fail(gw, f"gate id '{gid}' must match G<n>[.<n>] — a gate is a place people point at")
            elif gid in seen_gates:
                fail(gw, f"gate id '{gid}' already used by {seen_gates[gid]} — gate ids are repo-unique")
            else:
                seen_gates[gid] = where
            if g.get("kind") not in GATE_KINDS:
                fail(gw, f"kind must be one of {sorted(GATE_KINDS)}, got {g.get('kind')!r}")
            if g.get("kind") == "mechanical":
                sc = g.get("script")
                if not sc:
                    fail(gw, "a mechanical gate needs a `script` — otherwise nothing mechanical decides")
                elif not os.path.exists(os.path.join(ROOT, sc)):
                    fail(gw, f"script '{sc}' does not exist")
            elif g.get("script"):
                fail(gw, f"`script` is only for a mechanical gate, not a {g.get('kind')} one")
            vs = g.get("verdicts") or []
            unknown = [v for v in vs if v not in vclass]
            if unknown:
                fail(gw, f"verdict(s) {unknown} are not in contracts/terminals.json — "
                         f"a new gate may not invent a new word for an existing outcome")
            known = [v for v in vs if v in vclass]
            if known and not any(vclass[v] == "pass" for v in known):
                fail(gw, "no pass-class verdict — this gate can never be satisfied")
            if known and not any(vclass[v] != "pass" for v in known):
                fail(gw, "only pass-class verdicts — a gate that can only succeed is not a gate")
            if "BLOCKED" not in vs:
                fail(gw, "cannot emit BLOCKED — every gate must be able to say its input is missing")
            rt = g.get("revise_to")
            if rt is not None and rt not in stage_ids[:-1] + [stage_ids[-1]][:0] + stage_ids[:i]:
                if rt not in stage_ids[:i]:
                    fail(gw, f"revise_to '{rt}' is not an earlier stage in this loop")
    return names

def frontmatter(md_text):
    parts = md_text.split("---")
    return parts[1] if len(parts) >= 3 else ""


def main():
    routing = json.load(open(os.path.join(ROOT, "model-routing.json"), encoding="utf-8"))["skills"]
    loop_dirs = set(LOOP_PATH)
    skill_dirs = sorted(SKILL_PATH)
    dir_set = set(skill_dirs)

    for d in skill_dirs:
        p = SKILL_PATH[d]
        try:
            manifest = json.load(open(os.path.join(p, "manifest.json"), encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as e:
            fail(d, f"manifest.json unreadable: {e}")
            continue
        try:
            md = open(os.path.join(p, "SKILL.md"), encoding="utf-8").read()
        except OSError:
            fail(d, "SKILL.md missing")
            continue

        fm = frontmatter(md)
        m_name = re.search(r"^name:\s*(\S+)", fm, re.M)
        if not m_name or not (d == manifest.get("name") == m_name.group(1)):
            fail(d, f"name triple mismatch: folder={d} manifest={manifest.get('name')} "
                    f"frontmatter={m_name.group(1) if m_name else None}")

        for e in check_schema(manifest, schema("skill.schema.json")):
            fail(d, f"manifest.json {e}")

        tier = manifest.get("model", {}).get("tier")
        if d not in routing:
            fail(d, "no entry in model-routing.json")
        elif tier != routing[d].get("tier"):
            fail(d, f"tier mismatch: manifest={tier} routing={routing[d].get('tier')}")

        refs = {r for r in re.findall(r"`([a-z][a-z0-9-]+)`", md) if r in dir_set and r != d}
        related = manifest.get("related")
        if isinstance(related, list):
            rel_set = set(related)
            for r in rel_set - dir_set:
                fail(d, f"related entry '{r}' is not a skill folder")
            for r in sorted(refs - rel_set):
                fail(d, f"SKILL.md references `{r}` but manifest related omits it")
            for r in sorted(rel_set & dir_set - refs):
                fail(d, f"manifest related lists '{r}' but SKILL.md never references it")
        elif related is not None:
            fail(d, "related must be a flat list of skill names")

        # RFC-0028 — `handoff` is the DIRECTED companion to `related` (which is undirected and
        # not a DAG). `fallback` is the load-bearing field: it makes AGENTS.md's "sibling
        # hand-offs are advisory" rule machine-readable instead of prose an agent may ignore.
        handoff = manifest.get("handoff")
        if handoff is not None:
            rel_set = set(related) if isinstance(related, list) else set()
            if not isinstance(handoff, list):
                fail(d, "handoff must be a list of {to, when, purpose, fallback} objects")
            else:
                seen_to = set()
                for i, h in enumerate(handoff):
                    hw = f"{d} handoff[{i}]"
                    if not isinstance(h, dict):
                        fail(hw, "must be an object")
                        continue
                    for k in HANDOFF_FIELDS:
                        if not str(h.get(k, "")).strip():
                            fail(hw, f"missing `{k}` — a hand-off without it is untestable "
                                     f"prose, and `fallback` is what lets a missing target "
                                     f"degrade instead of dead-ending")
                    for k in h:
                        if k not in HANDOFF_FIELDS:
                            fail(hw, f"unknown key `{k}` — the hand-off contract is closed")
                    to = h.get("to")
                    if to == d:
                        fail(hw, "hands off to itself")
                    elif to in seen_to:
                        fail(hw, f"duplicate hand-off to '{to}'")
                    elif to not in dir_set:
                        fail(hw, f"hands off to '{to}', which is not a skill folder")
                    elif to not in rel_set:
                        fail(hw, f"hands off to '{to}' but `related` omits it — the directed "
                                 f"edge must not drift from the enforced undirected one")
                    seen_to.add(to)

        for h in manifest.get("hooks", []) or []:
            if not isinstance(h, dict):
                fail(d, "each hooks entry must be an object with event/action/description")
                continue
            if h.get("event") not in HOOK_EVENTS:
                fail(d, f"hook event {h.get('event')!r} not in {sorted(HOOK_EVENTS)}")
            if h.get("action") not in dir_set:
                fail(d, f"hook action {h.get('action')!r} is not a skill folder")
            if not h.get("description"):
                fail(d, f"hook for event {h.get('event')!r} needs a description")

        # RFC-0039: a skill that ships code says what that code may do. `skilldrop validate`
        # (the CLI) then checks the scripts against the declaration.
        if os.path.isdir(os.path.join(p, "scripts")) and "permissions" not in manifest:
            fail(d, "ships scripts/ but manifest.json has no `permissions` (network, commands, files) — "
                    "declare what the scripts do (RFC-0039)")

        evals_path = os.path.join(p, "evals", "evals.json")
        queries_path = os.path.join(p, "evals", "eval_queries.json")
        # Every skill has had both files since 0.13.8, so presence is now enforced, not just shape.
        for need in (evals_path, queries_path):
            if not os.path.exists(need):
                fail(d, f"no evals/{os.path.basename(need)} — every skill ships acceptance evals and "
                        f"trigger queries (`skilldrop new-skill` scaffolds both)")
        if os.path.exists(evals_path):
            try:
                ev = json.load(open(evals_path, encoding="utf-8"))
                if ev.get("skill_name") != d:
                    fail(d, f"evals.json skill_name={ev.get('skill_name')} != {d}")
                if not ev.get("evals") or any(not e.get("prompt") or not e.get("assertions") for e in ev["evals"]):
                    fail(d, "evals.json needs >=1 eval, each with prompt + assertions")
            except json.JSONDecodeError as e:
                fail(d, f"evals.json invalid JSON: {e}")
        if os.path.exists(queries_path):
            try:
                qs = json.load(open(queries_path, encoding="utf-8"))
                flags = {q.get("should_trigger") for q in qs}
                if flags != {True, False}:
                    fail(d, "eval_queries.json needs both should_trigger true and false rows")
            except json.JSONDecodeError as e:
                fail(d, f"eval_queries.json invalid JSON: {e}")

        n_lines = md.count("\n") + 1
        if n_lines > 500:
            warn(d, f"SKILL.md is {n_lines} lines (golden rule: ~500 max)")

        m_desc = re.search(r"^description:\s*(.+?)(?=^\w+:|\Z)", fm, re.M | re.S)
        if m_desc and " ".join(m_desc.group(1).split()) != " ".join(manifest.get("description", "").split()):
            fail(d, "manifest description differs from SKILL.md frontmatter description")

        # RFC-0015: every in-skill path a SKILL.md names must resolve (fenced examples skipped),
        # so a `scripts/`, `references/`, or `${CLAUDE_SKILL_DIR}/` reference can't drift dead.
        body = strip_fences(md)
        refs = {(r, r) for r in INSKILL_REF.findall(body)}
        refs |= {("${CLAUDE_SKILL_DIR}/" + r, r) for r in CLAUDE_DIR_REF.findall(body)}
        for shown, rel in refs:
            rel = rel.split("#")[0].rstrip(".,)`")
            if is_placeholder(rel):
                continue
            if not os.path.exists(os.path.join(p, rel)):
                fail(d, f"SKILL.md references '{shown}' but {rel} does not exist in the skill")

        # RFC-0015: long-form material must be linked from SKILL.md (AGENTS.md golden rule) —
        # an orphaned reference.md/lens/rubric is invisible to a reader and drifts unnoticed.
        for g in MATERIAL:
            for sup in glob.glob(os.path.join(p, g)):
                rel = os.path.relpath(sup, p).replace(os.sep, "/")
                if os.path.basename(sup) not in md and rel not in md:
                    fail(d, f"{rel} exists but SKILL.md never links it (reference it, or remove it)")

        # RFC-0016: golden rule 7 — a skill ships a Quality bar + Anti-patterns section, or it's a
        # description, not a generator. (AGENTS.md claimed this was enforced; now it actually is.)
        for heading in ("Quality bar", "Anti-patterns"):
            if not re.search(rf"^##\s+{heading}", md, re.M):
                fail(d, f"SKILL.md missing a '## {heading}' section (golden rule 7)")
        # RFC-0016: a skill with scripts/ must reach them from Claude Code AND other IDEs.
        if glob.glob(os.path.join(p, "scripts", "*")):
            if "${CLAUDE_SKILL_DIR}/scripts" not in md or not re.search(r"(?<!DIR\}/)\bscripts/", md):
                fail(d, "has scripts/ but SKILL.md must cite both ${CLAUDE_SKILL_DIR}/scripts/ and a plain scripts/ path")
        # RFC-0016: heavy-tier (adversarial/weighted-judgment) skills ship a behavioral oracle —
        # an examples/ input→output that shows what a passing output looks like.
        if tier == "heavy" and not glob.glob(os.path.join(p, "examples", "*")):
            fail(d, "heavy-tier judgment skill needs an examples/ input→output oracle (RFC-0016)")

    for r in sorted(set(routing) - dir_set):
        if r in loop_dirs:
            fail("model-routing.json", f"'{r}' is a loop, not a skill — loops sequence skills "
                                       f"and make no model call of their own, so they carry no tier")
        else:
            fail("model-routing.json", f"entry '{r}' has no skill folder")

    # RFC-0034: membership is the folder a skill or loop sits in, so "every skill is in a pack"
    # holds by construction. What can still go wrong: a leftover flat folder, a pack folder with
    # no pack.json, catalogue.json's pack order drifting from the folders, a bad pack.json.
    for legacy in ("skills", "loops"):
        if os.path.isdir(os.path.join(ROOT, legacy)):
            fail(legacy + "/", f"flat {legacy}/ is gone (RFC-0034) — move each one into packs/<pack>/{legacy}/")
    for d in sorted(os.listdir(catalog.PACKS_DIR)) if os.path.isdir(catalog.PACKS_DIR) else []:
        if os.path.isdir(os.path.join(catalog.PACKS_DIR, d)) and not os.path.isfile(os.path.join(catalog.PACKS_DIR, d, "pack.json")):
            fail(f"packs/{d}", "pack folder has no pack.json")
    index_doc = catalog.index()
    # RFC-0050: the example policy satisfies the contract (the CLI's validate checks it too)
    try:
        for e in check_schema(json.load(open(os.path.join(ROOT, "contracts", "policy.example.json"), encoding="utf-8")), schema("policy.schema.json")):
            fail("contracts/policy.example.json", e)
    except (OSError, ValueError) as e:
        fail("contracts/policy.example.json", f"unreadable: {e}")
    for e in check_schema(index_doc, schema("catalogue.schema.json")):
        fail("catalogue.json", e)
    on_disk = set(catalog._children(catalog.PACKS_DIR, "pack.json"))
    listed = index_doc.get("packs", [])
    for pn in sorted(on_disk - set(listed)):
        fail("catalogue.json", f"pack '{pn}' is missing from `packs` — that list is the display order")
    for pn in listed:
        if pn not in on_disk:
            fail("catalogue.json", f"`packs` lists '{pn}', which has no packs/{pn}/pack.json")
    for pn in sorted(on_disk):
        for e in check_schema(catalog.pack_meta(pn), schema("pack.schema.json")):
            fail(f"packs/{pn}/pack.json", e)
    packs = catalog.packs()
    homes = {"skill": catalog.skill_homes(), "loop": catalog.loop_homes()}

    # RFC-0033: one home per skill and per loop — the shape a physical packs/<name>/ layout
    # needs. Shared skills live in a required pack (core), and `requires` is one level deep.
    for kind in ("skill", "loop"):
        for x, hs in sorted(homes[kind].items()):
            if len(hs) > 1:
                fail("packs/", f"{kind} '{x}' has a folder in {len(hs)} packs ({', '.join(hs)}) — give it one home, or move it to core (RFC-0033)")
    for pname, pack in packs.items():
        for r in pack.get("requires", []):
            if r == pname:
                fail(f"packs/{pname}/pack.json", f"pack '{pname}' requires itself")
            elif r not in packs:
                fail(f"packs/{pname}/pack.json", f"pack '{pname}' requires '{r}', which is not a pack")
            elif packs[r].get("requires"):
                fail(f"packs/{pname}/pack.json", f"pack '{pname}' requires '{r}', which itself requires — keep requires one level deep (RFC-0033)")
        # RFC-0032: the first-value check must name something this pack actually installs,
        # or the "how to tell it worked" line points the reader at a skill they don't have.
        fv = pack.get("first-value")
        if fv:
            reach_names = set(pack.get("skills", [])) | set(pack.get("loops", []))
            for r in pack.get("requires", []):
                reach_names |= set(packs.get(r, {}).get("skills", [])) | set(packs.get(r, {}).get("loops", []))
            if not any(re.search(rf"(?<![\w-]){re.escape(n)}(?![\w-])", fv.get("verification", "")) for n in reach_names):
                fail(f"packs/{pname}/pack.json", f"pack '{pname}' first-value verification names none of its skills or loops — say which one produces the result (RFC-0032)")
        # A pack ships every skill its loops run, so a pack install never hands over a loop
        # whose stages degrade for lack of a skill the same command could have installed.
        reach = set(pack.get("skills", []))
        for r in pack.get("requires", []):
            reach |= set(packs.get(r, {}).get("skills", []))
        for lp in pack.get("loops", []):
            lj = os.path.join(LOOP_PATH.get(lp, ""), "loop.json")
            if not os.path.isfile(lj):
                continue
            for st in json.load(open(lj, encoding="utf-8")).get("stages", []):
                for sk in st.get("skills", []):
                    if sk != "*" and sk not in reach:
                        fail(f"packs/{pname}/pack.json", f"pack '{pname}' ships loop '{lp}', whose '{st.get('id')}' stage runs '{sk}' — not in the pack or what it requires (RFC-0033)")
        # The walkthrough page tells a reader "run this skill next" — so it must be one the pack's
        # own install command delivers.
        for i, step in enumerate((pack.get("journey") or {}).get("steps", []), 1):
            if step.get("skill") not in reach:
                fail(f"packs/{pname}/pack.json", f"journey step {i} runs '{step.get('skill')}', which `install --pack {pname}` doesn't install")

    # RFC-0026: outcomes are the site's second browse axis. Same two-way check as packs, so a
    # new skill can't quietly become unreachable from the outcome chips.
    outcomes = index_doc.get("outcomes", {})
    if not outcomes:
        fail("catalogue.json", "no `outcomes` block — the site's outcome axis is generated from it (RFC-0026)")
    outcomed = set()
    for oname, outcome in outcomes.items():
        if not outcome.get("description"):
            fail("catalogue.json", f"outcome '{oname}' needs a description — it is the chip's tooltip")
        for s in outcome.get("skills", []):
            if s not in dir_set:
                fail("catalogue.json", f"outcome '{oname}' lists '{s}', which is not a skill folder")
            outcomed.add(s)
    for s in sorted(dir_set - outcomed):
        fail("catalogue.json", f"skill '{s}' belongs to no outcome — add it to one in catalogue.json (RFC-0026)")

    # RFC-0046: a retired skill leaves a record and no folder, and nothing current may still
    # name it — a hand-off or "use X instead" pointing at a skill that is gone is a dead end.
    # History keeps the name: CHANGELOG.md, docs/ (RFCs, benchmark data) and catalogue.json.
    retired = index_doc.get("retired", {})
    loop_retired = {r for r, rec in retired.items() if rec.get("kind") == "loop"}
    for r in sorted(loop_retired):
        if r in LOOP_PATH:
            fail("catalogue.json", f"loop '{r}' is retired but its loop folder still exists — delete the folder or the record")
    for r, rec in retired.items():
        if r in loop_retired:
            continue
        if r in dir_set:
            fail("catalogue.json", f"'{r}' is retired but its skill folder still exists — delete the folder or the record")
        if rec.get("instead") and rec["instead"] not in dir_set:
            fail("catalogue.json", f"retired '{r}' points `instead` at '{rec['instead']}', which is not a skill folder")
    if retired:
        # A retired loop's name can be an ordinary word ("adopt") or another thing's name (the
        # `apply` stage, `terraform apply`), so it counts only where it reads as the loop.
        # A retired skill whose name is also an ordinary phrase ("release-notes" is a file name, a
        # subagent's name and half of "release-notes-from-prs") counts only where it reads as the
        # skill: in backticks, after "Run" or "use", before "skill", or as a skills/ folder.
        ordinary = {r for r in retired if r not in loop_retired and retired[r].get("ordinary_phrase")}
        skill_names = [r for r in retired if r not in loop_retired and r not in ordinary]
        pats = []
        for r in sorted(ordinary):
            e = re.escape(r)
            pats.append(r"(?:`(" + e + r")`|(?:[Rr]un|[Uu]se) (" + e + r")(?![\w-])|(?<![\w-])(" + e + r") skill\b|skills/(" + e + r")(?![\w-]))")
        if skill_names:
            pats.append(r"(?<![\w-])(" + "|".join(map(re.escape, skill_names)) + r")(?![\w-])")
        for r in sorted(loop_retired):
            e = re.escape(r)
            # only where it reads as the loop: "the `x` loop", "loop `x`", --loop ... x, loops/x
            pats.append(r"(?:`(" + e + r")` loop|loop `(" + e + r")`|--loop[^\n`]*?(?<![\w-])(" + e + r")(?![\w-])|loops/(" + e + r")(?![\w-]))")
        name_re = re.compile("|".join(pats))
        current = [p for p in glob.glob(os.path.join(ROOT, "**", "*"), recursive=True)
                   if os.path.isfile(p) and p.endswith((".md", ".json", ".txt", ".py", ".js", ".yml"))]
        history = ("CHANGELOG.md", "catalogue.json", "docs" + os.sep, "node_modules" + os.sep,
                   "build" + os.sep, "bench-results" + os.sep, ".context" + os.sep, ".git" + os.sep)
        for p in current:
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(history) or rel in ("validate.py", "bin" + os.sep + "skilldrop.js"):
                continue
            try:
                text = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            found = {g for m in name_re.findall(text) for g in ((m,) if isinstance(m, str) else m) if g}
            for m in sorted(found):
                fail(rel, f"names '{m}', which was retired in {retired[m]['in']} (RFC-0046) — remove the reference")

    # profiles.json: each named profile is an install recipe. Validate that every pack,
    # agent, and loop it names actually exists — a profile referencing a deleted pack is
    # worse than no profile because it silently installs less than it claims.
    profiles_path = os.path.join(ROOT, "profiles.json")
    if os.path.exists(profiles_path):
        try:
            profiles_doc = json.load(open(profiles_path, encoding="utf-8"))
        except json.JSONDecodeError as e:
            fail("profiles.json", f"not valid JSON: {e}")
        else:
            for pname, profile in profiles_doc.get("profiles", {}).items():
                for pk in profile.get("packs", []):
                    if pk not in packs:
                        fail("profiles.json", f"profile '{pname}' lists pack '{pk}', which is not a pack in packs/")
                for ag in profile.get("agents", []):
                    if not os.path.exists(os.path.join(AGENTS, ag + ".md")):
                        fail("profiles.json", f"profile '{pname}' lists agent '{ag}', which is not in agents/")
                for lp in profile.get("loops", []):
                    if lp not in loop_dirs:
                        fail("profiles.json", f"profile '{pname}' lists loop '{lp}', which is not in loops/")

    # The npm package is the bundled catalog: whatever the CLI reads from its own root has to
    # ship in package.json `files`, or `npx skilldrop-cli` works from a clone and breaks from
    # the registry. profiles.json was missing until 0.13.4, so --profile failed only for npx users.
    shipped = set(json.load(open(os.path.join(ROOT, "package.json"), encoding="utf-8")).get("files", []))
    for needed in ("bin/", "packs/", "agents/", "contracts/", "catalogue.json", "profiles.json", "model-routing.json"):
        if needed not in shipped:
            fail("package.json", f"`files` must include {needed!r} — the bundled CLI reads it at runtime")

    # The Claude Code plugin marketplace (RFC-0014) is generated from package.json;
    # a committed file drifting from that generator fails here so it can't ship stale.
    for rel in build_marketplace.stale():
        fail(".claude-plugin", f"{rel} is stale — run `python3 build_marketplace.py`")

    # RFC-0028, one-declared-producer: docs/loops/*.mmd and the README's mermaid blocks are
    # both generated from loop.json. Hand-editing either is the drift this check exists to stop.
    if build_loops.stale():
        for rel in build_loops.stale():
            fail("docs/loops", f"{rel} is stale — run `python3 build_loops.py`")

    # RFC-0030: llms.txt indexes the catalogue for a model. A stale index is worse than none,
    # because a model trusts it — so it is generated and drift-checked like everything else.
    for rel in build_llms.stale():
        fail("llms.txt", f"{rel} is stale — run `python3 build_llms.py`")
    for rel in build_pack_guides.stale():
        fail("guides/packs", f"{rel} is stale — run `python3 build_pack_guides.py`")

    agent_names = check_agents(skill_dirs)
    check_guides()
    check_text_encoding()
    loop_names = check_loops(dir_set)

    # The site regenerates its counts from the manifests; README prose does not.
    # This is the only place a skill count can go stale unnoticed (RFC-0011).
    # RFC-0011/site: the OG share image hard-codes its headline counts (it is a rendered raster,
    # not generated at build time), so it is the one place a stale number can ship unnoticed.
    og = os.path.join(ROOT, "assets", "og.svg")
    if os.path.exists(og):
        og_txt = open(og, encoding="utf-8").read()
        n_agents = len([f for f in os.listdir(AGENTS) if f.endswith(".md") and f != "README.md"]) \
            if os.path.isdir(AGENTS) else 0
        n_packs = len(catalog.pack_names())
        for claim, actual in ((r"(\d+) skills", len(skill_dirs)),
                              (r"(\d+) (?:role )?packs", n_packs),
                              (r"(\d+) reviewer subagents", n_agents),
                              (r"(\d+) retired", len(index_doc.get("retired", {})))):
            m = re.search(claim, re.sub(r"<[^>]+>", "", og_txt))
            if m and int(m.group(1)) != actual:
                fail("assets/og.svg", f"says '{m.group(0)}' but {actual} are on disk "
                                      f"— update the SVG and re-render: rsvg-convert -w 1200 -h 630 "
                                      f"assets/og.svg -o assets/og.png")

    readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
    # Prose only. The guard is about headline claims ("57 portable AI-agent skills"); a fenced
    # block legitimately carries per-pack counts ("# 17 skills" beside a pack install command),
    # and flagging those would force the docs to avoid the plainest way to write them.
    for n in set(re.findall(r"\b(\d{2})\s+(?:portable |)(?:AI-agent |)skills\b",
                            strip_fences(readme))):
        if int(n) != len(skill_dirs):
            fail("README.md", f"says '{n} skills' but {len(skill_dirs)} are on disk")

    # A matching count is not coverage. The count guard can pass while skills, packs or agents
    # have no documentation at all — it checks the number, not the thing the number describes.
    # RFC-0035: the README is a router now. It names every pack; the per-skill, per-loop and
    # per-agent coverage it used to carry lives in the guide or file that documents each kind.
    def _doc(rel):
        p = os.path.join(ROOT, *rel.split("/"))
        return open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    skill_ref, loop_ref, agent_ref = (_doc("guides/reference/skill-catalogue.md"),
                                      _doc("guides/reference/loops.md"), _doc("agents/README.md"))
    for d in sorted(skill_dirs):
        if f"skills/{d}/SKILL.md" not in skill_ref:
            fail("guides/reference/skill-catalogue.md", f"no row for skill '{d}' — the catalogue documents what it ships")
    for p in sorted(catalog.pack_names()):
        if f"`{p}`" not in readme:
            fail("README.md", f"pack '{p}' ships but the README's role list does not name it")
    for a in sorted(agent_names):
        if f"{a}.md" not in agent_ref:
            fail("agents/README.md", f"agent '{a}' ships but is not documented in agents/README.md")
    for lp in sorted(loop_names):
        if f"loops/{lp}/LOOP.md" not in loop_ref:
            fail("guides/reference/loops.md", f"loop '{lp}' ships but is not documented in the loop reference")

    # RFC-0015: prose markdown links across skills, agents, docs, and the root convention files
    # must resolve — fenced blocks, {template} lines, and placeholder targets are skipped.
    md_files = set(glob.glob(os.path.join(catalog.PACKS_DIR, "*", "skills", "**", "*.md"), recursive=True))
    md_files |= set(glob.glob(os.path.join(AGENTS, "*.md")))
    md_files |= set(glob.glob(os.path.join(catalog.PACKS_DIR, "*", "loops", "**", "*.md"), recursive=True))
    md_files |= set(glob.glob(os.path.join(ROOT, "guides", "**", "*.md"), recursive=True))
    md_files |= set(glob.glob(os.path.join(ROOT, "docs", "**", "*.md"), recursive=True))
    md_files |= {os.path.join(ROOT, f) for f in LINK_DOCS if os.path.exists(os.path.join(ROOT, f))}
    for mf in sorted(md_files):
        # Eval fixtures and example inputs are material a skill is tested on: a broken image or
        # link in one is often the thing the eval plants for the skill to catch, so it isn't ours.
        relmf = os.path.relpath(mf, ROOT).replace(os.sep, "/")
        if "/evals/files/" in relmf or "/examples/inputs/" in relmf:
            continue
        d0 = os.path.dirname(mf)
        for line in strip_fences(open(mf, encoding="utf-8").read()).splitlines():
            if "{" in line or "}" in line:  # a template/placeholder line — not a real link
                continue
            for target in MD_LINK.findall(line):
                if target.startswith(("http", "#", "mailto:", "//")) or is_placeholder(target):
                    continue
                t = target.split("#")[0].strip()
                if t and not os.path.exists(os.path.normpath(os.path.join(d0, t))):
                    fail("links", f"{os.path.relpath(mf, ROOT)}: dangling link -> {target}")

    # The npm package's supply chain. Zero dependencies is what makes `npm audit` and an npm
    # Dependabot unnecessary; the day one is added, both become necessary, so adding one must
    # bring a lockfile and the npm ecosystem in .github/dependabot.yml with it. And the package
    # runs no code at install: an install-time lifecycle script would run on every user's
    # machine during `npm install`, against SECURITY.md's "install copies files".
    pkg = json.load(open(os.path.join(ROOT, "package.json"), encoding="utf-8"))
    deps = [k for k in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies",
                        "bundleDependencies", "bundledDependencies") if pkg.get(k)]
    if deps:
        tracked = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split())
        if not ({"package-lock.json", "npm-shrinkwrap.json"} & tracked):
            fail("package.json", f"declares {', '.join(deps)} but no lockfile is committed: run `npm install --package-lock-only` "
                                 "and commit package-lock.json, so versions are pinned and `npm audit` has something to check")
        dependabot = open(os.path.join(ROOT, ".github", "dependabot.yml"), encoding="utf-8").read()
        if not re.search(r"package-ecosystem:\s*[\"']?npm[\"']?\s*$", dependabot, re.M):
            fail("package.json", f"declares {', '.join(deps)}, but .github/dependabot.yml has no npm ecosystem: add one, and drop "
                                 "the 'zero dependencies' note there and in SECURITY.md")
    for hook in ("preinstall", "install", "postinstall", "prepare", "preprepare", "postprepare"):
        if (pkg.get("scripts") or {}).get(hook):
            fail("package.json", f"scripts.{hook} would run on every user's machine during `npm install` — the package "
                                 "must run no code at install (SECURITY.md)")

    # RFC-0060: every skill script has unit tests. A skill's scripts are tested in
    # tests/test_<skill>.py, which must name each script it covers, so a new script can't land
    # untested and a renamed one can't leave its tests pointing at nothing.
    for name in skill_dirs:
        scripts = sorted(os.path.basename(f) for f in glob.glob(os.path.join(SKILL_PATH[name], "scripts", "*.py")))
        if not scripts:
            continue
        tfile = os.path.join(ROOT, "tests", f"test_{name.replace('-', '_')}.py")
        if not os.path.exists(tfile):
            fail("tests", f"{name} has scripts ({', '.join(scripts)}) but no tests/test_{name.replace('-', '_')}.py")
            continue
        ttext = open(tfile, encoding="utf-8").read()
        for sc in scripts:
            if sc not in ttext:
                fail("tests", f"tests/test_{name.replace('-', '_')}.py doesn't test {name}/scripts/{sc}")

    # A fixture's dependency files (a fake project's package.json, go.mod, CI workflow) are kept
    # as <name>.fixture. Under their real names GitHub's dependency graph reads them as this
    # repo's, and every old pin a scenario needs becomes a security alert and a Dependabot PR
    # against code nothing installs or runs. run_bench.py restores the name in the workspace.
    for rel in subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines():
        if re.search(r"/(evals/files|examples/inputs)/", rel) and (
                DEPENDENCY_FILE.match(rel.rsplit("/", 1)[-1]) or re.search(r"/(\.|dot\.)github/workflows/[^/]+\.ya?ml$", rel)):
            fail("fixtures", f"{rel}: a dependency file in a fixture must be named {rel.rsplit('/', 1)[-1]}.fixture "
                             "(git mv it); run_bench.py gives it its real name in the run's workspace")

    # RFC-0082: a description other installers can read. agentbundle's metadata reader takes a
    # brace in an unquoted frontmatter value for a nested mapping and refuses the skill.
    for d, p in sorted(SKILL_PATH.items()):
        fm = dict(re.findall(r"^(name|description):\s*(.+?)\s*$", frontmatter(open(os.path.join(p, "SKILL.md"), encoding="utf-8").read()), re.M))
        if re.search(r"[{}]", fm.get("description", "")):
            fail(catalog.rel(p), "description has a { or }: agentbundle (agent-ready-repo) reads it as a nested value and "
                                 "refuses the skill; say it in words")

    # RFC-0082: nothing in a skill folder is hidden. agentbundle (agent-ready-repo) refuses a skill
    # whose folder holds a dotfile, so one fixture's .github would make the whole pack uninstallable
    # there. A fixture or example input that needs a dot is stored as dot.<name>; run_bench.py
    # restores the real name in the run's workspace.
    for rel in subprocess.run(["git", "ls-files", "packs"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines():
        if "/skills/" in rel:
            inside = rel.split("/skills/", 1)[1].split("/")[1:]
            hidden = [p for p in inside if p.startswith(".")]
            if hidden:
                fail("fixtures", f"{rel}: '{hidden[0]}' is hidden; store it as 'dot.{hidden[0][1:]}' (git mv it). "
                                 "Other installers refuse a skill folder with a hidden entry; run_bench.py restores the dot")
            if len(inside) > 1 and inside[-1] == "SKILL.md":
                fail("fixtures", f"{rel}: a SKILL.md below a skill's own reads as a nested skill to other installers; "
                                 "store it as SKILL.md.fixture (git mv it); run_bench.py restores the name")

    # A fixture's Dockerfile pins its base images by digest. OpenSSF Scorecard reads every file
    # with "dockerfile" in its name, whatever the suffix, so renaming can't hide one the way
    # .fixture hides a manifest (RFC-0058). The digest keeps the scenario's image and tag, and
    # nothing builds it, so it can't go stale in a way that matters.
    for rel in subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines():
        if re.search(r"/(evals/files|examples/inputs)/", rel) and "dockerfile" in rel.rsplit("/", 1)[-1].lower():
            stages = set()
            for n, line in enumerate(open(os.path.join(ROOT, rel), encoding="utf-8").read().splitlines(), 1):
                m = re.match(r"\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", line, re.I)
                if not m:
                    continue
                image, alias = m.group(1), m.group(2)
                if image.lower() != "scratch" and image.lower() not in stages and "@sha256:" not in image:
                    fail("fixtures", f"{rel}:{n}: FROM {image} isn't pinned by digest; write it as "
                                     f"{image}@sha256:<digest> (Scorecard reads every Dockerfile, fixtures too)")
                if alias:
                    stages.add(alias.lower())

    # Every skill shows how it was measured: in the last full run (docs/benchmarks/latest.json) or,
    # admitted since, in docs/benchmarks/admissions.json. A skill in neither would show no numbers.
    bench_p = os.path.join(ROOT, "docs", "benchmarks", "latest.json")
    adm_p = os.path.join(ROOT, "docs", "benchmarks", "admissions.json")
    if os.path.exists(bench_p):
        full = {r["skill"] for r in json.load(open(bench_p, encoding="utf-8")).get("skills", [])}
        adm = {r["skill"] for r in json.load(open(adm_p, encoding="utf-8"))["skills"]} if os.path.exists(adm_p) else set()
        for name in sorted(set(SKILL_PATH) - full - adm):
            fail("benchmarks", f"{name} has no measurement: add its admission result to docs/benchmarks/admissions.json")
        for name in sorted(adm - set(SKILL_PATH)):
            fail("benchmarks", f"docs/benchmarks/admissions.json lists {name}, which isn't a skill")
        for name in sorted(adm & full):
            fail("benchmarks", f"{name} is in the full run now; remove it from docs/benchmarks/admissions.json")

    # RFC-0049: the maintainers' own identity (read from this machine, never committed) stays
    # out of the tree; matches are reported by kind, never printed
    import privacy
    pats = privacy.matcher(privacy.terms())
    for rel in subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.splitlines():
        if rel.lower().endswith(privacy.SKIP_EXT):
            continue
        try:
            text = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        except (OSError, UnicodeDecodeError):
            continue
        for line, kind in privacy.scan_text(text, pats, allow_names=privacy.attribution(rel))[:3]:
            fail("privacy", f"{rel}:{line} contains your {kind} — see SECURITY.md, Keeping your identity out")

    quiet = "--quiet" in sys.argv
    if warnings and not quiet:
        print(f"-- {len(warnings)} warning(s) --")
        for w in warnings:
            print("  WARN", w)
    if failures:
        print(f"-- {len(failures)} FAILURE(s) --")
        for f in failures:
            print("  FAIL", f)
        sys.exit(1)
    print(f"OK: {len(skill_dirs)} skills + {len(loop_names)} loops + {len(agent_names)} agents validated"
          + ("" if quiet else f", {len(warnings)} warning(s)"))


if __name__ == "__main__":
    main()
