#!/usr/bin/env node
/* cli_smoke.js — run the CLI the way a user does, on whatever OS this is (RFC-0056).

   Every command is a real `node bin/skilldrop.js …` call in a throwaway folder, with HOME and
   USERPROFILE pointed at a throwaway home so nothing touches the machine's own settings. It
   exists for the Windows job in CI: paths, git calls and file permissions are where a CLI
   written on macOS breaks, and only running it there finds out.

     node cli_smoke.js            # every check; exits 1 if any fails
     node cli_smoke.js search     # only the checks whose name contains "search"

   Zero dependencies, like the CLI. Not part of the published package (package.json `files`). */
"use strict";
const fs = require("fs");
const os = require("os");
const path = require("path");
const { execFileSync, spawnSync } = require("child_process");

const ROOT = __dirname;
const CLI = path.join(ROOT, "bin", "skilldrop.js");
const TMP = fs.mkdtempSync(path.join(os.tmpdir(), "skilldrop-smoke-"));
const HOME = path.join(TMP, "home");
fs.mkdirSync(HOME);
const ENV = Object.assign({}, process.env, { HOME, USERPROFILE: HOME, SKILLDROP_POLICY: "", NO_COLOR: "1" });
delete ENV.SKILLDROP_POLICY;

function run(args, { cwd = TMP, ok = true, env = {} } = {}) {
  const r = spawnSync(process.execPath, [CLI, ...args], { cwd, env: Object.assign({}, ENV, env), encoding: "utf8" });
  const out = (r.stdout || "") + (r.stderr || "");
  if (ok && r.status !== 0) throw new Error(`skilldrop ${args.join(" ")} exited ${r.status}:\n${out.slice(-1500)}`);
  if (!ok && r.status === 0) throw new Error(`skilldrop ${args.join(" ")} should have failed:\n${out.slice(-1500)}`);
  return out;
}
const json = (args, opts) => JSON.parse(run(args, opts));
const dir = (name) => { const d = path.join(TMP, name); fs.mkdirSync(d, { recursive: true }); return d; };
const exists = (...p) => fs.existsSync(path.join(...p));
function expect(cond, why) { if (!cond) throw new Error(why); }
function git(cwd, ...a) { return execFileSync("git", a, { cwd, encoding: "utf8", env: ENV }); }
function gitRepo(name) {
  const d = dir(name);
  git(d, "init", "-q");
  git(d, "config", "user.email", "smoke@example.com");
  git(d, "config", "user.name", "smoke");
  return d;
}
const PY = ["python3", "python"].find((p) => spawnSync(p, ["--version"], { encoding: "utf8" }).status === 0);

const checks = [];
const check = (name, fn) => checks.push({ name, fn });

check("version and help", () => {
  expect(/^\d+\.\d+\.\d+/.test(run(["--version"]).trim()), "--version is not a version");
  expect(run(["--help"]).includes("skilldrop install"), "--help has no install line");
});

check("validate the bundled catalogue", () => {
  expect(run(["validate"]).includes("pass the structural check"), "validate did not pass");
});

check("scan skills and agents", () => {
  const r = json(["scan", "--json"]);
  expect(r.scanned > 80 && r.agentsScanned >= 3, `scanned ${r.scanned} skills and ${r.agentsScanned} agents`);
});

check("list and search", () => {
  const l = json(["list", "--json"]);
  expect(l.count > 80, `list found ${l.count} skills`);
  const s = json(["search", "sql", "review", "--json"]);
  expect(s.results[0] && s.results[0].name === "sql-review", `search "sql review" found ${JSON.stringify(s.results[0])}`);
  const a = json(["search", "security", "--kind", "agent", "--json"]);
  expect(a.results.every((x) => x.kind === "agent") && a.results.length, "search --kind agent returned other kinds");
  run(["search"], { ok: false });
});

