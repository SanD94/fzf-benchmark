# Agent-Only Search Benchmark Plan

## Goal

Build a benchmark that measures whether an agent can navigate code more efficiently by using a fuzzy, `fzf`-style search command instead of relying only on standard exact or near-exact search patterns.

The benchmark must evaluate agents only. It must not depend on human reformulation, human triage, or human selection of search results during execution.

## Deliverable

Produce a runnable benchmark harness that compares multiple search policies on repository-navigation tasks and reports:

1. Correctness
2. Token usage
3. End-to-end time
4. Price
5. Search efficiency metrics such as first-hit time and read amplification

## Execution Tracking

Use [CHECKLIST.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/CHECKLIST.md) for the detailed week-by-week implementation checklist and execution tracking.

`PLAN.md` remains the canonical source of truth for:

1. Experiment scope
2. Schemas and answer contracts
3. Metrics and decision criteria
4. Experimental arms and prompt constraints

`CHECKLIST.md` must operationalize this plan and must not contradict it.

If schemas, metrics, prompt contracts, result formats, or milestone ordering change, update `PLAN.md` first and then sync `CHECKLIST.md` in the same change.

## Language Choice

Use Python 3 for the benchmark harness, evaluators, logging, and command wrappers.

It is the best fit here because it gives us:

1. Fast iteration for experiment design and replay
2. Strong subprocess support for `rg`, `git`, `fzf`, and custom shell tools
3. Straightforward JSONL logging and offline analysis
4. Good support for statistical analysis and plotting later if needed
5. Low implementation overhead compared with Rust or Go for a benchmark-first project

If the fuzzy search command later becomes a production tool, it can be reimplemented in Go or Rust without changing the benchmark harness.

## Research Question

Does a fuzzy code search command improve agent efficiency on repository-navigation tasks compared with a baseline strategy that uses exact search tools such as `rg`, file listing, and targeted file reads?

## Primary Hypotheses

1. Fuzzy candidate generation reduces token usage on ambiguous lookup tasks.
2. Fuzzy candidate generation reduces wall-clock time on definition-to-usage and usage-to-definition tasks.
3. Exact search remains best on tasks where the full symbol name is already known.
4. Character-fragment querying helps when the agent knows only an approximate name or conceptual shape.
5. The best overall policy is likely hybrid: fuzzy retrieval followed by exact verification.

## Non-Goals

1. Measuring human usability of terminal search tools
2. Replacing exact search entirely
3. Benchmarking general software engineering ability
4. Evaluating code editing or bug-fixing performance outside repository navigation

## Experimental Arms

Run at least these arms.

### Arm A: Baseline

The agent uses normal exact-search behavior:

1. `rg` for exact or regex-based content search
2. `rg --files` for path discovery
3. Narrow file reads for confirmation
4. No fuzzy command available

### Arm B: Fuzzy-Assisted

Same agent and same instructions as baseline, but a fuzzy search command is available.

The agent may use it opportunistically.

### Arm C: Fuzzy-First

Same tools as Arm B, but the agent is explicitly instructed to use fuzzy retrieval first when names are partial, uncertain, abbreviated, or approximate.

### Arm D: Character-Fragment Fuzzy

Same tools as Arm B, but the agent is instructed that it may search with:

1. Initialisms
2. Subsequences
3. Camel-case chunks
4. Snake-case fragments
5. Short character groups

### Arm E: Hybrid Verify-After-Retrieve

The agent must use fuzzy retrieval only to generate ranked candidates. It must verify final answers with exact search or direct file inspection.

## Benchmark Task Set

Create a benchmark of 60 to 120 tasks across real and synthetic repositories.

Each task must be answerable from the repository snapshot alone.

### Task Categories

1. Definition to usage
2. Usage to definition
3. Partial-name recovery
4. Cross-file call-chain tracing
5. Alias and indirection resolution

### Task Distribution

Bias the benchmark toward tasks where search strategy matters.

Suggested distribution:

1. 25 percent definition to usage
2. 20 percent usage to definition
3. 25 percent partial-name recovery
4. 20 percent cross-file tracing
5. 10 percent alias and indirection

### Repository Mix

Use a mix of:

1. Small clean repos
2. Medium real-world repos
3. Large noisy repos
4. Synthetic stress repos designed for ambiguity and near-duplicate naming

## Task Schema

Store tasks as JSON or YAML, but prefer JSON for machine-generated tooling.

Example task shape:

