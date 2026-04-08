# Benchmark Implementation Checklist

This checklist operationalizes [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md).

Follow `PLAN.md` when there is any ambiguity. Do not treat this file as an alternate spec.

## Always-True Implementation Rules

- [ ] Keep the benchmark agent-only. Do not add any human reformulation, human result selection, or manual grading steps to the runtime path.
- [ ] Use Python 3 for the harness, schemas, logging, evaluators, prompt plumbing, and analysis scripts unless there is a strong documented reason not to.
- [ ] Keep benchmark inputs and outputs machine-readable. Prefer JSON and JSONL for tasks, run records, logs, and derived artifacts.
- [ ] Optimize for reproducibility over cleverness.
- [ ] Change only one experimental variable at a time.
- [ ] Treat correctness as a first-class metric alongside time, token usage, and price.
- [ ] Keep tool outputs compact to reduce token overhead.
- [ ] Keep prompt deltas between arms minimal. Do not change reasoning style, answer format, or timeout budgets unless the experiment explicitly requires it.
- [ ] Use fuzzy search for candidate generation only. Use exact search or direct file inspection for final verification.
- [ ] Cap fuzzy-search candidate count and preview length. Keep ranking deterministic when possible.
- [ ] Avoid interactive terminal UI in the benchmark path. All command output must be parseable by agents.
- [ ] If schemas, metrics, prompt contracts, result formats, or decision rules change, update [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md) and then sync this checklist in the same change.

## Week 1: Freeze The Spec

- [x] Create the Python project skeleton described in [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md): `tasks/`, `repos/`, `prompts/`, `results/`, `analysis/`, `scripts/`, `src/benchmark/`, and `tests/`.
- [x] Implement the core schema module first in `src/benchmark/schemas.py`.
- [x] Define the task schema with at least: `task_id`, `repo_id`, `category`, `question`, `expected_answer`, and `evaluation`.
- [x] Support the benchmark categories listed in the plan: definition-to-usage, usage-to-definition, partial-name recovery, cross-file call-chain tracing, and alias-or-indirection resolution.
- [x] Encode machine-checkable ground truth for every task: canonical definitions, canonical usages or endpoints, acceptable alternates, and strict evaluation mode.
- [x] Freeze the structured final answer contract as JSON, not free-form prose.
- [x] Freeze evaluator modes: `path_line_match`, `set_match`, `trace_match`, and `semantic_slot_match`.
- [x] Freeze the run logging schema before broader implementation so later tooling can rely on stable fields.
- [ ] Document any schema or contract change back in [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md) before coding around it.

## Week 2: Build The Search Tool Prototype

- [ ] Implement `codefind` as a compact, structured candidate-generation command.
- [ ] Expose the command interface from the plan: `codefind --query "<text>" --kind <symbol|path|content|usage|any> --top <n> --json`.
- [ ] Keep `codefind` focused on retrieval, not proof.
- [ ] Support ranked partial and approximate matches.
- [ ] Support character-fragment and subsequence matching.
- [ ] Search paths, symbols, and content with separate signal weighting.
- [ ] Return compact JSON only. Do not emit long snippets or whole-file content.
- [ ] Cap previews to about 120 to 160 characters and cap result count to about 10 to 20 entries.
- [ ] Implement ranking in this priority order unless evidence justifies a documented change: exact symbol, prefix symbol, camel-case or snake-case chunk, subsequence match, path segment match, then content-only match.
- [ ] Validate ranking on hand-picked ambiguous examples before integrating it into the full harness.
- [ ] Keep the output deterministic when possible so reruns are comparable.

## Week 3: Build The Harness Prototype

- [ ] Implement `runner.py`, `evaluator.py`, `pricing.py`, `logging.py`, `prompts.py`, and `policies.py` under [src/benchmark/](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/src/benchmark).
- [ ] Add tool wrappers under [src/benchmark/tools/](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/src/benchmark/tools) for `codefind` and exact-search helpers.
- [ ] Implement per-arm prompt addenda without changing the rest of the prompt.
- [ ] Support at least Arms A through E exactly as defined in [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md).
- [ ] Instrument every run to capture timing, tool calls, tool result sizes, files opened, lines read, first-hit time, wrong-candidate corrections, and exact-after-fuzzy verification behavior.
- [ ] Parse the final answer as normalized JSON and reject malformed outputs cleanly.
- [ ] Implement the model-price calculation outside model output using the plan formula.
- [ ] Persist one JSON record per run and separate JSONL step logs for replay.
- [ ] Run at least 10 sanity tasks to verify logs, scoring, and pricing.
- [ ] Re-run sanity tasks to verify reproducibility before scaling up.