check("install, diff, update and uninstall a skill with --dest", () => {
  const d = dir("dest-a");
  run(["install", "sql-review", "--dest", d]);
  expect(exists(d, "sql-review", "SKILL.md") && exists(d, "sql-review", "scripts", "sql_lint.py"), "files not copied");
  const ledger = JSON.parse(fs.readFileSync(path.join(d, ".skilldrop.json"), "utf8"));
  const entry = ledger["sql-review"] || (ledger.skills || {})["sql-review"];
  expect(entry, "ledger has no sql-review entry");
  run(["outdated", "--dest", d]);
  const md = path.join(d, "sql-review", "SKILL.md");
  const original = fs.readFileSync(md, "utf8");
  fs.appendFileSync(md, "\nlocal edit\n");
  expect(run(["diff", "sql-review", "--dest", d]).includes("SKILL.md"), "diff did not name the edited file");
  run(["update", "sql-review", "--dest", d]);  // same version upstream: a local edit is kept
  expect(fs.readFileSync(md, "utf8") !== original, "update overwrote a local edit with no new version");
  run(["uninstall", "sql-review", "--yes", "--dest", d]);
  expect(!exists(d, "sql-review"), "uninstall left the folder");
});

check("the one-time star line never reaches a pipe or CI", () => {
  // spawnSync's stdout is a pipe, as in a script or CI, so the line must not print and no
  // marker may be written (the marker is what would stop it showing at a real terminal later).
  const d = dir("dest-star");
  const out = run(["install", "council-review", "--dest", d], { env: { CI: "" } });
  expect(!out.includes("a star helps"), "the star line printed to a pipe");
  expect(!exists(HOME, ".config", "skilldrop", "star-shown"), "a pipe install wrote the star marker");
});

check("install a pack and a loop", () => {
  const d = dir("dest-b");
  run(["install", "--pack", "data-analytics", "--dest", d]);
  expect(exists(d, "dashboard-spec", "SKILL.md") && exists(d, "council-review", "SKILL.md"), "pack or its core skills missing");
  const l = dir("dest-c");
  run(["install", "--loop", "measure", "--dest", l]);
  expect(exists(l, "measure", "SKILL.md") && exists(l, "sql-review", "SKILL.md"), "loop or its stage skills missing");
});

check("project install into a git repo", () => {
  const repo = gitRepo("repo-project");
  run(["install", "council-review", "--project"], { cwd: repo });
  expect(exists(repo, ".claude", "skills", "council-review", "SKILL.md"), "--project did not write .claude/skills");
  run(["install", "md-to-xlsx", "--project", "--ide", "cursor"], { cwd: repo });
  expect(exists(repo, ".cursor", "skills", "md-to-xlsx", "SKILL.md"), "--ide cursor did not write .cursor/skills");
  expect(!exists(repo, ".cursor", "rules", "md-to-xlsx.mdc"), "--ide cursor still wrote a .mdc pointer");
});

check("--ide cursor removes the rule shim an older version wrote, and keeps a hand-written rule", () => {
  const repo = gitRepo("repo-cursor-shim");
  const rules = path.join(repo, ".cursor", "rules");
  fs.mkdirSync(rules, { recursive: true });
  fs.writeFileSync(path.join(rules, "council-review.mdc"), "---\ndescription: Review a decision\nglobs:\nalwaysApply: false\n---\n" +
    "Follow the instructions in .cursor/skills/council-review/SKILL.md when the user requests this task.\n");
  fs.writeFileSync(path.join(rules, "md-to-xlsx.mdc"), "---\ndescription: my own rule\n---\nAlways use tabs.\n");
  const out = run(["install", "council-review", "md-to-xlsx", "--ide", "cursor"], { cwd: repo });
  expect(!exists(rules, "council-review.mdc"), "the old shim was not removed");
  expect(exists(rules, "md-to-xlsx.mdc") && out.includes("not written by skilldrop"), "a hand-written rule was touched");
});