```json
{
  "task_id": "trace-001",
  "repo_id": "repo-medium-1",
  "category": "definition_to_usage",
  "question": "Find the main call sites of validateAuthorizationHeader and identify which one triggers request rejection.",
  "expected_answer": {
    "definitions": [
      {
        "path": "src/auth/header.ts",
        "line_start": 41,
        "line_end": 68
      }
    ],
    "usages": [
      {
        "path": "src/server/request.ts",
        "line_start": 88,
        "line_end": 95,
        "role": "request rejection"
      }
    ],
    "acceptable_alternates": []
  },
  "evaluation": {
    "mode": "path_line_match",
    "required": ["definitions", "usages"]
  }
}
```

## Ground Truth Rules

Every task must include a machine-checkable answer key.

For each task, define:

1. Canonical definition locations
2. Canonical usage locations or traced endpoints
3. Acceptable alternates when multiple valid answers exist
4. A strict evaluation mode

Avoid free-form grading when possible.

## Evaluator Rules

The evaluator should score answers in one of these modes.

### `path_line_match`

Use when success means locating concrete definitions or usages.

A run passes if the final answer references the correct file and a line that overlaps the expected line span.

### `set_match`

Use when the agent must enumerate multiple call sites or paths.

Score by precision, recall, and full-match success.

### `trace_match`

Use when the task requires finding a path through multiple files or functions.

A run passes if the answer reaches the expected terminal node and includes all required intermediate anchors.

### `semantic_slot_match`

Use sparingly for tasks with multiple valid phrasings but fixed semantic targets.

Require structured output fields so the evaluator can compare normalized values rather than raw prose.

## Answer Format Contract

To make evaluation reliable, the agent should answer in a compact structured format.

Use JSON in the final answer payload captured by the harness.

Example:

```json
{
  "task_id": "trace-001",
  "definitions": [
    {
      "path": "src/auth/header.ts",
      "line": 41
    }
  ],
  "usages": [
    {
      "path": "src/server/request.ts",
      "line": 88,
      "role": "request rejection"
    }
  ],
  "notes": "validateAuthorizationHeader result is checked in request.ts before rejection"
}
```

The harness can still preserve the raw transcript, but the scored answer should be normalized JSON.

## Fuzzy Command Contract

Implement a custom command named `codefind`.

Its job is candidate generation, not final proof.

### Command Interface

```bash
codefind --query "<text>" --kind <symbol|path|content|usage|any> --top <n> --json
```

### Required Behaviors

1. Rank partial and approximate matches
2. Support character-fragment and subsequence matching
3. Search paths, symbols, and content with separate signal weighting
4. Return compact structured output only
5. Avoid returning entire files or long snippets

### Required Output

```json
{
  "query": "valauthhdr",
  "kind": "any",
  "results": [
    {
      "rank": 1,
      "score": 0.97,
      "match_type": "symbol",
      "path": "src/auth/header.ts",
      "line": 41,
      "symbol": "validateAuthorizationHeader",
      "preview": "export function validateAuthorizationHeader(reqHeaders)"
    }
  ]
}
```

### Ranking Guidelines

Weight these signals highest to lowest:

1. Exact symbol match
2. Prefix symbol match
3. Camel-case or snake-case chunk match
4. Subsequence character match
5. Path segment match
6. Content-only match

### Token Discipline

The command must cap previews tightly. A good default is 120 to 160 characters per result and 10 to 20 results maximum.

## Query Strategy Ablations

Inside fuzzy-enabled arms, compare these query generation strategies.

1. Full guessed name
2. Token chunk query
3. Initialism query
4. Subsequence fragment query
5. Trigram bundle query
6. Concept plus fragment query

This isolates whether gains come from fuzzy matching itself or from better compressed queries.

## Agent Prompt Templates

Keep prompts stable across arms.

### Baseline Prompt Addendum

```text
Answer the repository-navigation question accurately.
Use tools as needed.
Return only the minimal structured answer with file paths and lines.
```

### Fuzzy-First Addendum

```text
When names are partial, approximate, abbreviated, or uncertain, prefer the fuzzy code search command to generate candidates before exact verification.
```

### Character-Fragment Addendum

```text
You may search using initials, subsequences, camel-case chunks, snake-case fragments, or short character groups when exact names are unknown.
```

Do not otherwise change the prompt or reasoning budget.

## Metrics

Track all metrics per run.

### Primary Metrics

1. Success rate
2. Median input tokens
3. Median output tokens
4. Median total billable tokens
5. Median wall-clock time
6. Price per correct task

### Secondary Metrics

1. Tool calls per run
2. Search calls per run
3. Total bytes returned by tools
4. Files opened
5. Lines read
6. First-hit time
7. Wrong-candidate correction count
8. Exact-search count after fuzzy retrieval

### Derived Metrics

