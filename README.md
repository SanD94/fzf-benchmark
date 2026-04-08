# Fuzzy Search Benchmark

An agent-only benchmark for measuring whether fuzzy, `fzf`-style code search improves repository navigation compared with standard exact-search workflows.

The benchmark is designed for autonomous agents, not humans. It compares search policies on machine-checkable repository-navigation tasks and evaluates whether fuzzy candidate generation lowers cost and time without reducing correctness.

## Status

This repository is currently in the specification stage.

The canonical project definition lives in [PLAN.md](./PLAN.md), and the execution checklist lives in [CHECKLIST.md](./CHECKLIST.md).

At the moment, the repository contains the benchmark plan and implementation checklist, but the Python harness, task set, and analysis tooling have not been scaffolded yet.

## Goal

Build a runnable benchmark harness that compares multiple search policies on repository-navigation tasks and reports:

1. Correctness
2. Token usage
3. End-to-end time
4. Price
5. Search efficiency metrics such as first-hit time and read amplification

## Research Question

Does a fuzzy code search command improve agent efficiency on repository-navigation tasks compared with a baseline strategy that uses exact search tools such as `rg`, file listing, and targeted file reads?

## Benchmark Scope

The benchmark focuses on repository navigation tasks that are answerable from a repository snapshot alone.

Planned task categories:

1. Definition to usage
2. Usage to definition
3. Partial-name recovery
4. Cross-file call-chain tracing
5. Alias and indirection resolution

Planned experimental arms:

1. Baseline exact-search only
2. Fuzzy-assisted
3. Fuzzy-first
4. Character-fragment fuzzy
5. Hybrid retrieve-then-verify

## Core Principles

1. Keep the benchmark agent-only.
2. Optimize for reproducibility over cleverness.
3. Keep all inputs and outputs machine-readable.
4. Use fuzzy search for candidate generation and exact inspection for final verification.
5. Treat correctness as a first-class metric alongside time, token usage, and price.
6. Change only one experimental variable at a time.

## Source Of Truth

Use the repository documents this way:

1. [PLAN.md](./PLAN.md) is the stable specification and canonical source of truth.
2. [CHECKLIST.md](./CHECKLIST.md) turns the plan into concrete implementation steps and quality gates.
3. `CHECKLIST.md` must not contradict `PLAN.md`.
4. If schemas, metrics, prompt contracts, result formats, milestone ordering, or decision rules change, update `PLAN.md` first and then sync `CHECKLIST.md` in the same change.

## Planned Repository Layout

The benchmark should use this structure as implementation begins:

```text
tasks/
repos/
prompts/
results/
analysis/
scripts/
src/
  benchmark/
    runner.py
    evaluator.py
    pricing.py
    logging.py
    prompts.py
    schemas.py
    policies.py
    tools/
      codefind.py
      rg_wrapper.py
tests/
```

## Planned Components

### Task Schema

Tasks should be machine-checkable and stored in JSON when possible. Each task is expected to include at least:

- `task_id`
- `repo_id`
- `category`
- `question`
- `expected_answer`
- `evaluation`

### Answer Contract

The harness should require structured JSON final answers rather than free-form prose so scoring remains reliable.

### Search Command

The planned fuzzy search tool is `codefind`:

```bash
codefind --query "<text>" --kind <symbol|path|content|usage|any> --top <n> --json
```

Its role is candidate generation, not final proof. Final answers should still be verified with exact search or direct file inspection.

## Metrics

Primary metrics:

1. Success rate
2. Input tokens
3. Output tokens
4. Total billable tokens
5. Wall-clock time
6. Price per correct task

Secondary and derived metrics include tool calls, search calls, bytes returned, files opened, lines read, first-hit time, wrong-candidate corrections, exact-after-fuzzy verification count, read amplification, and search efficiency ratio.

## Decision Rule

Adopt fuzzy search only if it improves model price per correct task on the target workload without reducing correctness.

If gains are limited to specific task types, the expected outcome is a selective policy rather than always-on fuzzy retrieval.

## Immediate Next Steps

1. Create the Python project skeleton.
2. Implement the task and run schemas first.
3. Build a minimal `codefind` prototype for compact ranked retrieval.
4. Add a small seed task set before scaling to the full benchmark.

## Working In This Repository

When contributing here:

1. Prefer Python 3 for benchmark code, schemas, scripts, and analysis.
2. Keep outputs compact and machine-readable, ideally JSON or JSONL.
3. Do not add human-in-the-loop evaluation to the runtime path.
4. Keep prompt deltas between experimental arms minimal.
5. Validate changes with the smallest relevant automated check once code exists.

## Current Files

1. [README.md](./README.md) provides the project overview.
2. [PLAN.md](./PLAN.md) defines the benchmark spec.
3. [CHECKLIST.md](./CHECKLIST.md) tracks the implementation plan.