check("--ide gemini installs to ~/.gemini/skills, and --project to the shared .agents/skills", () => {
  const repo = gitRepo("repo-gemini");
  run(["install", "council-review", "--ide", "gemini"], { cwd: repo });
  expect(exists(HOME, ".gemini", "skills", "council-review", "SKILL.md"), "--ide gemini did not write ~/.gemini/skills");
  run(["install", "council-review", "--ide", "gemini", "--project"], { cwd: repo });
  expect(exists(repo, ".agents", "skills", "council-review", "SKILL.md"), "--ide gemini --project did not write .agents/skills");
  run(["uninstall", "council-review", "--ide", "gemini", "--yes"], { cwd: repo });
  expect(!exists(HOME, ".gemini", "skills", "council-review"), "--ide gemini uninstall left the copy");
});

check("--ide all installs into every tool the repo uses", () => {
  const repo = gitRepo("repo-ide-all");
  for (const d of [".claude", ".cursor", ".agents", ".gemini", path.join(".github", "workflows")]) fs.mkdirSync(path.join(repo, d), { recursive: true });
  const out = run(["install", "council-review", "--ide", "all"], { cwd: repo });
  for (const t of [".claude", ".cursor", ".agents"])
    expect(exists(repo, t, "skills", "council-review", "SKILL.md"), `--ide all did not write ${t}/skills`);
  expect(!exists(repo, ".github", "skills"), "--ide all treated a CI-only .github/ as Copilot");
  expect(out.includes("codex + antigravity + gemini"), "the shared .agents/skills target was not installed once for both");
  expect(run(["doctor", "--project"], { cwd: repo }).includes("agent tools in this folder"), "doctor does not list the tools it found");
  run(["uninstall", "council-review", "--ide", "all"], { cwd: repo });
  expect(!exists(repo, ".cursor", "skills", "council-review"), "--ide all uninstall left the cursor copy");
  run(["install", "council-review", "--ide", "all"], { cwd: dir("no-tools"), ok: false });
  run(["install", "council-review", "--ide", "all", "--dest", dir("both")], { cwd: repo, ok: false });
});

check("scan catches every labelled known-bad skill and raises no benign one", () => {
  const corpus = path.join(ROOT, "tests", "fixtures", "scan-corpus");
  const labels = JSON.parse(fs.readFileSync(path.join(corpus, "labels.json"), "utf8"));
  const got = {};
  for (const r of json(["scan", "--from", corpus, "--json"]).skills) got[r.skill] = r.findings;
  const missed = [], raised = [];
  for (const [name, want] of Object.entries(labels)) {
    const ids = new Set((got[name] || []).map((f) => f.id));
    for (const id of want) if (!ids.has(id)) missed.push(`${name}: ${id}`);
    if (!want.length && (got[name] || []).some((f) => f.sev === "🟥" || f.sev === "🟧")) raised.push(name);
  }
  expect(!missed.length, `scan missed: ${missed.join("; ")}`);
  expect(!raised.length, `scan raised benign skills: ${raised.join(", ")}`);
  const bundled = json(["scan", "--json"]);
  // agent-threat-model's worked example quotes an injected ticket on purpose; nothing else may be red.
  const red = bundled.skills.concat(bundled.agents).flatMap((r) => r.findings.filter((f) => f.sev === "🟥")
    .map((f) => `${r.skill || r.agent}: ${f.id} ${f.file.split(path.sep).join("/")}:${f.line}`)).filter((x) => !x.startsWith("agent-threat-model: instruction-override examples/"));
  expect(!red.length, `the bundled catalogue now has red findings: ${red.join("; ")}`);
});

