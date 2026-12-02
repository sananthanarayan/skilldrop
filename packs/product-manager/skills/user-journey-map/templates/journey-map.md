# Journey map: {persona} → {outcome}

> Evidence level: `[observational]` / `[survey/analytics]` / `[assumption-based]`
> Start trigger: {event in the persona's life} · End state: {what done means to the persona}

## Stages

<!-- Add or remove columns to match the journey: every stage the person described, or 3–6 when the stages are yours to draw. Leave out the emotion row, the arc and the score-based lines when the input says nothing about how the person felt. -->

| | {Stage 1} | {Stage 2} | {Stage 3} | {Stage 4} |
|---|---|---|---|---|
| **Actions** | {what the persona does, their words} | | | |
| **Emotion (1–5 + why)** | {3 — reason} | | | |
| **Pains** | {friction; tag if evidence differs} | | | |
| **Opportunities** | {a concrete fix when they asked what to fix; an outcome when design will choose} | | | |

## Emotion arc

```mermaid
journey
    title {persona} → {outcome}
    section {Stage 1}
      {action}: {1-5}: {persona-short-name}
      {action}: {1-5}: {persona-short-name}
    section {Stage 2}
      {action}: {1-5}: {persona-short-name}
```

## Peaks and ending

- **Steepest dips:** {stage/action, score, reason} · {stage/action, score, reason}
- **Highest peak:** {stage/action, score, reason}
- **Ending emotion:** {score, reason — peak-end rule counts this double}

## Opportunities, ranked

| # | Opportunity | Dip severity | Reach | Evidence | Target? |
|---|---|---|---|---|---|
| 1 | {…} | {…} | {…} | {tag} | ✅ named target |
| 2 | {…} | {…} | {…} | {tag} | ✅ named target |
| 3 | {…} | {…} | {…} | {tag} | deprioritized — {why} |

## Hand-off

- Target #1 → a PRD / `user-story-splitter` when committed
- Fix measurement → `success-metrics`
- Backstage causes implicated: {named systems/teams} → service owner