1. Read amplification per correct answer
2. Token cost per correct answer
3. Time per correct answer
4. Search efficiency ratio: correct candidate hits divided by total candidate inspections

## Price Model

Define pricing outside the model output so it stays stable across runs.

Use:

```text
model_cost = input_tokens * input_rate + output_tokens * output_rate
```

Optionally track infrastructure cost separately:

```text
total_operating_cost = model_cost + wall_clock_seconds * machine_rate
```

The main decision metric should be model price per correct task.

## Logging Schema

Persist every run as a JSON record.

Example:

```json
{
  "run_id": "2026-04-07T20:00:00Z-armB-trace-001-r3",
  "task_id": "trace-001",
  "repo_id": "repo-medium-1",
  "arm": "fuzzy_assisted",
  "status": "completed",
  "success": true,
  "score": 1.0,
  "input_tokens": 812,
  "output_tokens": 204,
  "billable_tokens": 1016,
  "model_cost": 0.0124,
  "wall_time_ms": 8421,
  "tool_time_ms": 2910,
  "tool_calls": 7,
  "search_calls": 3,
  "exact_search_calls": 2,
  "fuzzy_search_calls": 1,
  "files_opened": 4,
  "lines_read": 133,
  "first_hit_time_ms": 1911,
  "wrong_candidate_corrections": 1,
  "answer_json": {
    "task_id": "trace-001",
    "definitions": [
      {
        "path": "src/auth/header.ts",
        "line": 41
      }
    ],
    "usages": [
      {
        "path": "src/server/request.ts",
        "line": 88,
        "role": "request rejection"
      }
    ]
  }
}
```

Also persist detailed step logs separately as JSONL for replay and debugging.

## Harness Architecture

Use this directory layout.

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

## Execution Flow

For each task and arm:

1. Prepare repo snapshot
2. Start timer and logging session
3. Launch agent with the arm-specific prompt addendum
4. Capture every tool call and tool result size
5. Parse the final structured answer
6. Evaluate against ground truth
7. Compute tokens, price, and derived metrics
8. Store the run record and step logs

## Repetition Strategy

If the agent is nondeterministic, repeat each task-arm pair at least 5 times.

If budget allows, run 10 repetitions for ambiguous tasks because those are more sensitive to search policy.

Randomize task order across repetitions.

## Cache Controls

Run both:

1. Cold-cache mode
2. Warm-cache mode

Cache effects can materially change tool latency and may alter the apparent value of fuzzy retrieval.

Report them separately.

## Statistical Analysis

Report at least:

1. Median and interquartile range for tokens, time, and price
2. Success rate with confidence intervals
3. Pairwise deltas between arms
4. Per-category breakdowns

Use non-parametric tests for skewed latency and token distributions.

Good defaults:

1. Mann-Whitney U or Wilcoxon signed-rank for paired comparisons
2. Bootstrap confidence intervals for median deltas

## Decision Rule

Adopt the fuzzy command if it improves model price per correct task on the target workload without reducing correctness.

If gains appear only on partial-name or ambiguous tracing tasks, adopt it selectively and update the agent policy to call it only under those conditions.

## Risks And Failure Modes

1. Fuzzy results may be plausible but wrong, increasing verification cost.
2. The command may return too many lines and erase token savings.
3. Benchmark tasks may overfit to ambiguity and exaggerate gains.
4. Clean repos may make exact search look universally superior.
5. Tool caching may distort end-to-end time.
6. Prompt changes may accidentally dominate tool differences.

## Milestones

### Milestone 1: Spec Freeze

1. Finalize task schema
2. Finalize answer format
3. Finalize evaluator modes
4. Finalize logging schema

### Milestone 2: Tool Prototype

1. Implement `codefind`
2. Cap result payload size
3. Validate ranking on hand-selected ambiguous examples

### Milestone 3: Harness Prototype

1. Run 10 sanity tasks
2. Verify logs, scoring, and pricing
3. Verify reproducibility across reruns

### Milestone 4: Main Benchmark

1. Run Arms A through C
2. Summarize correctness, tokens, time, and price

### Milestone 5: Ablations

1. Run Arms D and E
2. Compare fragment strategies and hybrid policy effects

### Milestone 6: Decision

1. Decide always-on, selective, or no-adoption
2. Document recommended search policy for future agents

## Immediate Next Steps

1. Create the Python project skeleton described above.
2. Implement the task and run schemas first.
3. Implement a minimal `codefind` command that wraps `rg --files`, symbol extraction, and `fzf` ranking.
4. Add a small seed task set of 10 to 15 tasks before scaling to the full benchmark.