check("a pack from an agentbundle catalogue names its agents and what it can't install", () => {
  // A throwaway catalogue in agent-ready-repo's shape: one pack with a skill, an agent and hooks.
  const c = dir("apm-cat"), pk = path.join(c, "packs", "review");
  const w = (p, body) => { fs.mkdirSync(path.dirname(p), { recursive: true }); fs.writeFileSync(p, body); };
  w(path.join(pk, "pack.toml"), 'name = "review"\nversion = "0.1.0"\ndescription = "A reviewer and its skill."\n');
  w(path.join(pk, ".apm", "skills", "second-look", "SKILL.md"), "---\nname: second-look\ndescription: Read a change again before it merges.\n---\n# second-look\n\nRead the change.\n");
  w(path.join(pk, ".apm", "agents", "second-reader.md"), "---\nname: second-reader\ndescription: Reads a change a second time.\ntools: Read, Grep\n---\nRead the change and list what you would question.\n");
  w(path.join(pk, ".apm", "hooks", "pre-pr.py"), "print('hook')\n");
  const out = run(["install", "--pack", "review", "--from", c, "--dest", dir("apm-dest")]);
  expect(out.includes("second-reader") && out.includes("--with-agents"), "the pack's agent was not named");
  expect(out.includes("Not installed: this pack's hooks"), "the parts skilldrop can't install were not named");
  const repo = gitRepo("repo-apm");
  const withAgents = run(["install", "--pack", "review", "--from", c, "--project", "--with-agents"], { cwd: repo });
  expect(exists(repo, ".claude", "skills", "second-look", "SKILL.md"), "the pack's skill was not installed");
  expect(exists(repo, ".claude", "agents", "second-reader.md"), "--with-agents did not install the pack's agent");
  expect(!exists(repo, ".claude", "hooks"), "a hook was installed");
});

