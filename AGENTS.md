# AGENTS.md

## Scope

These instructions apply to the entire repository.

## Purpose

This repository is for an agent-only benchmark that compares standard code search against fuzzy search for repository-navigation tasks.

The benchmark is for autonomous agents, not humans. Keep all designs, interfaces, and evaluation rules machine-oriented.

## Source Of Truth

Follow [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md) for experiment scope, schemas, metrics, prompt constraints, and decision criteria.

If implementation details are unclear, extend the plan rather than improvising incompatible structures.

Use [CHECKLIST.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/CHECKLIST.md) for the detailed week-by-week implementation checklist and execution tracking.

Treat the files as follows:

1. `PLAN.md` is the stable specification and canonical source of truth.
2. `CHECKLIST.md` operationalizes the plan into concrete implementation steps and quality gates.
3. `CHECKLIST.md` must not contradict `PLAN.md`.
4. If schemas, metrics, prompt contracts, result formats, milestone ordering, or decision rules change, update `PLAN.md` first and then sync `CHECKLIST.md` in the same change.

## Preferred Language

Use Python 3 for benchmark code, scripts, schemas, and analysis unless the user explicitly asks for something else.

If a production-grade fuzzy search binary is later needed, it may be implemented separately in Go or Rust, but the benchmark harness should remain in Python unless there is a strong reason to change it.

## Engineering Rules

1. Optimize for reproducibility over cleverness.
2. Keep all benchmark inputs and outputs machine-readable.
3. Prefer JSON and JSONL for schemas, logs, and result artifacts.
4. Keep tool outputs compact to reduce token overhead.
5. Do not introduce human-in-the-loop evaluation steps into the runtime path.
6. Do not change multiple experimental variables at once.
7. Treat correctness as a first-class metric alongside time, token usage, and price.

## Prompt And Policy Discipline

When implementing or editing prompts:

1. Keep prompt deltas between experimental arms minimal.
2. Do not change reasoning style, answer format, or timeout budgets unless the experiment explicitly calls for it.
3. Use structured final answers so the evaluator can score them without human interpretation.

## Search Tooling Discipline

When implementing the fuzzy search path:

1. Use fuzzy search for candidate generation.
2. Use exact search or direct file inspection for final verification.
3. Cap the number of returned candidates and preview length.
4. Keep ranking output deterministic when possible.
5. Avoid interactive terminal UI in the benchmark path; output must be parseable by agents.

## Repository Layout

Unless the user directs otherwise, use this structure:

```text
tasks/
repos/
prompts/
results/
analysis/
scripts/
src/
  benchmark/
tests/
```

## Verification

When code exists, verify changes with the smallest relevant automated check.

Examples:

1. Schema validation
2. Unit tests for evaluators and pricing
3. A small end-to-end dry run on a seed task set

Do not add broad or slow checks before there is enough code to justify them.

## Documentation Updates

If you change schemas, metrics, prompt contracts, result formats, milestone ordering, or decision rules, update [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md) first and sync [CHECKLIST.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/CHECKLIST.md) in the same change.
