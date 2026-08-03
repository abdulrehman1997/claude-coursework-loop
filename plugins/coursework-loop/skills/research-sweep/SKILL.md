---
name: research-sweep
description: Checkpointed mass research over MANY items (programs, schools, vendors, datasets) with a durable queue that survives interruption, rate limits, and session death — resumable mid-sweep. This skill exists for the many-item, resumable case; for a single research question, ask directly instead.
---

# Research Sweep

For sweeps over dozens–thousands of items where losing progress is expensive. The queue file is the contract: any future session can resume from it alone.

## 1. Set up the queue (before any research)

Create `sweep/` in the project:
- `sweep/queue.csv` — one row per item: `id,item,status,attempts,updated` with status ∈ `pending|in_progress|done|failed`.
- `sweep/schema.md` — the exact fields to extract per item (agreed with user first; changing schema mid-sweep = rework).
- `sweep/results.jsonl` — one JSON line per completed item, appended immediately on completion (never batched in memory).

## 2. Process in batches

1. Take the next 5–10 `pending` items; mark `in_progress` in the queue.
2. Spawn parallel `coursework-loop:researcher` agents, one per item, each with the schema and the item.
3. On each return: validate against schema → append to `results.jsonl` → mark `done` (or `failed` with attempts+1). Update the queue file after EVERY item, not at batch end.
4. Log one progress line per batch: `done/total, failed count, est. remaining`.

## 3. Interruption & resume

Resume = read `queue.csv`: reset stale `in_progress` (older than ~30 min) to `pending`, continue from step 2. Never re-research `done` items. On rate limits: stop cleanly (queue is already current), tell the user how to resume ("continue the sweep").

## 4. Failures & finish

- `failed` items get 2 retries in a dedicated pass; persistent failures are reported with reasons, not silently dropped.
- Finish = every row `done` or `failed-with-reason`. Then a synthesis pass over `results.jsonl` (tables, rankings, factor analysis) — and spot-check 5% of rows with `coursework-loop:fact-verifier` before presenting conclusions.