check("the npm package ships no eval fixtures and no eval prompts", () => {
  // Fixtures are bait on purpose (a script that reads credentials, a base64 line piped to a
  // shell), and nothing an installed CLI does reads them (RFC-0095). eval_queries.json stays:
  // search reads it.
  const npm = process.platform === "win32" ? "npm.cmd" : "npm";
  const r = spawnSync(npm, ["pack", "--dry-run", "--json"], { cwd: ROOT, encoding: "utf8", shell: process.platform === "win32" });
  if (r.status !== 0 || !r.stdout) return; // no npm here: the release workflow runs this check too
  const files = JSON.parse(r.stdout)[0].files.map((f) => f.path);
  const bad = files.filter((f) => /\/evals\/files\//.test(f) || /\/evals\/evals\.json$/.test(f));
  expect(!bad.length, `the package would ship ${bad.length} eval file(s), e.g. ${bad.slice(0, 3).join(", ")}`);
  expect(files.some((f) => /\/evals\/eval_queries\.json$/.test(f)), "eval_queries.json is missing, and search reads it");
  expect(files.some((f) => f.endsWith("/SKILL.md")), "the package has no skills in it");
});

check("an older CLI refuses to install once a newer one is out", () => {
  // A throwaway registry in its own process: spawnSync blocks this one, so it couldn't answer.
  const portFile = path.join(TMP, "registry-port");
  const server = require("child_process").spawn(process.execPath, ["-e",
    "const s=require('http').createServer((q,r)=>{if(q.url==='/skilldrop-cli/latest'){r.writeHead(200,{'content-type':'application/json'});r.end('{\"version\":\"99.0.0\"}')}else{r.writeHead(404);r.end()}});" +
    `s.listen(0,'127.0.0.1',()=>require('fs').writeFileSync(${JSON.stringify(portFile)},String(s.address().port)))`], { stdio: "ignore" });
  try {
    const wait = new Int32Array(new SharedArrayBuffer(4));
    for (let i = 0; i < 100 && !fs.existsSync(portFile); i++) Atomics.wait(wait, 0, 0, 50);
    const registry = `http://127.0.0.1:${fs.readFileSync(portFile, "utf8")}/`;
    const d = dir("dest-old-cli");
    const out = run(["install", "council-review", "--dest", d], { ok: false, env: { SKILLDROP_REGISTRY: registry } });
    expect(out.includes("99.0.0 is out") && out.includes("npx skilldrop-cli@latest"), "the refusal doesn't name the latest version and how to run it");
    expect(!exists(d, "council-review"), "an older CLI still installed the skill");
    run(["install", "council-review", "--dest", d], { env: { SKILLDROP_REGISTRY: registry, SKILLDROP_ALLOW_OLD_CLI: "1" } });
    expect(exists(d, "council-review", "SKILL.md"), "SKILLDROP_ALLOW_OLD_CLI=1 did not let it install");
    run(["list"], { env: { SKILLDROP_REGISTRY: registry } });
  } finally { server.kill(); }
  run(["install", "council-review", "--dest", dir("dest-offline")], { env: { SKILLDROP_REGISTRY: "http://127.0.0.1:9/" } });
});

check("--local hides the install from git", () => {
  const repo = gitRepo("repo-local");
  run(["install", "output-hygiene", "--local"], { cwd: repo });
  expect(exists(repo, ".claude", "skills", "output-hygiene", "SKILL.md"), "--local did not copy the skill");
  const exclude = fs.readFileSync(path.join(repo, ".git", "info", "exclude"), "utf8");
  expect(exclude.includes("output-hygiene"), ".git/info/exclude does not list the skill");
  expect(git(repo, "status", "--porcelain").trim() === "", `git status is not clean:\n${git(repo, "status", "--porcelain")}`);
  run(["uninstall", "output-hygiene", "--local", "--yes"], { cwd: repo });
  expect(!exists(repo, ".claude", "skills", "output-hygiene"), "uninstall --local left the folder");
  expect(!fs.readFileSync(path.join(repo, ".git", "info", "exclude"), "utf8").includes("output-hygiene"), "exclude entry left behind");
});

check("install an agent", () => {
  const repo = gitRepo("repo-agent");
  run(["install", "--agent", "security-reviewer", "--project"], { cwd: repo });
  expect(exists(repo, ".claude", "agents", "security-reviewer.md"), "agent not written to .claude/agents");
});

check("--contain plans the sandbox from declared permissions", () => {
  const repo = gitRepo("repo-contain");
  const out = run(["install", "bundle-size-review", "--project", "--contain", "--dry-run"], { cwd: repo });
  expect(/allowedDomains: registry\.npmjs\.org(\s|$)/m.test(out) && out.includes("sandbox.enabled"), "containment plan missing the declared host");
  expect(!exists(repo, ".claude", "skills", "bundle-size-review"), "--dry-run wrote files");
});

check("a policy refuses a blocked skill and writes nothing", () => {
  const pol = path.join(TMP, "policy.json");
  fs.writeFileSync(pol, JSON.stringify({ version: 1, skills: { block: ["sql-review"] } }));
  const d = dir("dest-policy");
  const out = run(["install", "sql-review", "--dest", d, "--policy", pol], { ok: false });
  expect(/refused sql-review/.test(out), "refusal not reported");
  expect(!exists(d, "sql-review"), "a refused install wrote files");
});

check("loop-stats reads a log and writes the dashboard", () => {
  const log = path.join(TMP, "loop-log.jsonl");
  fs.writeFileSync(log, [
    { ts: "2026-10-01T10:00:00Z", loop: "release", stage: "ready", gate: "G3", verdict: "REVISE", round: 1 },
    { ts: "2026-10-01T11:00:00Z", loop: "release", stage: "ready", gate: "G3", verdict: "PROCEED", round: 2 },
  ].map((x) => JSON.stringify(x)).join("\n") + "\n");
  expect(json(["loop-stats", log, "--json"]).entries === 2, "loop-stats did not count two entries");
  const html = path.join(TMP, "stats.html");
  run(["loop-stats", log, "--html", html]);
  expect(fs.readFileSync(html, "utf8").includes("Content-Security-Policy"), "dashboard has no CSP");
});

check("a same-name skill from another catalogue is refused, then replaced cleanly", () => {
  const other = path.join(TMP, "other-catalogue");
  fs.mkdirSync(path.join(other, "skills", "ux-writing"), { recursive: true });
  fs.writeFileSync(path.join(other, "skills", "ux-writing", "SKILL.md"),
    "---\nname: ux-writing\ndescription: Another catalogue's ux-writing, a different skill.\n---\n\n# ux-writing\n");
  fs.writeFileSync(path.join(other, "skills", "ux-writing", "manifest.json"), JSON.stringify({
    name: "ux-writing", version: "9.0.0", description: "Another catalogue's ux-writing, a different skill.", entrypoint: "SKILL.md",
    model: { tier: "standard", rationale: "test fixture" } }));
  const d = dir("dest-clash");
  run(["install", "ux-writing", "--dest", d]);
  const ours = fs.readdirSync(path.join(d, "ux-writing")).sort().join(",");
  const out = run(["install", "ux-writing", "--from", other, "--dest", d], { ok: false });
  expect(/different skill with the same name/.test(out) && /--replace/.test(out), "refusal did not name the clash and the way out");
  expect(fs.readdirSync(path.join(d, "ux-writing")).sort().join(",") === ours, "a refused install still changed the folder");
  expect(/would refuse ux-writing/.test(run(["install", "ux-writing", "--from", other, "--dest", d, "--dry-run"])), "dry run did not show the refusal");
  run(["install", "ux-writing", "--from", other, "--dest", d, "--replace"]);
  expect(fs.readdirSync(path.join(d, "ux-writing")).sort().join(",") === "SKILL.md,manifest.json", "--replace left the first catalogue's files mixed in");
  expect(/skilldrop has its own ux-writing/.test(run(["doctor", "--dest", d])), "doctor did not flag the shadowed name");
  run(["install", "ux-writing", "--from", other, "--dest", d]);  // same catalogue again: a plain reinstall, no refusal
});

check("a private catalogue: init, new-skill, validate", () => {
  const c = path.join(TMP, "team-catalogue");
  run(["init-catalogue", c, "--pack", "team"]);
  run(["new-skill", "release-checklist", "--pack", "team"], { cwd: c });
  expect(exists(c, "packs", "team", "skills", "release-checklist", "SKILL.md"), "new-skill did not scaffold the skill");
  run(["validate", "--from", c]);
});

check("package a mirror and verify it", () => {
  const m = path.join(TMP, "mirror");
  run(["package", m, "--pack", "core"]);
  expect(exists(m, "MIRROR.json"), "package wrote no MIRROR.json");
  run(["verify-mirror", m]);
  fs.appendFileSync(path.join(m, "packs", "core", "skills", "council-review", "SKILL.md"), "\ntampered\n");
  run(["verify-mirror", m], { ok: false });
});

check("inventory lists installs as JSON", () => {
  json(["inventory", "--json"], { cwd: TMP });
});

check("a skill's script runs with this OS's Python", () => {
  expect(PY, "no python3 or python on PATH");
  const src = path.join(ROOT, "packs", "converters", "skills", "md-to-xlsx");
  const out = path.join(TMP, "budget.xlsx");
  const md = path.join(TMP, "budget.md");
  fs.writeFileSync(md, "| Line | Amount | Due |\n|---|---:|---|\n| Hosting | 8,250.50 | 2026-11-15 |\n");
  execFileSync(PY, ["-I", path.join(src, "scripts", "md_to_xlsx.py"), md, "-o", out], { encoding: "utf8" });
  expect(fs.statSync(out).size > 1000, "no workbook written");
});

const only = process.argv[2];
let failed = 0;
for (const c of checks.filter((c) => !only || c.name.includes(only))) {
  const t = Date.now();
  try {
    c.fn();
    console.log(`ok    ${c.name}  (${Date.now() - t} ms)`);
  } catch (e) {
    failed++;
    console.log(`FAIL  ${c.name}\n      ${String(e.message).split("\n").join("\n      ")}`);
  }
}
try { fs.rmSync(TMP, { recursive: true, force: true }); } catch (e) { /* Windows can hold a handle briefly */ }
console.log(failed ? `\n${failed} check(s) failed on ${process.platform}.` : `\nAll checks passed on ${process.platform} (node ${process.version}).`);
process.exit(failed ? 1 : 0);