## Week 4: Prepare The Task Set

- [ ] Build an initial seed task set of 10 to 15 tasks before attempting the full benchmark.
- [ ] Expand toward a benchmark set of 60 to 120 tasks once the harness is stable.
- [ ] Keep every task answerable from the repository snapshot alone.
- [ ] Bias the distribution toward tasks where search strategy matters.
- [ ] Aim for the plan's category mix: 25 percent definition-to-usage, 20 percent usage-to-definition, 25 percent partial-name recovery, 20 percent cross-file tracing, and 10 percent alias or indirection.
- [ ] Use a repository mix that includes small clean repos, medium real-world repos, large noisy repos, and synthetic ambiguity-heavy repos.
- [ ] Make sure each task has an evaluation mode that matches the expected answer shape.
- [ ] Prefer strict machine-checkable answers over semantic grading.

## Week 5: Run The Main Comparison

- [ ] Run the benchmark execution flow consistently for each task-arm pair: prepare snapshot, start timer, launch agent, capture tool usage, parse final JSON answer, evaluate, compute metrics, and store artifacts.
- [ ] Run Arms A through C first for the main comparison.
- [ ] If the agent is nondeterministic, repeat each task-arm pair at least 5 times.
- [ ] Use 10 repetitions for ambiguous tasks when budget allows.
- [ ] Randomize task order across repetitions.
- [ ] Run both cold-cache and warm-cache modes and report them separately.
- [ ] Compute and retain primary metrics: success rate, input tokens, output tokens, total billable tokens, wall-clock time, and price per correct task.
- [ ] Compute and retain secondary metrics: tool calls, search calls, bytes returned, files opened, lines read, first-hit time, wrong-candidate corrections, and exact-search count after fuzzy retrieval.
- [ ] Compute and retain derived metrics: read amplification per correct answer, token cost per correct answer, time per correct answer, and search efficiency ratio.

## Week 6: Run Ablations And Make The Decision

- [ ] Run Arms D and E after the main comparison is stable.
- [ ] Compare full-name, token-chunk, initialism, subsequence-fragment, trigram-bundle, and concept-plus-fragment query strategies inside fuzzy-enabled arms.
- [ ] Report medians and interquartile ranges for time, tokens, and price.
- [ ] Report success rates with confidence intervals.
- [ ] Report pairwise deltas between arms.
- [ ] Report per-category breakdowns.
- [ ] Use non-parametric analysis appropriate for skewed distributions.
- [ ] Evaluate the adoption rule from [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md): adopt fuzzy search only if it improves model price per correct task without reducing correctness.
- [ ] If gains are category-specific, document a selective policy instead of forcing always-on fuzzy search.
- [ ] Record the recommended future agent search policy in the repository once the decision is made.

## Quality Gates Before Calling It Done

- [ ] Smallest relevant automated checks exist for the implemented code.
- [ ] Schema validation passes for representative task and run examples.
- [ ] Evaluator and pricing logic have focused tests or equivalent verification.
- [ ] A small end-to-end dry run works on a seed task set.
- [ ] Result artifacts are structured, compact, and replayable.
- [ ] `CHECKLIST.md` still matches [PLAN.md](file:///Users/aslinurdulgar/projects/playground/opencode-playground/fuzzy-benchmark/PLAN.md).

## Things To Avoid

- [ ] Do not broaden the benchmark into general coding, bug fixing, or human usability evaluation.
- [ ] Do not let fuzzy search return so much context that token savings disappear.
- [ ] Do not rely on free-form final answers when structured JSON would be enough.
- [ ] Do not compare arms that differ in more than the intended search-policy variable.
- [ ] Do not hide cache effects, replay assumptions, or nondeterminism in final analysis.
