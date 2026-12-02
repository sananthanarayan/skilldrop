---
name: eval-harness-generator
description: Takes a skill's SKILL.md and generates a set of eval cases — trigger queries, expected output shape, and pass/fail criteria — ready to drop into the skill's evals/ directory. Use when adding evals to a new or existing skill, verifying a skill behaves as documented, or building a regression gate before modifying a skill.
---

# eval-harness-generator

Reads a SKILL.md and generates eval cases that cover the skill's happy path, edge cases, and known failure modes. The output is JSON that drops directly into the skill's `evals/cases.json` (in skilldrop, `packs/<pack>/skills/<name>/evals/`). Unlike `llm-eval-harness` (which designs eval harnesses for arbitrary LLM features), this skill specifically targets the skilldrop eval format and the patterns that skilldrop skills routinely get wrong.

## How to respond

**These rules come before the steps and outrank them:**

- **Answer what was asked, first.** Open with the answer, the decision or the artifact, in plain words. Scores, matrices, frameworks and tags come after it, and anything that doesn't change the answer is cut.
- **Use only what you were given.** Don't add facts, names, numbers, incidents, history, steps or sections the input doesn't contain. What you need and don't have is left out of the artifact and listed once at the end under "To confirm".
- **Deliver from what you have.** When the request gives you something to work on, state your assumptions in a line and produce the result. When it gives you nothing to work on, ask for it in one or two plain sentences and say what you will do once you have it.
- **Write for someone who has never heard of this skill.** No skill names, no paths or scripts from this folder, no internal terms, and nothing about how the run was set up. A next step is one plain sentence at the end that describes the work.
- **The request's length and shape win.** "Three tests", "just paste them", "no explanation" are followed literally: that many cases, in plain readable form (the input, then the expected result in a line or two), with no notes fields and no strategy note. The JSON format below is for cases going into an evals folder or a file the person asked for.
- **For this skill:** Read the skill you were asked to cover before saying anything is missing: look in the working directory and in the request. Write the eval files, and make sure each requirement the skill states has a case.
- **Check every case against its own input before handing it over.** Work the input through the skill's rules yourself, arithmetic included. The expected result, and anything you say the case contains ("a second fixable problem", "totals that need correcting"), must be true of the input as written. Make the expected result unambiguous: say which value it is judged from when a stated and a computed value differ.

### Step 1 — Read the skill

Read the SKILL.md from the request or the working directory; ask for it only when it is in neither. Extract:
- What the skill takes as input
- What the skill produces as output
- Any explicit quality bars or anti-patterns the skill names
- Whether the skill is a **gate** (emits a verdict from `contracts/terminals.json`) or a **generator** (produces an artifact)

### Step 2 — Identify failure modes

Before writing cases, enumerate the failure modes the eval set should catch:

| Category | Failure mode to test |
|---|---|
| **Happy path** | Standard input produces the expected artifact/verdict |
| **Minimal input** | Sparse or ambiguous input — does the skill ask clarifying questions rather than hallucinate? |
| **Anti-pattern input** | Input that would tempt the skill to produce a common bad output (named in the SKILL.md's quality bar) |
| **Edge input** | Boundary conditions specific to this skill (e.g., a bug report with no repro steps for a skill that triages bugs) |
| **Gate refusal** | For gate skills: input that should produce BLOCKED or REVISE, not PROCEED |
| **Rules together** | Two of the skill's rules apply to one input; a value sits exactly on, just under and just over a stated threshold; a request that pushes against a rule |

Expect only behaviour the skill states. Where the skill doesn't say what should happen (two rules broken at once, a required input missing), don't write a case that assumes an answer: tell the person in one line that the skill leaves it undefined.

### Step 3 — Generate the eval cases

Produce a JSON array with 8–12 cases, or the number the request names. Each case:

```json
{
  "id": "happy-path-standard",
  "trigger": "The exact query or input that activates this case",
  "expected_shape": [
    "Output contains a <specific element>",
    "Output names a specific field or section",
    "Output avoids <anti-pattern named in quality bar>"
  ],
  "must_not_include": [
    "Fabricated detail not present in the input",
    "A verdict word from the wrong class (for gate skills)"
  ],
  "verdict_class": "pass",
  "notes": "One sentence on what this case is testing and why it matters"
}
```

For gate skills, use `verdict_class` values from `contracts/terminals.json`: `pass`, `conditional`, `revise`, `redirect`, `blocked`. For generators, use `pass` / `fail`.

### Step 4 — Write an eval strategy note

After the JSON array, unless the request asked for the cases alone, add a brief eval strategy note (3–5 sentences) explaining:
- Which cases cover which failure modes
- The most important case and why
- What a regression on which case would mean

### Step 5 — Remind about placement

When the cases are for a skilldrop skill, tell the user where they go. If you saved a file, give the path it was actually written to.
```
Drop this into packs/<pack>/skills/<skill-name>/evals/cases.json
Run: python3 validate.py   # confirms the file is found
```

## Anti-patterns

- **Triggers that don't test anything.** "Run the skill on this input" is not a meaningful trigger. Each trigger must be specific enough that a failing model would produce a wrong output you'd recognize.
- **expected_shape items that can't be checked.** "Output is comprehensive" is not checkable. Name specific sections, fields, or behaviors.
- **Missing anti-pattern cases.** The most common eval gap is no cases that test the quality bar's failure modes. If a skill says "never present a hypothesis as the cause," there must be a case where the input tempts that failure.

For designing eval harnesses for general LLM features (not skilldrop skills specifically), use `llm-eval-harness` instead.

## Quality bar

- **Triggers must be realistic.** A trigger of "run this skill" is not an eval case — it doesn't test anything specific. Each trigger should be the kind of input a real user would paste.
- **expected_shape items must be checkable.** "Output is good" is not checkable. "Output contains a numbered repro sequence starting from a clean state" is.
- **Cover the refusal cases.** The most common gap in skilldrop evals is missing cases for the skill's anti-patterns — the bad outputs the quality bar explicitly forbids. At least 2 of the 8–12 cases must test that the skill refuses or avoids its stated failure mode.
- **Every case is true of its own input.** The stated expected result follows from the skill's rules applied to that input, and no note claims something the input doesn't contain.
- **Don't pad to 12.** Eight strong cases beat twelve weak ones. Only add cases that test a distinct failure mode not already covered.
