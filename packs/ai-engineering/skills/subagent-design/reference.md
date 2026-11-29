# Folding a multi-agent system into one agent loop: the detail

Read this when the user already runs several agents, or is about to give each team its own.
The steps in SKILL.md say what to do; this says what each part has to contain.

## The eval that decides each fold

One end-to-end set, owned by one small central team. Build it from what the team already
records: a frozen replay of real past cases with the outcome each one had (sent as written,
edited, rewritten), then a small share of live traffic once the replay holds. Where nothing is
recorded yet, about ten golden tasks is enough to start. It must contain:

- **a task for every chain of agents that runs together in production** (if a large share of
  traffic is specialist A then specialist B, that chain is a task);
- **a task for every rule the system must not break** (never quote a delivery date without
  checking, never refund above a limit);
- **each task run at least twice.** A fold can break a process in one run of two.

What to track:

| While an orchestrator still routes | After a subagent is folded in |
|---|---|
| Did it pick the right subagent? | Did the agent load the right skill, or call the right tool? |
| Final answer against a rubric | Final answer against a rubric |
| Latency and cost per task | Latency and cost per task |

Compare **which tasks flipped**, not only the score. A fold that lowers latency and keeps the
average can still have broken one task that used to pass: the main agent now holds a lookup
tool and answers on its own, where it used to ask the specialist. Work toward task-completion
evals over time. Where systems are hard to replay, record a timestamp on each important event
in production so a real case can be replayed later as a targeted eval.

Each skill also ships its own small eval, written by the team that owns the skill. Those check
the skill; only the end-to-end set decides the architecture. Scores from per-team evals alone
are the watered-down, local numbers that hide a system-level regression.

## The order to fold in

1. **The most-used subagents first,** and among them the tightly coupled: ones that chain on
   each other's output, touch the same data, or are nearly always called together. Merge those
   into one domain agent.
2. **Call what remains as tools.** The main agent keeps the conversation, each subagent returns
   a shared response schema, and the main agent checks the conclusion against real data before
   it repeats it. Nothing is rewritten, and this gives the baseline score. What stays wrong at
   this stage: each specialist still has its own prompt, owner and evals, each call returns a
   lossy summary, and each call is a nested model loop that adds latency.
3. **Fold one at a time into skills and tools.** The subagent's prompt (steps, rules, judgment
   calls) becomes a skill; its API calls become tools. Compare with and without it on the
   end-to-end set, and keep the subagent only if the folded version scores worse.

A full handoff, where a subagent takes over the conversation, is only for a subagent that has
to talk to the user itself.

## Where each thing goes in one loop

| What the subagent held | Where it goes | Why |
|---|---|---|
| How a team does the work: steps, order, rules, judgment calls | A **skill**, loaded when needed | Short description in context, full text only on use |
| Taking an action, reading live data, returning a fixed shape | A **tool** | Grouped by what the user is trying to do, not one per API; past roughly 30–50 definitions tool choice degrades, so load them through tool search |
| A hard precondition ("Y needs X's output") | **Inside Y's tool**: it checks, and returns an instruction the model can act on | A rule in the prompt can be skipped; a tool's check can't |
| What this user may see or do | **Inside each tool**: it checks the calling user and returns a plain refusal the model can read | One loop serves users with different access. A separate agent per permission level is not needed |
| Approval before a write, validation | **A gate in the tool or the harness** | The model can't argue past it |
| Policies, metric definitions, product specs: facts needed some of the time | A **lookup tool**, or reference files inside a skill | Never retrieved by code and pasted into the prompt |
| Something cheap and nearly always relevant (resolving who the customer is) | **Code, before or inside a tool** | No reason to spend a model turn on it |
| A router, a planner, a fixed multi-step pipeline | **Nothing**: the model plans in its own context and revises as results arrive | The model that writes the plan is the one carrying it out |

**Permission separation, precisely.** A capability the rest of the system must never hold
(sending money, writing to production) can justify its own agent with its own tools. Users
with different access levels do not: that is a check inside each tool.

## Who owns what when several teams contribute

- **One small central team** owns the system prompt and end-to-end quality, and vets every new
  skill, tool and eval before it ships. Small, so iteration stays fast.
- **Each team** owns its skills and tools, with a named owner per skill, and ships each skill
  with its own eval.
- **Nobody adds a sentence to the system prompt on their own.** That is how a prompt ends up
  with conflicting rules and no single voice.
- **Skills are pruned as well as added:** each owner checks what a skill costs and how often
  it is used, and removes the ones that aren't.

## What this buys later

A single loop is easier to move to the next model. Rigid multi-agent structure is often what
stops a newer model from doing more of the work, and rules written for an older model make a
newer one slower and more rigid: audit the system prompt, skills and tool descriptions for
them at each model change.

## If the team builds on Claude

Anthropic publishes tooling for this migration; none of it is required by the steps above.
A migration kit (`github.com/anthropics/single-agent-loop-kit`) walks the assessment and the
fold with a demo system. Claude Code's `/claude-api build-eval` drafts the end-to-end set,
`prompt-audit` flags instructions written for older models, `hillclimb` iterates a folded
skill against the eval for the folded-versus-kept comparison, and `cost-optimize` profiles
spend. `/skill-creator` and `/skill-doctor` author and prune skills.
